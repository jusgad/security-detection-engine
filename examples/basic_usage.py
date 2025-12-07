"""Basic usage example of the Security Detection Engine."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src import DetectionEngine, SyntheticEventGenerator


def main():
    """Demonstrate basic usage of the detection engine."""

    print("=" * 80)
    print("Security Detection Engine - Basic Usage Example")
    print("=" * 80)

    # 1. Initialize the detection engine
    print("\n[1] Initializing Detection Engine...")
    engine = DetectionEngine(config_path="config/detection_config.yaml")

    # 2. Generate synthetic training data (normal baseline)
    print("\n[2] Generating synthetic training data...")
    generator = SyntheticEventGenerator(seed=42)

    training_events = generator.generate_normal_events(
        count=500,
        time_span_hours=168  # 1 week of data
    )

    print(f"    Generated {len(training_events)} normal baseline events")

    # 3. Train the detection models
    print("\n[3] Training detection models...")
    engine.train(training_events, save_models=True)

    print("    ✓ All models trained successfully")

    # 4. Generate test data (mix of normal and anomalous)
    print("\n[4] Generating test data...")

    normal_test_events = generator.generate_normal_events(count=100)
    anomalous_events = generator.generate_anomalous_events(
        count=20,
        anomaly_types=['brute_force', 'data_exfiltration', 'lateral_movement']
    )

    # Mix them together
    test_events = normal_test_events + anomalous_events

    print(f"    Generated {len(normal_test_events)} normal + {len(anomalous_events)} anomalous events")

    # 5. Run detection
    print("\n[5] Running anomaly detection...")

    results = engine.detect(test_events, generate_alerts=True)

    print(f"\n    Detection Results:")
    print(f"    - Total events processed: {results['total_events']}")
    print(f"    - Anomalies detected: {results['anomalies_count']}")
    print(f"    - Alerts generated: {results['alerts_count']}")
    print(f"    - Processing time: {results['processing_time']:.2f}s")
    print(f"    - Throughput: {results['events_per_second']:.0f} events/second")

    # 6. Display alerts
    if results['alerts']:
        print(f"\n[6] Generated Alerts (showing top 5):")
        print("-" * 80)

        for i, alert in enumerate(results['alerts'][:5], 1):
            print(f"\n  Alert #{i}:")
            print(f"    Severity: {alert.severity.value.upper()}")
            print(f"    Risk Score: {alert.risk_score:.2f}")
            print(f"    Title: {alert.title}")
            print(f"    Description: {alert.description}")
            print(f"    User: {alert.event.user}")
            print(f"    Source IP: {alert.event.source_ip}")

            # Show detection methods
            methods = [score.method for score in alert.anomaly_scores if score.score > 0.5]
            print(f"    Detection Methods: {', '.join(methods)}")

    # 7. Export alerts
    print(f"\n[7] Exporting alerts...")

    engine.export_alerts(
        results['alerts'],
        output_path='output/alerts.json',
        format='json'
    )

    engine.export_alerts(
        results['alerts'],
        output_path='output/alerts.csv',
        format='csv'
    )

    print("    ✓ Alerts exported to output/alerts.json and output/alerts.csv")

    # 8. Display detector information
    print(f"\n[8] Detector Information:")
    detector_info = engine.get_detector_info()

    print(f"    Total detectors: {detector_info['total_detectors']}")
    print(f"    Trained detectors: {detector_info['trained_detectors']}")

    for detector in detector_info['detectors']:
        print(f"\n    - {detector['name']}")
        print(f"      Trained: {detector['is_trained']}")
        print(f"      Features: {len(detector['features'])}")

    print("\n" + "=" * 80)
    print("Example completed successfully!")
    print("=" * 80)


if __name__ == "__main__":
    main()
