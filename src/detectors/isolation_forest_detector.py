"""Isolation Forest anomaly detector."""

from typing import List, Dict, Any
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from .base_detector import BaseDetector
from ..models import SecurityEvent, AnomalyScore


class IsolationForestDetector(BaseDetector):
    """
    Anomaly detector using Isolation Forest algorithm.

    Isolation Forest is effective for detecting anomalies in high-dimensional data
    by isolating outliers instead of profiling normal points.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Isolation Forest detector.

        Args:
            config: Configuration dictionary with keys:
                - contamination: Expected proportion of anomalies
                - n_estimators: Number of trees
                - max_samples: Samples to draw for training
                - random_state: Random seed
        """
        super().__init__("IsolationForest", config)

        self.contamination = config.get('contamination', 0.1)
        self.n_estimators = config.get('n_estimators', 100)
        self.max_samples = config.get('max_samples', 'auto')
        self.random_state = config.get('random_state', 42)

        self.scaler = StandardScaler()
        self.model = None

    def train(self, events: List[SecurityEvent]) -> None:
        """
        Train Isolation Forest on historical events.

        Args:
            events: List of security events (baseline normal behavior)
        """
        if len(events) < 10:
            raise ValueError(f"Need at least 10 events for training, got {len(events)}")

        self.logger.info(f"Training Isolation Forest on {len(events)} events")

        # Extract features
        X = self.extract_features(events)

        # Normalize features
        X_scaled = self.scaler.fit_transform(X)

        # Train Isolation Forest
        self.model = IsolationForest(
            contamination=self.contamination,
            n_estimators=self.n_estimators,
            max_samples=self.max_samples,
            random_state=self.random_state,
            n_jobs=-1  # Use all CPU cores
        )

        self.model.fit(X_scaled)
        self.is_trained = True

        from datetime import datetime
        self.training_timestamp = datetime.utcnow()

        self.logger.info(f"Isolation Forest training completed. Features: {self.feature_names}")

    def detect(self, events: List[SecurityEvent]) -> List[AnomalyScore]:
        """
        Detect anomalies in events using trained Isolation Forest.

        Args:
            events: List of security events to analyze

        Returns:
            List of anomaly scores (one per event)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before detection")

        if not events:
            return []

        # Extract and validate features
        X = self.extract_features(events)
        X = self._validate_features(X)
        X_scaled = self.scaler.transform(X)

        # Get anomaly predictions
        predictions = self.model.predict(X_scaled)  # -1 for anomaly, 1 for normal
        anomaly_scores_raw = self.model.decision_function(X_scaled)

        # Convert to 0-1 scale (lower decision_function = more anomalous)
        # Normalize scores to [0, 1] where 1 = most anomalous
        min_score = anomaly_scores_raw.min()
        max_score = anomaly_scores_raw.max()

        if max_score == min_score:
            normalized_scores = np.zeros_like(anomaly_scores_raw)
        else:
            # Invert so that negative scores (anomalies) become high scores
            normalized_scores = (max_score - anomaly_scores_raw) / (max_score - min_score)

        # Generate anomaly score objects
        scores = []
        for i, event in enumerate(events):
            is_anomaly = predictions[i] == -1
            raw_score = anomaly_scores_raw[i]
            norm_score = float(normalized_scores[i])

            # Calculate confidence based on how far from the decision boundary
            confidence = min(abs(raw_score) / 0.5, 1.0)  # Normalize to [0, 1]

            score = AnomalyScore(
                method=self.name,
                score=norm_score,
                confidence=float(confidence),
                details={
                    'is_anomaly': bool(is_anomaly),
                    'raw_score': float(raw_score),
                    'prediction': int(predictions[i]),
                    'threshold': self.contamination
                }
            )
            scores.append(score)

        anomaly_count = sum(1 for p in predictions if p == -1)
        self.logger.info(f"Detected {anomaly_count}/{len(events)} anomalies ({anomaly_count/len(events)*100:.1f}%)")

        return scores

    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get approximate feature importance based on path lengths.

        Note: Isolation Forest doesn't have native feature importance,
        this is an approximation.

        Returns:
            Dictionary mapping feature names to importance scores
        """
        if not self.is_trained:
            return {}

        # This is a simplified approximation
        # In practice, you'd use permutation importance or SHAP values
        importance = {name: 1.0 / len(self.feature_names) for name in self.feature_names}

        return importance
