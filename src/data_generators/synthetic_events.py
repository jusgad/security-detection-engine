"""Synthetic security event generator for testing."""

from datetime import datetime, timedelta
from typing import List, Optional
import random
import uuid

from ..models import SecurityEvent, EventCategory


class SyntheticEventGenerator:
    """
    Generate synthetic security events for testing detection algorithms.

    Can generate both normal baseline events and anomalous events.
    """

    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the synthetic event generator.

        Args:
            seed: Random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)

        self.users = [f"user{i:03d}" for i in range(1, 51)]  # 50 users
        self.hosts = [f"host{i:03d}.corp.local" for i in range(1, 31)]  # 30 hosts

        # Normal IP ranges (simulated internal network)
        self.internal_ips = [f"10.0.{i}.{j}" for i in range(1, 20) for j in range(1, 50)]

        # External IPs (simulated external services)
        self.external_ips = [f"203.{i}.{j}.{k}" for i in range(1, 10) for j in range(1, 10) for k in range(1, 30)]

        # Suspicious IPs (for anomaly injection)
        self.suspicious_ips = [
            "185.220.101.1",  # Tor exit node
            "45.142.212.61",  # Known malicious
            "91.219.237.244",  # C2 server
        ]

        self.processes = [
            "chrome.exe", "firefox.exe", "outlook.exe", "teams.exe",
            "python.exe", "cmd.exe", "powershell.exe", "notepad.exe",
            "explorer.exe", "svchost.exe"
        ]

    def generate_normal_events(
        self,
        count: int,
        start_time: Optional[datetime] = None,
        time_span_hours: int = 24
    ) -> List[SecurityEvent]:
        """
        Generate normal baseline security events.

        Args:
            count: Number of events to generate
            start_time: Start timestamp (default: now - time_span_hours)
            time_span_hours: Time span for events in hours

        Returns:
            List of normal security events
        """
        if start_time is None:
            start_time = datetime.utcnow() - timedelta(hours=time_span_hours)

        events = []
        time_delta = timedelta(hours=time_span_hours)

        for _ in range(count):
            # Random timestamp within span
            random_seconds = random.randint(0, int(time_delta.total_seconds()))
            timestamp = start_time + timedelta(seconds=random_seconds)

            # Choose event category
            category = random.choice([
                EventCategory.AUTHENTICATION,
                EventCategory.NETWORK,
                EventCategory.PROCESS,
                EventCategory.FILE
            ])

            # Generate event based on category
            if category == EventCategory.AUTHENTICATION:
                event = self._generate_normal_auth_event(timestamp)
            elif category == EventCategory.NETWORK:
                event = self._generate_normal_network_event(timestamp)
            elif category == EventCategory.PROCESS:
                event = self._generate_normal_process_event(timestamp)
            else:  # FILE
                event = self._generate_normal_file_event(timestamp)

            events.append(event)

        return events

    def generate_anomalous_events(
        self,
        count: int,
        anomaly_types: Optional[List[str]] = None,
        start_time: Optional[datetime] = None
    ) -> List[SecurityEvent]:
        """
        Generate anomalous security events.

        Args:
            count: Number of anomalies to generate
            anomaly_types: Types of anomalies (default: all types)
            start_time: Start timestamp

        Returns:
            List of anomalous security events
        """
        if start_time is None:
            start_time = datetime.utcnow()

        if anomaly_types is None:
            anomaly_types = [
                'brute_force',
                'data_exfiltration',
                'lateral_movement',
                'suspicious_process',
                'off_hours_activity',
                'geo_anomaly'
            ]

        events = []

        for i in range(count):
            anomaly_type = random.choice(anomaly_types)
            timestamp = start_time + timedelta(seconds=i * 10)

            if anomaly_type == 'brute_force':
                event = self._generate_brute_force_event(timestamp)
            elif anomaly_type == 'data_exfiltration':
                event = self._generate_data_exfiltration_event(timestamp)
            elif anomaly_type == 'lateral_movement':
                event = self._generate_lateral_movement_event(timestamp)
            elif anomaly_type == 'suspicious_process':
                event = self._generate_suspicious_process_event(timestamp)
            elif anomaly_type == 'off_hours_activity':
                event = self._generate_off_hours_event(timestamp)
            else:  # geo_anomaly
                event = self._generate_geo_anomaly_event(timestamp)

            events.append(event)

        return events

    # Normal event generators
    def _generate_normal_auth_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate normal authentication event."""
        user = random.choice(self.users)
        source_ip = random.choice(self.internal_ips)
        hostname = random.choice(self.hosts)

        # Normal working hours (8 AM - 6 PM)
        hour = timestamp.hour
        if hour < 8 or hour > 18:
            # Less activity off-hours
            if random.random() > 0.1:
                timestamp = timestamp.replace(hour=random.randint(8, 18))

        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="ActiveDirectory",
            category=EventCategory.AUTHENTICATION,
            user=user,
            source_ip=source_ip,
            hostname=hostname,
            failed_login_count=0,
            success_login_count=1,
            asset_criticality=random.choice(['low', 'low', 'medium', 'high']),
            raw_data={'event_code': 4624, 'logon_type': 2}
        )

    def _generate_normal_network_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate normal network event."""
        source_ip = random.choice(self.internal_ips)
        destination_ip = random.choice(self.external_ips)

        # Normal traffic volume (KB to low MB range)
        bytes_sent = random.randint(1000, 500000)
        bytes_received = random.randint(1000, 1000000)

        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="Firewall",
            category=EventCategory.NETWORK,
            source_ip=source_ip,
            destination_ip=destination_ip,
            bytes_sent=bytes_sent,
            bytes_received=bytes_received,
            connection_count=random.randint(1, 10),
            asset_criticality='medium',
            raw_data={'protocol': 'TCP', 'dst_port': random.choice([80, 443, 22])}
        )

    def _generate_normal_process_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate normal process event."""
        hostname = random.choice(self.hosts)
        process = random.choice(self.processes[:8])  # Avoid cmd/powershell for normal

        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="EDR",
            category=EventCategory.PROCESS,
            hostname=hostname,
            process_name=process,
            user=random.choice(self.users),
            asset_criticality=random.choice(['low', 'medium']),
            raw_data={'pid': random.randint(1000, 9999), 'cmdline': f'{process} normal_args'}
        )

    def _generate_normal_file_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate normal file event."""
        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="EDR",
            category=EventCategory.FILE,
            hostname=random.choice(self.hosts),
            user=random.choice(self.users),
            bytes_sent=random.randint(100, 10000),
            asset_criticality='low',
            raw_data={'file_path': 'C:\\Users\\normal\\Documents\\file.docx', 'action': 'modify'}
        )

    # Anomalous event generators
    def _generate_brute_force_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate brute force attack event."""
        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="ActiveDirectory",
            category=EventCategory.AUTHENTICATION,
            user=random.choice(self.users),
            source_ip=random.choice(self.suspicious_ips),
            hostname=random.choice(self.hosts),
            failed_login_count=random.randint(10, 100),  # High failed logins
            success_login_count=0,
            threat_intel_match=True,
            asset_criticality='high',
            geo_location="Unknown/Suspicious",
            raw_data={'event_code': 4625, 'failure_reason': 'Bad password'}
        )

    def _generate_data_exfiltration_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate data exfiltration event."""
        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="Firewall",
            category=EventCategory.NETWORK,
            source_ip=random.choice(self.internal_ips),
            destination_ip=random.choice(self.suspicious_ips),
            bytes_sent=random.randint(10000000, 100000000),  # 10-100 MB (unusually high)
            bytes_received=random.randint(1000, 10000),
            connection_count=random.randint(50, 200),  # Many connections
            threat_intel_match=True,
            asset_criticality='critical',
            geo_location="Foreign Country",
            raw_data={'protocol': 'TCP', 'dst_port': 443, 'duration': 3600}
        )

    def _generate_lateral_movement_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate lateral movement event."""
        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="EDR",
            category=EventCategory.AUTHENTICATION,
            user=random.choice(self.users),
            source_ip=random.choice(self.internal_ips),
            destination_ip=random.choice(self.internal_ips),
            hostname=random.choice(self.hosts),
            success_login_count=1,
            connection_count=random.randint(10, 30),  # Multiple internal connections
            asset_criticality='critical',
            raw_data={'event_code': 4648, 'logon_type': 3, 'note': 'explicit credentials'}
        )

    def _generate_suspicious_process_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate suspicious process event."""
        suspicious_processes = ['cmd.exe', 'powershell.exe', 'wmic.exe', 'psexec.exe']

        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="EDR",
            category=EventCategory.PROCESS,
            hostname=random.choice(self.hosts),
            process_name=random.choice(suspicious_processes),
            user=random.choice(self.users),
            asset_criticality='high',
            raw_data={
                'pid': random.randint(1000, 9999),
                'cmdline': 'powershell.exe -enc <base64>',  # Encoded command
                'parent_process': 'unknown.exe'
            }
        )

    def _generate_off_hours_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate off-hours suspicious activity."""
        # Force timestamp to unusual hours (2-5 AM)
        unusual_timestamp = timestamp.replace(hour=random.randint(2, 5))

        return SecurityEvent(
            timestamp=unusual_timestamp,
            event_id=str(uuid.uuid4()),
            source="EDR",
            category=EventCategory.FILE,
            hostname=random.choice(self.hosts),
            user=random.choice(self.users),
            bytes_sent=random.randint(1000000, 50000000),  # Large file access
            asset_criticality='critical',
            raw_data={
                'file_path': 'C:\\Finance\\sensitive_data.xlsx',
                'action': 'read'
            }
        )

    def _generate_geo_anomaly_event(self, timestamp: datetime) -> SecurityEvent:
        """Generate geographically anomalous event."""
        return SecurityEvent(
            timestamp=timestamp,
            event_id=str(uuid.uuid4()),
            source="VPN",
            category=EventCategory.AUTHENTICATION,
            user=random.choice(self.users),
            source_ip=random.choice(self.suspicious_ips),
            success_login_count=1,
            threat_intel_match=True,
            asset_criticality='medium',
            geo_location="Foreign Country (Unusual)",
            raw_data={
                'vpn_gateway': 'gateway-foreign',
                'previous_location': 'US',
                'new_location': 'CN'
            }
        )
