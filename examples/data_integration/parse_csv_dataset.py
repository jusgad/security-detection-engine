"""Parse CSV security datasets (CICIDS, NSL-KDD, etc.) to SecurityEvent format."""

import sys
from pathlib import Path
import pandas as pd
from datetime import datetime
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import SecurityEvent, EventCategory


class CSVDatasetParser:
    """Parse common CSV security datasets."""

    def __init__(self):
        self.events = []

    def parse_cicids2017(self, csv_path: str, limit: int = None) -> list:
        """
        Parse CICIDS2017 dataset.

        Args:
            csv_path: Path to CICIDS CSV file
            limit: Maximum number of rows to parse (None = all)

        Returns:
            List of SecurityEvent objects
        """
        print(f"Loading CICIDS2017 dataset from {csv_path}...")

        # Read CSV
        df = pd.read_csv(csv_path, nrows=limit)

        print(f"Loaded {len(df)} rows")

        # Common CICIDS columns (may vary by file)
        # Typical columns: Src IP, Dst IP, Flow Duration, Total Fwd Packets, etc.

        events = []

        for idx, row in df.iterrows():
            try:
                # Determine if it's an attack
                label = str(row.get('Label', 'BENIGN')).strip().upper()
                is_attack = label != 'BENIGN'

                # Extract features
                event = SecurityEvent(
                    timestamp=datetime.utcnow(),  # CICIDS doesn't have real timestamps
                    event_id=f"cicids_{idx}",
                    source="CICIDS2017",
                    category=EventCategory.NETWORK,
                    source_ip=str(row.get('Source IP', row.get('Src IP', '0.0.0.0'))),
                    destination_ip=str(row.get('Destination IP', row.get('Dst IP', '0.0.0.0'))),

                    # Network metrics
                    bytes_sent=int(row.get('Total Fwd Packets', 0) * row.get('Fwd Packet Length Mean', 0)),
                    bytes_received=int(row.get('Total Bwd Packets', 0) * row.get('Bwd Packet Length Mean', 0)),
                    connection_count=1,

                    # Mark known attacks with threat intel flag
                    threat_intel_match=is_attack,

                    raw_data={
                        'label': label,
                        'flow_duration': row.get('Flow Duration', 0),
                        'protocol': row.get('Protocol', 0)
                    }
                )

                events.append(event)

            except Exception as e:
                print(f"Error parsing row {idx}: {e}")
                continue

            if idx % 10000 == 0 and idx > 0:
                print(f"  Processed {idx} rows...")

        print(f"✓ Parsed {len(events)} events")
        return events

    def parse_nsl_kdd(self, csv_path: str, limit: int = None) -> list:
        """
        Parse NSL-KDD dataset.

        Format: duration,protocol_type,service,flag,src_bytes,dst_bytes,...,label
        """
        print(f"Loading NSL-KDD dataset from {csv_path}...")

        # NSL-KDD column names
        columns = [
            'duration', 'protocol_type', 'service', 'flag',
            'src_bytes', 'dst_bytes', 'land', 'wrong_fragment', 'urgent',
            'hot', 'num_failed_logins', 'logged_in', 'num_compromised',
            'root_shell', 'su_attempted', 'num_root', 'num_file_creations',
            'num_shells', 'num_access_files', 'num_outbound_cmds',
            'is_host_login', 'is_guest_login', 'count', 'srv_count',
            'serror_rate', 'srv_serror_rate', 'rerror_rate', 'srv_rerror_rate',
            'same_srv_rate', 'diff_srv_rate', 'srv_diff_host_rate',
            'dst_host_count', 'dst_host_srv_count', 'dst_host_same_srv_rate',
            'dst_host_diff_srv_rate', 'dst_host_same_src_port_rate',
            'dst_host_srv_diff_host_rate', 'dst_host_serror_rate',
            'dst_host_srv_serror_rate', 'dst_host_rerror_rate',
            'dst_host_srv_rerror_rate', 'label', 'difficulty'
        ]

        df = pd.read_csv(csv_path, names=columns, nrows=limit)

        print(f"Loaded {len(df)} rows")

        events = []

        for idx, row in df.iterrows():
            try:
                label = str(row['label']).strip()
                is_attack = label != 'normal'

                event = SecurityEvent(
                    timestamp=datetime.utcnow(),
                    event_id=f"nslkdd_{idx}",
                    source="NSL-KDD",
                    category=EventCategory.NETWORK,

                    # Network metrics
                    bytes_sent=int(row.get('src_bytes', 0)),
                    bytes_received=int(row.get('dst_bytes', 0)),
                    connection_count=int(row.get('count', 0)),

                    # Authentication metrics
                    failed_login_count=int(row.get('num_failed_logins', 0)),
                    success_login_count=1 if row.get('logged_in', 0) == 1 else 0,

                    threat_intel_match=is_attack,

                    raw_data={
                        'label': label,
                        'protocol': row.get('protocol_type'),
                        'service': row.get('service'),
                        'flag': row.get('flag')
                    }
                )

                events.append(event)

            except Exception as e:
                print(f"Error parsing row {idx}: {e}")
                continue

            if idx % 10000 == 0 and idx > 0:
                print(f"  Processed {idx} rows...")

        print(f"✓ Parsed {len(events)} events")
        return events

    def parse_generic_csv(
        self,
        csv_path: str,
        column_mapping: dict,
        limit: int = None
    ) -> list:
        """
        Parse any CSV with custom column mapping.

        Args:
            csv_path: Path to CSV file
            column_mapping: Dict mapping CSV columns to SecurityEvent fields
            limit: Max rows to parse

        Example:
            mapping = {
                'timestamp': 'datetime',
                'source_ip': 'src_addr',
                'destination_ip': 'dst_addr',
                'bytes_sent': 'bytes_out',
                'user': 'username'
            }
        """
        print(f"Loading generic CSV from {csv_path}...")

        df = pd.read_csv(csv_path, nrows=limit)

        print(f"Loaded {len(df)} rows")
        print(f"Columns: {list(df.columns)}")

        events = []

        for idx, row in df.iterrows():
            try:
                # Build event kwargs from mapping
                event_kwargs = {
                    'event_id': f"csv_{idx}",
                    'source': Path(csv_path).stem,
                    'category': EventCategory.NETWORK  # Default
                }

                # Map columns
                for event_field, csv_column in column_mapping.items():
                    if csv_column in row:
                        value = row[csv_column]

                        # Handle special fields
                        if event_field == 'timestamp' and pd.notna(value):
                            event_kwargs[event_field] = pd.to_datetime(value)
                        elif event_field == 'category':
                            event_kwargs[event_field] = EventCategory(value)
                        elif pd.notna(value):
                            event_kwargs[event_field] = value

                # Set defaults for required fields
                if 'timestamp' not in event_kwargs:
                    event_kwargs['timestamp'] = datetime.utcnow()

                event = SecurityEvent(**event_kwargs)
                events.append(event)

            except Exception as e:
                print(f"Error parsing row {idx}: {e}")
                continue

            if idx % 10000 == 0 and idx > 0:
                print(f"  Processed {idx} rows...")

        print(f"✓ Parsed {len(events)} events")
        return events


def main():
    """Example usage with different datasets."""

    parser = CSVDatasetParser()

    print("CSV Dataset Parser Examples")
    print("=" * 60)

    # Example 1: Generic CSV with mapping
    print("\n[Example 1] Generic CSV with custom mapping")
    print("-" * 60)

    # Create sample CSV
    sample_data = """timestamp,src_ip,dst_ip,bytes,user
2025-12-07 10:00:00,10.0.1.10,192.168.1.1,1024,alice
2025-12-07 10:01:00,10.0.1.11,192.168.1.1,2048,bob
2025-12-07 10:02:00,185.220.101.1,10.0.1.10,999999,admin
"""

    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
        f.write(sample_data)
        temp_csv = f.name

    # Define mapping
    mapping = {
        'timestamp': 'timestamp',
        'source_ip': 'src_ip',
        'destination_ip': 'dst_ip',
        'bytes_sent': 'bytes',
        'user': 'user'
    }

    events = parser.parse_generic_csv(temp_csv, mapping)

    print(f"\nSample events:")
    for event in events[:3]:
        print(f"  {event.timestamp} | {event.user} | {event.source_ip} -> {event.destination_ip}")

    # Clean up
    import os
    os.unlink(temp_csv)

    print("\n" + "=" * 60)
    print("\nTo use with real datasets:")
    print("\n  # CICIDS2017:")
    print("  events = parser.parse_cicids2017('friday_cicids2017.csv')")
    print("\n  # NSL-KDD:")
    print("  events = parser.parse_nsl_kdd('KDDTrain+.txt')")
    print("\n  # Custom CSV:")
    print("  events = parser.parse_generic_csv('your_data.csv', mapping)")


if __name__ == "__main__":
    main()
