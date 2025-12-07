"""Base class for anomaly detectors."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from pathlib import Path
import joblib
from datetime import datetime

from ..models import SecurityEvent, AnomalyScore
from ..utils import get_logger


class BaseDetector(ABC):
    """Abstract base class for anomaly detectors."""

    def __init__(self, name: str, config: Dict[str, Any]):
        """
        Initialize the detector.

        Args:
            name: Detector name
            config: Configuration dictionary
        """
        self.name = name
        self.config = config
        self.logger = get_logger(f"Detector.{name}")
        self.is_trained = False
        self.model = None
        self.feature_names: List[str] = []
        self.training_timestamp: Optional[datetime] = None

    @abstractmethod
    def train(self, events: List[SecurityEvent]) -> None:
        """
        Train the detector on historical data.

        Args:
            events: List of security events for training
        """
        pass

    @abstractmethod
    def detect(self, events: List[SecurityEvent]) -> List[AnomalyScore]:
        """
        Detect anomalies in events.

        Args:
            events: List of security events to analyze

        Returns:
            List of anomaly scores for each event
        """
        pass

    def extract_features(self, events: List[SecurityEvent]) -> pd.DataFrame:
        """
        Extract numerical features from security events.

        Args:
            events: List of security events

        Returns:
            DataFrame with extracted features
        """
        features = []

        for event in events:
            feature_dict = {
                'bytes_sent': event.bytes_sent or 0,
                'bytes_received': event.bytes_received or 0,
                'connection_count': event.connection_count or 0,
                'failed_login_count': event.failed_login_count or 0,
                'success_login_count': event.success_login_count or 0,
                'threat_intel_match': int(event.threat_intel_match or False),
                'hour_of_day': event.timestamp.hour,
                'day_of_week': event.timestamp.weekday(),
            }

            # Encode categorical features
            feature_dict['category_encoded'] = hash(event.category.value) % 100
            feature_dict['asset_criticality_encoded'] = {
                'low': 0, 'medium': 1, 'high': 2, 'critical': 3
            }.get(event.asset_criticality or 'low', 0)

            features.append(feature_dict)

        df = pd.DataFrame(features)

        # Store feature names on first extraction
        if not self.feature_names:
            self.feature_names = df.columns.tolist()

        return df

    def save_model(self, path: str) -> None:
        """
        Save trained model to disk.

        Args:
            path: Path to save the model
        """
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")

        model_path = Path(path)
        model_path.parent.mkdir(parents=True, exist_ok=True)

        model_data = {
            'model': self.model,
            'name': self.name,
            'feature_names': self.feature_names,
            'training_timestamp': self.training_timestamp,
            'config': self.config
        }

        joblib.dump(model_data, model_path)
        self.logger.info(f"Model saved to {model_path}")

    def load_model(self, path: str) -> None:
        """
        Load trained model from disk.

        Args:
            path: Path to the saved model
        """
        model_path = Path(path)

        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")

        model_data = joblib.load(model_path)

        self.model = model_data['model']
        self.feature_names = model_data['feature_names']
        self.training_timestamp = model_data['training_timestamp']
        self.is_trained = True

        self.logger.info(f"Model loaded from {model_path}")

    def _validate_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Validate and align features with training data.

        Args:
            df: DataFrame with features

        Returns:
            Validated and aligned DataFrame
        """
        if not self.feature_names:
            return df

        # Ensure all training features are present
        for feature in self.feature_names:
            if feature not in df.columns:
                df[feature] = 0

        # Select only the features used in training
        return df[self.feature_names]
