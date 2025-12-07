"""Data models for security events and alerts."""

from datetime import datetime
from typing import Dict, Any, Optional, List
from enum import Enum
from pydantic import BaseModel, Field


class EventCategory(str, Enum):
    """Security event categories aligned with MITRE ATT&CK."""
    AUTHENTICATION = "authentication"
    NETWORK = "network"
    PROCESS = "process"
    FILE = "file"
    REGISTRY = "registry"
    DNS = "dns"
    WEB = "web"
    MALWARE = "malware"
    ANOMALY = "anomaly"


class Severity(str, Enum):
    """Alert severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class SecurityEvent(BaseModel):
    """Represents a normalized security event."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    event_id: str
    source: str = Field(description="Source system (e.g., EDR, firewall, syslog)")
    category: EventCategory

    # Entity information
    user: Optional[str] = None
    source_ip: Optional[str] = None
    destination_ip: Optional[str] = None
    hostname: Optional[str] = None
    process_name: Optional[str] = None

    # Event metrics (for ML feature extraction)
    bytes_sent: Optional[int] = 0
    bytes_received: Optional[int] = 0
    connection_count: Optional[int] = 0
    failed_login_count: Optional[int] = 0
    success_login_count: Optional[int] = 0

    # Raw event data
    raw_data: Dict[str, Any] = Field(default_factory=dict)

    # Enrichment data
    geo_location: Optional[str] = None
    threat_intel_match: Optional[bool] = False
    asset_criticality: Optional[str] = "low"

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AnomalyScore(BaseModel):
    """Anomaly score from a detection method."""

    method: str = Field(description="Detection method name")
    score: float = Field(ge=0.0, le=1.0, description="Anomaly score (0-1)")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence level")
    details: Dict[str, Any] = Field(default_factory=dict)


class Alert(BaseModel):
    """Security alert generated from anomaly detection."""

    alert_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    event: SecurityEvent

    # Detection information
    severity: Severity
    risk_score: float = Field(ge=0.0, le=1.0, description="Composite risk score")
    anomaly_scores: List[AnomalyScore] = Field(default_factory=list)

    # Alert metadata
    title: str
    description: str
    mitre_tactics: List[str] = Field(default_factory=list)
    mitre_techniques: List[str] = Field(default_factory=list)

    # Investigation fields
    false_positive: Optional[bool] = None
    analyst_notes: Optional[str] = None
    status: str = "new"  # new, investigating, resolved, false_positive

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    def to_dict(self) -> Dict[str, Any]:
        """Convert alert to dictionary."""
        return self.model_dump(mode='json')
