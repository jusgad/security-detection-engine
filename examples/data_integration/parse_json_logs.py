"""Parse JSON logs (Elasticsearch, Splunk, CloudTrail, etc.) to SecurityEvent format."""

import sys
from pathlib import Path
import json
from datetime import datetime
from typing import List, Dict, Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import SecurityEvent, EventCategory


class JSONLogParser:
    """Parse JSON-formatted security logs."""

    def __init__(self):
        self.events = []

    def parse_jsonl_file(
        self,
        file_path: str,
        field_mapping: Dict[str, str],
        limit: int = None
    ) -> List[SecurityEvent]:
        """
        Parse JSONL (JSON Lines) file where each line is a JSON object.

        Args:
            file_path: Path to .jsonl file
            field_mapping: Mapping of SecurityEvent fields to JSON paths
            limit: Max lines to parse

        Returns:
            List of SecurityEvent objects
        """
        print(f"Loading JSONL from {file_path}...")

        events = []
        count = 0

        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                if limit and count >= limit:
                    break

                if not line.strip():
                    continue

                try:
                    log_entry = json.loads(line)
                    event = self._json_to_event(log_entry, field_mapping, f"json_{line_num}")
                    if event:
                        events.append(event)
                        count += 1

                except json.JSONDecodeError as e:
                    print(f"Error parsing line {line_num}: {e}")
                    continue

                if count % 10000 == 0:
                    print(f"  Processed {count} lines...")

        print(f"✓ Parsed {len(events)} events")
        return events

    def parse_elasticsearch_export(self, file_path: str, limit: int = None) -> List[SecurityEvent]:
        """
        Parse Elasticsearch export (JSONL format with _source field).

        Typical structure:
        {
          "_index": "logs-...",
          "_source": {
            "@timestamp": "2025-12-07T10:00:00Z",
            "user.name": "john",
            "source.ip": "10.0.1.10",
            ...
          }
        }
        """
        print(f"Loading Elasticsearch export from {file_path}...")

        # Common ECS (Elastic Common Schema) mapping
        ecs_mapping = {
            'timestamp': '@timestamp',
            'source_ip': 'source.ip',
            'destination_ip': 'destination.ip',
            'user': 'user.name',
            'hostname': 'host.name',
            'process_name': 'process.name',
            'bytes_sent': 'source.bytes',
            'bytes_received': 'destination.bytes'
        }

        events = []
        count = 0

        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                if limit and count >= limit:
                    break

                if not line.strip():
                    continue

                try:
                    doc = json.loads(line)

                    # Extract _source if it's an ES export
                    source = doc.get('_source', doc)

                    # Determine category from event.category or event.type
                    category = self._determine_category_from_ecs(source)

                    event_kwargs = {
                        'event_id': doc.get('_id', f"es_{line_num}"),
                        'source': 'Elasticsearch',
                        'category': category,
                        'raw_data': source
                    }

                    # Map ECS fields
                    for event_field, ecs_field in ecs_mapping.items():
                        value = self._get_nested_value(source, ecs_field)
                        if value is not None:
                            if event_field == 'timestamp':
                                event_kwargs[event_field] = datetime.fromisoformat(
                                    value.replace('Z', '+00:00')
                                )
                            else:
                                event_kwargs[event_field] = value

                    # Set default timestamp
                    if 'timestamp' not in event_kwargs:
                        event_kwargs['timestamp'] = datetime.utcnow()

                    event = SecurityEvent(**event_kwargs)
                    events.append(event)
                    count += 1

                except Exception as e:
                    print(f"Error parsing line {line_num}: {e}")
                    continue

                if count % 10000 == 0:
                    print(f"  Processed {count} lines...")

        print(f"✓ Parsed {len(events)} events")
        return events

    def parse_aws_cloudtrail(self, file_path: str, limit: int = None) -> List[SecurityEvent]:
        """
        Parse AWS CloudTrail logs.

        Structure:
        {
          "Records": [
            {
              "eventTime": "2025-12-07T10:00:00Z",
              "eventName": "ConsoleLogin",
              "userIdentity": {...},
              "sourceIPAddress": "10.0.1.10",
              ...
            }
          ]
        }
        """
        print(f"Loading AWS CloudTrail from {file_path}...")

        with open(file_path, 'r') as f:
            data = json.load(f)

        records = data.get('Records', [])

        if limit:
            records = records[:limit]

        print(f"Found {len(records)} CloudTrail records")

        events = []

        for idx, record in enumerate(records):
            try:
                # Extract user
                user_identity = record.get('userIdentity', {})
                user = user_identity.get('userName') or user_identity.get('principalId', 'unknown')

                # Determine if it's suspicious
                is_error = record.get('errorCode') is not None
                is_console_login = record.get('eventName') == 'ConsoleLogin'

                event = SecurityEvent(
                    timestamp=datetime.fromisoformat(
                        record['eventTime'].replace('Z', '+00:00')
                    ),
                    event_id=record.get('eventID', f"cloudtrail_{idx}"),
                    source='AWS-CloudTrail',
                    category=EventCategory.AUTHENTICATION if is_console_login else EventCategory.NETWORK,
                    user=user,
                    source_ip=record.get('sourceIPAddress'),

                    # Failed events
                    failed_login_count=1 if (is_console_login and is_error) else 0,
                    success_login_count=1 if (is_console_login and not is_error) else 0,

                    raw_data={
                        'event_name': record.get('eventName'),
                        'aws_region': record.get('awsRegion'),
                        'user_agent': record.get('userAgent'),
                        'error_code': record.get('errorCode')
                    }
                )

                events.append(event)

            except Exception as e:
                print(f"Error parsing record {idx}: {e}")
                continue

        print(f"✓ Parsed {len(events)} events")
        return events

    def _json_to_event(
        self,
        log_entry: Dict[str, Any],
        field_mapping: Dict[str, str],
        event_id: str
    ) -> SecurityEvent:
        """Convert JSON log entry to SecurityEvent using field mapping."""

        event_kwargs = {
            'event_id': event_id,
            'source': 'JSON',
            'category': EventCategory.NETWORK,  # Default
            'raw_data': log_entry
        }

        for event_field, json_path in field_mapping.items():
            value = self._get_nested_value(log_entry, json_path)

            if value is not None:
                if event_field == 'timestamp':
                    event_kwargs[event_field] = datetime.fromisoformat(str(value))
                elif event_field == 'category':
                    event_kwargs[event_field] = EventCategory(value)
                else:
                    event_kwargs[event_field] = value

        if 'timestamp' not in event_kwargs:
            event_kwargs['timestamp'] = datetime.utcnow()

        return SecurityEvent(**event_kwargs)

    def _get_nested_value(self, obj: Dict, path: str) -> Any:
        """Get value from nested dict using dot notation (e.g., 'user.name')."""
        keys = path.split('.')
        value = obj

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None

        return value

    def _determine_category_from_ecs(self, source: Dict) -> EventCategory:
        """Determine event category from ECS fields."""

        event_category = source.get('event', {}).get('category', '')

        if 'authentication' in event_category:
            return EventCategory.AUTHENTICATION
        elif 'network' in event_category:
            return EventCategory.NETWORK
        elif 'process' in event_category:
            return EventCategory.PROCESS
        elif 'file' in event_category:
            return EventCategory.FILE
        else:
            return EventCategory.NETWORK  # Default


def main():
    """Example usage."""

    parser = JSONLogParser()

    print("JSON Log Parser Examples")
    print("=" * 60)

    # Example 1: Parse custom JSONL
    print("\n[Example 1] Custom JSONL with field mapping")
    print("-" * 60)

    sample_jsonl = """{"timestamp": "2025-12-07T10:00:00Z", "src_ip": "10.0.1.10", "dst_ip": "8.8.8.8", "user": "alice", "bytes": 1024}
{"timestamp": "2025-12-07T10:01:00Z", "src_ip": "10.0.1.11", "dst_ip": "1.1.1.1", "user": "bob", "bytes": 2048}
{"timestamp": "2025-12-07T10:02:00Z", "src_ip": "185.220.101.1", "dst_ip": "10.0.1.10", "user": "admin", "bytes": 999999}
"""

    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(mode='w', delete=False, suffix='.jsonl') as f:
        f.write(sample_jsonl)
        temp_jsonl = f.name

    mapping = {
        'timestamp': 'timestamp',
        'source_ip': 'src_ip',
        'destination_ip': 'dst_ip',
        'user': 'user',
        'bytes_sent': 'bytes'
    }

    events = parser.parse_jsonl_file(temp_jsonl, mapping)

    print(f"\nParsed events:")
    for event in events:
        print(f"  {event.timestamp} | {event.user} | {event.source_ip} -> {event.destination_ip}")

    # Clean up
    import os
    os.unlink(temp_jsonl)

    # Example 2: ECS format
    print("\n[Example 2] Elasticsearch ECS format")
    print("-" * 60)

    ecs_sample = """{"_index": "logs-endpoint", "_id": "abc123", "_source": {"@timestamp": "2025-12-07T10:00:00Z", "event": {"category": ["authentication"]}, "user": {"name": "john"}, "source": {"ip": "10.0.1.100"}}}
"""

    with NamedTemporaryFile(mode='w', delete=False, suffix='.jsonl') as f:
        f.write(ecs_sample)
        temp_ecs = f.name

    ecs_events = parser.parse_elasticsearch_export(temp_ecs)

    print(f"\nParsed ECS events:")
    for event in ecs_events:
        print(f"  {event.timestamp} | {event.category.value} | {event.user} | {event.source_ip}")

    os.unlink(temp_ecs)

    print("\n" + "=" * 60)
    print("\nTo use with real logs:")
    print("\n  # Elasticsearch export:")
    print("  events = parser.parse_elasticsearch_export('elastic_export.jsonl')")
    print("\n  # AWS CloudTrail:")
    print("  events = parser.parse_aws_cloudtrail('cloudtrail_logs.json')")
    print("\n  # Custom JSON:")
    print("  events = parser.parse_jsonl_file('logs.jsonl', mapping)")


if __name__ == "__main__":
    main()
