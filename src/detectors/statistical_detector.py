"""Statistical anomaly detector using Z-Score and EWMA."""

from typing import List, Dict, Any
import numpy as np
import pandas as pd
from scipy import stats

from .base_detector import BaseDetector
from ..models import SecurityEvent, AnomalyScore


class StatisticalDetector(BaseDetector):
    """
    Anomaly detector using statistical methods.

    Implements:
    - Z-Score (standard deviation-based)
    - Modified Z-Score (median absolute deviation)
    - EWMA (Exponentially Weighted Moving Average)
    - Percentile-based thresholds
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Statistical detector.

        Args:
            config: Configuration dictionary with keys:
                - z_score_threshold: Z-score threshold for anomaly
                - modified_z_score_threshold: Modified Z-score threshold
                - ewma_alpha: Smoothing factor for EWMA
                - percentile_threshold: Percentile threshold (e.g., 99)
        """
        super().__init__("Statistical", config)

        self.z_score_threshold = config.get('z_score_threshold', 3.0)
        self.modified_z_score_threshold = config.get('modified_z_score_threshold', 3.5)
        self.ewma_alpha = config.get('ewma_alpha', 0.3)
        self.percentile_threshold = config.get('percentile_threshold', 99)

        # Baseline statistics
        self.baseline_stats = {}
        self.ewma_values = {}

    def train(self, events: List[SecurityEvent]) -> None:
        """
        Calculate baseline statistics from historical events.

        Args:
            events: List of security events (normal baseline)
        """
        if len(events) < 10:
            raise ValueError(f"Need at least 10 events for training, got {len(events)}")

        self.logger.info(f"Training statistical detector on {len(events)} events")

        # Extract features
        X = self.extract_features(events)

        # Calculate baseline statistics for each feature
        self.baseline_stats = {}

        for column in X.columns:
            values = X[column].values

            self.baseline_stats[column] = {
                'mean': np.mean(values),
                'std': np.std(values),
                'median': np.median(values),
                'mad': np.median(np.abs(values - np.median(values))),  # Median Absolute Deviation
                'percentile_threshold': np.percentile(values, self.percentile_threshold),
                'min': np.min(values),
                'max': np.max(values)
            }

            # Initialize EWMA with mean
            self.ewma_values[column] = np.mean(values)

        self.is_trained = True

        from datetime import datetime
        self.training_timestamp = datetime.utcnow()

        self.logger.info(f"Statistical baseline calculated for {len(self.baseline_stats)} features")

    def detect(self, events: List[SecurityEvent]) -> List[AnomalyScore]:
        """
        Detect anomalies using statistical methods.

        Args:
            events: List of security events to analyze

        Returns:
            List of anomaly scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before detection")

        if not events:
            return []

        # Extract features
        X = self.extract_features(events)
        X = self._validate_features(X)

        scores = []

        for idx, event in enumerate(events):
            anomaly_indicators = []
            feature_scores = {}

            for column in X.columns:
                value = X[column].iloc[idx]
                stats_data = self.baseline_stats.get(column, {})

                if not stats_data:
                    continue

                # 1. Z-Score
                mean = stats_data['mean']
                std = stats_data['std']

                if std > 0:
                    z_score = abs((value - mean) / std)
                    is_anomaly_zscore = z_score > self.z_score_threshold
                    feature_scores[f'{column}_zscore'] = min(z_score / self.z_score_threshold, 1.0)
                else:
                    is_anomaly_zscore = False
                    feature_scores[f'{column}_zscore'] = 0.0

                # 2. Modified Z-Score (MAD-based)
                median = stats_data['median']
                mad = stats_data['mad']

                if mad > 0:
                    modified_z = 0.6745 * abs((value - median) / mad)
                    is_anomaly_mad = modified_z > self.modified_z_score_threshold
                    feature_scores[f'{column}_mad'] = min(modified_z / self.modified_z_score_threshold, 1.0)
                else:
                    is_anomaly_mad = False
                    feature_scores[f'{column}_mad'] = 0.0

                # 3. Percentile-based
                threshold = stats_data['percentile_threshold']
                is_anomaly_percentile = value > threshold
                if threshold > 0:
                    feature_scores[f'{column}_percentile'] = min(value / threshold, 1.0) if is_anomaly_percentile else 0.0
                else:
                    feature_scores[f'{column}_percentile'] = 0.0

                # 4. EWMA deviation
                ewma_current = self.ewma_values[column]
                ewma_new = self.ewma_alpha * value + (1 - self.ewma_alpha) * ewma_current
                ewma_deviation = abs(value - ewma_current)

                if std > 0:
                    ewma_normalized_deviation = ewma_deviation / std
                    is_anomaly_ewma = ewma_normalized_deviation > 2.0
                    feature_scores[f'{column}_ewma'] = min(ewma_normalized_deviation / 2.0, 1.0)
                else:
                    is_anomaly_ewma = False
                    feature_scores[f'{column}_ewma'] = 0.0

                # Update EWMA for next iteration
                self.ewma_values[column] = ewma_new

                # Aggregate anomaly indicators
                if any([is_anomaly_zscore, is_anomaly_mad, is_anomaly_percentile, is_anomaly_ewma]):
                    anomaly_indicators.append({
                        'feature': column,
                        'value': float(value),
                        'z_score': float(z_score) if std > 0 else 0.0,
                        'modified_z': float(modified_z) if mad > 0 else 0.0,
                        'baseline_mean': float(mean),
                        'baseline_std': float(std)
                    })

            # Calculate composite anomaly score
            if feature_scores:
                # Use max score across all features and methods
                max_score = max(feature_scores.values())
                avg_score = np.mean(list(feature_scores.values()))

                # Blend max and average (max is more sensitive, avg is more robust)
                composite_score = 0.7 * max_score + 0.3 * avg_score
            else:
                composite_score = 0.0

            # Confidence based on number of anomaly indicators
            confidence = min(len(anomaly_indicators) / 3.0, 1.0)

            score = AnomalyScore(
                method=self.name,
                score=float(composite_score),
                confidence=float(confidence),
                details={
                    'anomaly_indicators': anomaly_indicators,
                    'feature_scores': {k: float(v) for k, v in feature_scores.items()},
                    'num_anomalous_features': len(anomaly_indicators)
                }
            )
            scores.append(score)

        anomaly_count = sum(1 for s in scores if s.score > 0.5)
        self.logger.info(f"Detected {anomaly_count}/{len(events)} statistical anomalies")

        return scores

    def get_baseline_summary(self) -> Dict[str, Any]:
        """
        Get summary of baseline statistics.

        Returns:
            Dictionary with baseline statistics
        """
        if not self.is_trained:
            return {}

        return {
            'feature_count': len(self.baseline_stats),
            'features': self.baseline_stats,
            'training_timestamp': self.training_timestamp.isoformat() if self.training_timestamp else None
        }
