"""Detection result models."""

from typing import List, Dict, Any
from pydantic import BaseModel, Field
from .event import SecurityEvent, AnomalyScore


class DetectionResult(BaseModel):
    """Result from running detection on a batch of events."""

    total_events: int
    anomalies_detected: int
    anomaly_rate: float = Field(ge=0.0, le=1.0)

    # Events flagged as anomalous
    anomalous_events: List[SecurityEvent] = Field(default_factory=list)

    # Scores for each event
    event_scores: List[AnomalyScore] = Field(default_factory=list)

    # Model metadata
    model_name: str
    model_version: Optional[str] = None
    detection_timestamp: datetime = Field(default_factory=datetime.utcnow)

    # Performance metrics
    processing_time_seconds: float = 0.0

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


from datetime import datetime
from typing import Optional
