"""Basic tests for the Security Detection Engine."""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src import DetectionEngine, SyntheticEventGenerator, SecurityEvent, EventCategory
from datetime import datetime


class TestSyntheticEventGenerator:
    """Test synthetic event generation."""

    def test_generate_normal_events(self):
        """Test normal event generation."""
        generator = SyntheticEventGenerator(seed=42)
        events = generator.generate_normal_events(count=100)

        assert len(events) == 100
        assert all(isinstance(e, SecurityEvent) for e in events)

    def test_generate_anomalous_events(self):
        """Test anomalous event generation."""
        generator = SyntheticEventGenerator(seed=42)
        events = generator.generate_anomalous_events(count=10)

        assert len(events) == 10
        assert all(isinstance(e, SecurityEvent) for e in events)


class TestDetectionEngine:
    """Test detection engine functionality."""

    @pytest.fixture
    def engine(self):
        """Create a detection engine instance."""
        return DetectionEngine(config_path="config/detection_config.yaml")

    @pytest.fixture
    def training_data(self):
        """Generate training data."""
        generator = SyntheticEventGenerator(seed=42)
        return generator.generate_normal_events(count=200)

    def test_engine_initialization(self, engine):
        """Test engine initializes correctly."""
        assert engine is not None
        assert len(engine.detectors) > 0

    def test_training(self, engine, training_data):
        """Test model training."""
        engine.train(training_data, save_models=False)

        # Check all detectors are trained
        assert all(d.is_trained for d in engine.detectors)

    def test_detection(self, engine, training_data):
        """Test anomaly detection."""
        # Train first
        engine.train(training_data, save_models=False)

        # Generate test data
        generator = SyntheticEventGenerator(seed=123)
        test_events = generator.generate_normal_events(count=50)

        # Run detection
        results = engine.detect(test_events, generate_alerts=True)

        assert results['total_events'] == 50
        assert 'anomalies_count' in results
        assert 'alerts' in results

    def test_model_persistence(self, engine, training_data, tmp_path):
        """Test model save and load."""
        # Train and save
        engine.train(training_data, save_models=False)

        # Save models to temp directory
        for detector in engine.detectors:
            model_path = tmp_path / f"{detector.name}_model.joblib"
            detector.save_model(str(model_path))

            # Verify file exists
            assert model_path.exists()

            # Load in a new detector instance
            detector.is_trained = False
            detector.load_model(str(model_path))

            assert detector.is_trained


class TestAlertGeneration:
    """Test alert generation."""

    def test_alert_severity_classification(self):
        """Test alert severity is correctly classified."""
        engine = DetectionEngine(config_path="config/detection_config.yaml")
        generator = SyntheticEventGenerator(seed=42)

        # Train
        training_events = generator.generate_normal_events(count=200)
        engine.train(training_events, save_models=False)

        # Generate high-risk anomalies
        anomalies = generator.generate_anomalous_events(
            count=5,
            anomaly_types=['brute_force', 'data_exfiltration']
        )

        results = engine.detect(anomalies, generate_alerts=True)

        # Should generate some high-severity alerts
        if results['alerts']:
            severities = [alert.severity.value for alert in results['alerts']]
            assert any(s in ['high', 'critical'] for s in severities)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
