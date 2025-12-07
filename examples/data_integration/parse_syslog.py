"""Parse syslog/auth logs to SecurityEvent format."""

import re
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import SecurityEvent, EventCategory


class SyslogParser:
    """Parse Linux syslog/auth.log files."""

    # Common syslog patterns
    SSH_LOGIN_SUCCESS = re.compile(
        r'(\w+\s+\d+\s+\d+:\d+:\d+).*sshd.*Accepted.*for\s+(\w+)\s+from\s+([\d.]+)'
    )

    SSH_LOGIN_FAILED = re.compile(
        r'(\w+\s+\d+\s+\d+:\d+:\d+).*sshd.*Failed.*for\s+(\w+)\s+from\s+([\d.]+)'
    )

    SUDO_COMMAND = re.compile(
        r'(\w+\s+\d+\s+\d+:\d+:\d+).*sudo.*USER=(\w+).*COMMAND=(.+)'
    )

    def __init__(self):
        self.events = []

    def parse_file(self, file_path: str) -> list:
        """
        Parse syslog file and convert to SecurityEvents.

        Args:
            file_path: Path to syslog/auth.log file

        Returns:
            List of SecurityEvent objects
        """
        events = []
        event_id_counter = 0

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                event = self._parse_line(line, event_id_counter)
                if event:
                    events.append(event)
                    event_id_counter += 1

        return events

    def _parse_line(self, line: str, event_id: int):
        """Parse a single log line."""

        # SSH successful login
        match = self.SSH_LOGIN_SUCCESS.search(line)
        if match:
            timestamp_str, user, source_ip = match.groups()
            return SecurityEvent(
                timestamp=self._parse_timestamp(timestamp_str),
                event_id=f"syslog_{event_id}",
                source="SSH",
                category=EventCategory.AUTHENTICATION,
                user=user,
                source_ip=source_ip,
                success_login_count=1,
                failed_login_count=0,
                raw_data={'log_line': line.strip()}
            )

        # SSH failed login
        match = self.SSH_LOGIN_FAILED.search(line)
        if match:
            timestamp_str, user, source_ip = match.groups()
            return SecurityEvent(
                timestamp=self._parse_timestamp(timestamp_str),
                event_id=f"syslog_{event_id}",
                source="SSH",
                category=EventCategory.AUTHENTICATION,
                user=user,
                source_ip=source_ip,
                success_login_count=0,
                failed_login_count=1,
                raw_data={'log_line': line.strip()}
            )

        # Sudo commands
        match = self.SUDO_COMMAND.search(line)
        if match:
            timestamp_str, user, command = match.groups()
            return SecurityEvent(
                timestamp=self._parse_timestamp(timestamp_str),
                event_id=f"syslog_{event_id}",
                source="SUDO",
                category=EventCategory.PROCESS,
                user=user,
                process_name="sudo",
                raw_data={'command': command.strip(), 'log_line': line.strip()}
            )

        return None

    def _parse_timestamp(self, timestamp_str: str) -> datetime:
        """Parse syslog timestamp (e.g., 'Dec  7 10:30:45')."""
        try:
            # Add current year since syslog doesn't include it
            current_year = datetime.now().year
            timestamp_with_year = f"{timestamp_str} {current_year}"
            return datetime.strptime(timestamp_with_year, "%b %d %H:%M:%S %Y")
        except:
            return datetime.utcnow()


def main():
    """Example usage."""

    print("Syslog Parser Example")
    print("=" * 60)

    # Example: Parse a syslog file
    parser = SyslogParser()

    # You can test with your own /var/log/auth.log or /var/log/syslog
    # For demo, create a sample file
    sample_log = """
Dec  7 10:15:23 server1 sshd[12345]: Accepted password for john from 192.168.1.100 port 52341 ssh2
Dec  7 10:16:45 server1 sshd[12346]: Failed password for admin from 203.0.113.42 port 52342 ssh2
Dec  7 10:17:01 server1 sudo: john : TTY=pts/0 ; PWD=/home/john ; USER=root ; COMMAND=/bin/cat /etc/shadow
Dec  7 10:18:12 server1 sshd[12347]: Failed password for root from 203.0.113.42 port 52343 ssh2
Dec  7 10:18:15 server1 sshd[12348]: Failed password for root from 203.0.113.42 port 52344 ssh2
Dec  7 10:18:18 server1 sshd[12349]: Failed password for root from 203.0.113.42 port 52345 ssh2
    """.strip()

    # Write sample to temp file
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
        f.write(sample_log)
        temp_path = f.name

    # Parse the file
    events = parser.parse_file(temp_path)

    print(f"\nParsed {len(events)} events from syslog\n")

    for event in events:
        print(f"[{event.timestamp}] {event.category.value.upper()}")
        print(f"  User: {event.user}")
        print(f"  Source IP: {event.source_ip}")
        print(f"  Success: {event.success_login_count}, Failed: {event.failed_login_count}")
        print()

    # Clean up
    import os
    os.unlink(temp_path)

    print("\nTo use with your logs:")
    print("  events = parser.parse_file('/var/log/auth.log')")
    print("  engine.train(events)")


if __name__ == "__main__":
    main()
