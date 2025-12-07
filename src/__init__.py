"""Security Detection Engine - ML-based anomaly detection for security events."""

__version__ = "1.0.0"

from .detection_engine import DetectionEngine
from .models import SecurityEvent, Alert, Severity, EventCategory
from .data_generators import SyntheticEventGenerator

__all__ = [
    'DetectionEngine',
    'SecurityEvent',
    'Alert',
    'Severity',
    'EventCategory',
    'SyntheticEventGenerator'
]
