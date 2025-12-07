"""Advanced usage example with pre-trained models and real-time simulation."""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import time

sys.path.insert(0, str(Path(__file__).parent.parent))

from src import DetectionEngine, SyntheticEventGenerator, EventCategory, SecurityEvent


def simulate_realtime_detection():
    """Simulate real-time detection with streaming events."""

    print("=" * 80)
    print("Advanced Example: Real-time Detection Simulation")
    print("=" * 80)

    # Initialize engine
    print("\n[1] Loading pre-trained models...")
    engine = DetectionEngine(config_path="config/detection_config.yaml")

    try:
        # Try to load existing models
        engine.load_models()
        print("    ✓ Pre-trained models loaded")

    except Exception as e:
        print(f"    ⚠ No pre-trained models found. Training new models...")

        generator = SyntheticEventGenerator(seed=42)
        training_events = generator.generate_normal_events(count=500, time_span_hours=168)

        engine.train(training_events, save_models=True)
        print("    ✓ New models trained and saved")

    # Simulate real-time event stream
    print("\n[2] Simulating real-time event stream...")
    print("    Processing events in batches (press Ctrl+C to stop)\n")

    generator = SyntheticEventGenerator()
    batch_size = 50
    batch_number = 0

    try:
        while batch_number < 5:  # Process 5 batches for demo
            batch_number += 1

            # Generate a batch of events (mostly normal + some anomalies)
            normal_events = generator.generate_normal_events(count=batch_size - 5)

            # Inject some anomalies randomly
            if batch_number % 2 == 0:
                anomalies = generator.generate_anomalous_events(
                    count=5,
                    anomaly_types=['brute_force', 'data_exfiltration']
                )
            else:
                anomalies = []

            batch_events = normal_events + anomalies

            # Process batch
            start_time = time.time()
            results = engine.detect(batch_events, generate_alerts=True)
            elapsed = time.time() - start_time

            # Display batch results
            print(f"  Batch #{batch_number}:")
            print(f"    Events: {results['total_events']} | "
                  f"Anomalies: {results['anomalies_count']} | "
                  f"Alerts: {results['alerts_count']} | "
                  f"Time: {elapsed:.2f}s | "
                  f"Throughput: {results['events_per_second']:.0f} eps")

            # Display critical alerts
            critical_alerts = [a for a in results['alerts'] if a.severity.value == 'critical']
            if critical_alerts:
                for alert in critical_alerts:
                    print(f"      🚨 CRITICAL: {alert.title}")

            # Simulate processing delay
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n    Stopped by user")

    print("\n" + "=" * 80)


def analyze_attack_scenario():
    """Analyze a simulated attack scenario."""

    print("\n" + "=" * 80)
    print("Attack Scenario Analysis")
    print("=" * 80)

    print("\nScenario: Multi-stage attack simulation")
    print("  1. Initial compromise via brute force")
    print("  2. Lateral movement to other systems")
    print("  3. Data exfiltration attempt\n")

    engine = DetectionEngine(config_path="config/detection_config.yaml")

    # Load or train models
    try:
        engine.load_models()
    except:
        generator = SyntheticEventGenerator(seed=42)
        training_events = generator.generate_normal_events(count=500)
        engine.train(training_events, save_models=True)

    # Simulate attack timeline
    attack_timeline = []
    base_time = datetime.utcnow()

    # Stage 1: Brute force attack
    print("[Stage 1] Brute force attack detected...")
    attack_timeline.append(
        SecurityEvent(
            timestamp=base_time,
            event_id="evt_001",
            source="ActiveDirectory",
            category=EventCategory.AUTHENTICATION,
            user="admin",
            source_ip="185.220.101.1",
            hostname="server01.corp.local",
            failed_login_count=50,
            success_login_count=0,
            threat_intel_match=True,
            asset_criticality="critical"
        )
    )

    # Stage 2: Successful compromise
    attack_timeline.append(
        SecurityEvent(
            timestamp=base_time + timedelta(minutes=5),
            event_id="evt_002",
            source="ActiveDirectory",
            category=EventCategory.AUTHENTICATION,
            user="admin",
            source_ip="185.220.101.1",
            hostname="server01.corp.local",
            failed_login_count=0,
            success_login_count=1,
            threat_intel_match=True,
            asset_criticality="critical"
        )
    )

    # Stage 3: Lateral movement
    print("[Stage 2] Lateral movement detected...")
    attack_timeline.append(
        SecurityEvent(
            timestamp=base_time + timedelta(minutes=10),
            event_id="evt_003",
            source="EDR",
            category=EventCategory.AUTHENTICATION,
            user="admin",
            source_ip="10.0.1.10",
            destination_ip="10.0.2.20",
            hostname="server02.corp.local",
            connection_count=20,
            asset_criticality="critical"
        )
    )

    # Stage 4: Data exfiltration
    print("[Stage 3] Data exfiltration attempt...")
    attack_timeline.append(
        SecurityEvent(
            timestamp=base_time + timedelta(minutes=15),
            event_id="evt_004",
            source="Firewall",
            category=EventCategory.NETWORK,
            source_ip="10.0.2.20",
            destination_ip="185.220.101.1",
            bytes_sent=50000000,  # 50 MB
            bytes_received=1000,
            connection_count=100,
            threat_intel_match=True,
            asset_criticality="critical"
        )
    )

    # Detect all attack stages
    results = engine.detect(attack_timeline, generate_alerts=True)

    print(f"\nAttack Detection Results:")
    print(f"  Total attack events: {len(attack_timeline)}")
    print(f"  Events flagged as anomalous: {results['anomalies_count']}")
    print(f"  Alerts generated: {results['alerts_count']}")

    print(f"\nGenerated Alerts:")
    print("-" * 80)

    for i, alert in enumerate(results['alerts'], 1):
        print(f"\n  Alert #{i} - {alert.timestamp.strftime('%H:%M:%S')}")
        print(f"    Severity: {alert.severity.value.upper()}")
        print(f"    Risk Score: {alert.risk_score:.2f}")
        print(f"    Title: {alert.title}")
        print(f"    MITRE Tactics: {', '.join(alert.mitre_tactics)}")

    print("\n" + "=" * 80)


def main():
    """Run advanced examples."""

    # Example 1: Real-time simulation
    simulate_realtime_detection()

    # Example 2: Attack scenario analysis
    analyze_attack_scenario()

    print("\nAdvanced examples completed!")


if __name__ == "__main__":
    main()
