"""Main detection engine that orchestrates multiple detectors."""

from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
import time

from .detectors import (
    IsolationForestDetector,
    StatisticalDetector,
    ClusteringDetector
)
from .alert_engine import AlertEngine
from .models import SecurityEvent, Alert, AnomalyScore
from .utils import ConfigLoader, get_logger


class DetectionEngine:
    """
    Main security detection engine.

    Orchestrates multiple anomaly detection methods and generates alerts.
    """

    def __init__(self, config_path: str = "config/detection_config.yaml"):
        """
        Initialize the detection engine.

        Args:
            config_path: Path to configuration file
        """
        self.config = ConfigLoader(config_path)
        self.logger = get_logger("DetectionEngine")

        # Initialize detectors
        self.detectors = []
        self._initialize_detectors()

        # Initialize alert engine
        alert_config = self.config.get_section('scoring')
        self.alert_engine = AlertEngine(alert_config)

        # Model storage
        self.model_storage_path = Path(self.config.get('models.storage_path', './models_storage'))
        self.model_storage_path.mkdir(parents=True, exist_ok=True)

        self.logger.info("Detection engine initialized successfully")

    def _initialize_detectors(self) -> None:
        """Initialize all enabled detectors."""
        detection_config = self.config.get_section('detection')

        # Isolation Forest
        if detection_config.get('isolation_forest', {}).get('enabled', True):
            if_config = detection_config['isolation_forest']
            detector = IsolationForestDetector(if_config)
            self.detectors.append(detector)
            self.logger.info("Isolation Forest detector initialized")

        # Statistical
        if detection_config.get('statistical', {}).get('enabled', True):
            stat_config = detection_config['statistical']
            detector = StatisticalDetector(stat_config)
            self.detectors.append(detector)
            self.logger.info("Statistical detector initialized")

        # Clustering
        if detection_config.get('clustering', {}).get('enabled', True):
            cluster_config = detection_config['clustering']
            detector = ClusteringDetector(cluster_config)
            self.detectors.append(detector)
            self.logger.info("Clustering detector initialized")

        if not self.detectors:
            self.logger.warning("No detectors enabled!")

    def train(self, training_events: List[SecurityEvent], save_models: bool = True) -> None:
        """
        Train all detectors on historical baseline data.

        Args:
            training_events: List of security events (normal baseline)
            save_models: Whether to save trained models to disk
        """
        min_samples = self.config.get('detection.min_training_samples', 100)

        if len(training_events) < min_samples:
            raise ValueError(
                f"Insufficient training data: {len(training_events)} events "
                f"(minimum: {min_samples})"
            )

        self.logger.info(f"Training {len(self.detectors)} detectors on {len(training_events)} events")

        for detector in self.detectors:
            try:
                start_time = time.time()
                detector.train(training_events)
                elapsed = time.time() - start_time

                self.logger.info(f"{detector.name} trained in {elapsed:.2f}s")

                # Save model if configured
                if save_models and self.config.get('models.auto_save', True):
                    model_path = self.model_storage_path / f"{detector.name.lower()}_model.joblib"
                    detector.save_model(str(model_path))

            except Exception as e:
                self.logger.error(f"Failed to train {detector.name}: {e}")
                raise

        self.logger.info("All detectors trained successfully")

    def detect(
        self,
        events: List[SecurityEvent],
        generate_alerts: bool = True
    ) -> Dict[str, Any]:
        """
        Run anomaly detection on events.

        Args:
            events: List of security events to analyze
            generate_alerts: Whether to generate alerts from anomalies

        Returns:
            Detection results including anomalies and alerts
        """
        if not events:
            return {
                'total_events': 0,
                'anomalies': [],
                'alerts': [],
                'processing_time': 0
            }

        # Check if detectors are trained
        untrained = [d.name for d in self.detectors if not d.is_trained]
        if untrained:
            raise ValueError(f"Detectors not trained: {', '.join(untrained)}")

        self.logger.info(f"Running detection on {len(events)} events")
        start_time = time.time()

        # Run each detector
        all_scores: Dict[str, List[AnomalyScore]] = {}

        for detector in self.detectors:
            try:
                detector_start = time.time()
                scores = detector.detect(events)
                detector_elapsed = time.time() - detector_start

                all_scores[detector.name] = scores

                self.logger.debug(
                    f"{detector.name} processed {len(events)} events in {detector_elapsed:.2f}s"
                )

            except Exception as e:
                self.logger.error(f"Error in {detector.name}: {e}")
                # Continue with other detectors
                all_scores[detector.name] = [
                    AnomalyScore(method=detector.name, score=0.0, confidence=0.0, details={})
                    for _ in events
                ]

        # Combine scores and generate alerts
        alerts = []
        anomalies = []

        for i, event in enumerate(events):
            # Collect scores for this event from all detectors
            event_scores = [
                all_scores[detector.name][i]
                for detector in self.detectors
                if detector.name in all_scores and i < len(all_scores[detector.name])
            ]

            # Calculate composite risk score
            risk_score = self.alert_engine.calculate_risk_score(event, event_scores)

            # Check if anomalous
            if risk_score >= self.alert_engine.thresholds['low']:
                anomalies.append({
                    'event': event,
                    'scores': event_scores,
                    'risk_score': risk_score
                })

                # Generate alert if requested
                if generate_alerts:
                    alert = self.alert_engine.generate_alert(event, event_scores)
                    if alert:
                        alerts.append(alert)

        elapsed = time.time() - start_time

        results = {
            'total_events': len(events),
            'anomalies_count': len(anomalies),
            'anomalies': anomalies,
            'alerts': alerts,
            'alerts_count': len(alerts),
            'processing_time': elapsed,
            'events_per_second': len(events) / elapsed if elapsed > 0 else 0
        }

        self.logger.info(
            f"Detection completed: {len(anomalies)} anomalies, {len(alerts)} alerts "
            f"({elapsed:.2f}s, {results['events_per_second']:.0f} events/s)"
        )

        return results

    def load_models(self, model_dir: Optional[str] = None) -> None:
        """
        Load pre-trained models from disk.

        Args:
            model_dir: Directory containing models (uses default if None)
        """
        if model_dir:
            model_path = Path(model_dir)
        else:
            model_path = self.model_storage_path

        self.logger.info(f"Loading models from {model_path}")

        for detector in self.detectors:
            model_file = model_path / f"{detector.name.lower()}_model.joblib"

            if model_file.exists():
                try:
                    detector.load_model(str(model_file))
                    self.logger.info(f"Loaded {detector.name} model")
                except Exception as e:
                    self.logger.error(f"Failed to load {detector.name} model: {e}")
            else:
                self.logger.warning(f"Model file not found: {model_file}")

    def get_detector_info(self) -> Dict[str, Any]:
        """Get information about loaded detectors."""
        info = {
            'detectors': [],
            'total_detectors': len(self.detectors),
            'trained_detectors': sum(1 for d in self.detectors if d.is_trained)
        }

        for detector in self.detectors:
            detector_info = {
                'name': detector.name,
                'is_trained': detector.is_trained,
                'training_timestamp': detector.training_timestamp.isoformat() if detector.training_timestamp else None,
                'features': detector.feature_names
            }
            info['detectors'].append(detector_info)

        return info

    def export_alerts(self, alerts: List[Alert], output_path: str, format: str = 'json') -> None:
        """
        Export alerts to file.

        Args:
            alerts: List of alerts to export
            output_path: Output file path
            format: Export format ('json', 'csv')
        """
        import json
        import csv
        from pathlib import Path

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        if format == 'json':
            with open(output_file, 'w') as f:
                alerts_data = [alert.to_dict() for alert in alerts]
                json.dump(alerts_data, f, indent=2, default=str)

            self.logger.info(f"Exported {len(alerts)} alerts to {output_file}")

        elif format == 'csv':
            if not alerts:
                self.logger.warning("No alerts to export")
                return

            with open(output_file, 'w', newline='') as f:
                fieldnames = [
                    'alert_id', 'timestamp', 'severity', 'risk_score',
                    'title', 'description', 'user', 'source_ip',
                    'destination_ip', 'hostname', 'status'
                ]

                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

                for alert in alerts:
                    row = {
                        'alert_id': alert.alert_id,
                        'timestamp': alert.timestamp.isoformat(),
                        'severity': alert.severity.value,
                        'risk_score': alert.risk_score,
                        'title': alert.title,
                        'description': alert.description,
                        'user': alert.event.user,
                        'source_ip': alert.event.source_ip,
                        'destination_ip': alert.event.destination_ip,
                        'hostname': alert.event.hostname,
                        'status': alert.status
                    }
                    writer.writerow(row)

            self.logger.info(f"Exported {len(alerts)} alerts to {output_file}")

        else:
            raise ValueError(f"Unsupported format: {format}")
