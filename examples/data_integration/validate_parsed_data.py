"""Validate parsed security events before training."""

import sys
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import SecurityEvent


class DataValidator:
    """Validate parsed security events."""

    def validate_events(self, events: list) -> dict:
        """
        Validate a list of SecurityEvent objects.

        Args:
            events: List of SecurityEvent objects

        Returns:
            Dictionary with validation results and statistics
        """
        print("=" * 80)
        print("DATA VALIDATION REPORT")
        print("=" * 80)

        if not events:
            print("❌ ERROR: No events provided")
            return {'valid': False, 'error': 'No events'}

        print(f"\n✓ Total events: {len(events)}")

        # Check all are SecurityEvent instances
        invalid_types = [e for e in events if not isinstance(e, SecurityEvent)]
        if invalid_types:
            print(f"❌ ERROR: {len(invalid_types)} events are not SecurityEvent objects")
            return {'valid': False, 'error': 'Invalid types'}

        print("✓ All events are valid SecurityEvent objects")

        # Analyze events
        report = {
            'valid': True,
            'total_events': len(events),
            'statistics': {}
        }

        # 1. Timestamp analysis
        print("\n" + "-" * 80)
        print("TIMESTAMP ANALYSIS")
        print("-" * 80)

        timestamps = [e.timestamp for e in events if e.timestamp]
        if timestamps:
            earliest = min(timestamps)
            latest = max(timestamps)
            span = latest - earliest

            print(f"  Earliest: {earliest}")
            print(f"  Latest:   {latest}")
            print(f"  Span:     {span.days} days, {span.seconds // 3600} hours")

            report['statistics']['time_span'] = {
                'earliest': earliest,
                'latest': latest,
                'span_days': span.days
            }

            # Check for future timestamps
            future = [e for e in events if e.timestamp > datetime.utcnow()]
            if future:
                print(f"  ⚠️  Warning: {len(future)} events have future timestamps")
        else:
            print("  ❌ No valid timestamps found")

        # 2. Category distribution
        print("\n" + "-" * 80)
        print("CATEGORY DISTRIBUTION")
        print("-" * 80)

        categories = Counter(e.category.value for e in events)
        for category, count in categories.most_common():
            pct = count / len(events) * 100
            print(f"  {category:20s}: {count:6d} ({pct:5.1f}%)")

        report['statistics']['categories'] = dict(categories)

        # 3. Source analysis
        print("\n" + "-" * 80)
        print("DATA SOURCES")
        print("-" * 80)

        sources = Counter(e.source for e in events)
        for source, count in sources.most_common():
            pct = count / len(events) * 100
            print(f"  {source:20s}: {count:6d} ({pct:5.1f}%)")

        report['statistics']['sources'] = dict(sources)

        # 4. Feature completeness
        print("\n" + "-" * 80)
        print("FEATURE COMPLETENESS")
        print("-" * 80)

        features = {
            'user': sum(1 for e in events if e.user),
            'source_ip': sum(1 for e in events if e.source_ip),
            'destination_ip': sum(1 for e in events if e.destination_ip),
            'hostname': sum(1 for e in events if e.hostname),
            'process_name': sum(1 for e in events if e.process_name),
            'bytes_sent': sum(1 for e in events if e.bytes_sent and e.bytes_sent > 0),
            'bytes_received': sum(1 for e in events if e.bytes_received and e.bytes_received > 0),
        }

        for feature, count in features.items():
            pct = count / len(events) * 100
            status = "✓" if pct > 50 else "⚠️"
            print(f"  {status} {feature:20s}: {count:6d} ({pct:5.1f}%)")

        report['statistics']['features'] = features

        # 5. Security indicators
        print("\n" + "-" * 80)
        print("SECURITY INDICATORS")
        print("-" * 80)

        threat_intel_matches = sum(1 for e in events if e.threat_intel_match)
        failed_logins = sum(1 for e in events if e.failed_login_count and e.failed_login_count > 0)
        high_criticality = sum(1 for e in events if e.asset_criticality in ['high', 'critical'])

        print(f"  Threat intel matches: {threat_intel_matches} ({threat_intel_matches/len(events)*100:.1f}%)")
        print(f"  Failed login attempts: {failed_logins} ({failed_logins/len(events)*100:.1f}%)")
        print(f"  High/Critical assets: {high_criticality} ({high_criticality/len(events)*100:.1f}%)")

        report['statistics']['security'] = {
            'threat_intel_matches': threat_intel_matches,
            'failed_logins': failed_logins,
            'high_criticality': high_criticality
        }

        # 6. Data quality checks
        print("\n" + "-" * 80)
        print("DATA QUALITY CHECKS")
        print("-" * 80)

        issues = []

        # Check for duplicate event IDs
        event_ids = [e.event_id for e in events]
        duplicates = len(event_ids) - len(set(event_ids))
        if duplicates > 0:
            print(f"  ⚠️  {duplicates} duplicate event IDs found")
            issues.append(f"Duplicate IDs: {duplicates}")
        else:
            print(f"  ✓ No duplicate event IDs")

        # Check for missing critical fields
        missing_timestamp = sum(1 for e in events if not e.timestamp)
        if missing_timestamp > 0:
            print(f"  ⚠️  {missing_timestamp} events missing timestamp")
            issues.append(f"Missing timestamps: {missing_timestamp}")
        else:
            print(f"  ✓ All events have timestamps")

        # Check for suspicious patterns
        same_ip_count = Counter(e.source_ip for e in events if e.source_ip)
        if same_ip_count:
            most_common_ip, count = same_ip_count.most_common(1)[0]
            if count > len(events) * 0.5:
                print(f"  ⚠️  {most_common_ip} appears in {count/len(events)*100:.1f}% of events (potential issue)")
                issues.append(f"Dominant IP: {most_common_ip}")

        report['issues'] = issues

        # 7. Training readiness
        print("\n" + "-" * 80)
        print("TRAINING READINESS")
        print("-" * 80)

        min_training_samples = 100

        if len(events) < min_training_samples:
            print(f"  ❌ Insufficient data: {len(events)} events (minimum: {min_training_samples})")
            report['ready_for_training'] = False
        else:
            print(f"  ✓ Sufficient data: {len(events)} events")
            report['ready_for_training'] = True

        # Check normal vs attack ratio
        if threat_intel_matches / len(events) > 0.5:
            print(f"  ⚠️  High attack ratio ({threat_intel_matches/len(events)*100:.1f}%)")
            print(f"     Consider separating normal from attacks for training")
            report['recommendation'] = 'Separate normal from attacks'
        else:
            print(f"  ✓ Attack ratio is acceptable ({threat_intel_matches/len(events)*100:.1f}%)")

        # 8. Recommendations
        print("\n" + "-" * 80)
        print("RECOMMENDATIONS")
        print("-" * 80)

        if threat_intel_matches > 0:
            print(f"  • Separate {threat_intel_matches} attack events for testing")
            print(f"  • Train on {len(events) - threat_intel_matches} normal events")

        if len(events) < 1000:
            print(f"  • Consider collecting more data (current: {len(events)}, recommended: 1000+)")

        if features['bytes_sent'] < len(events) * 0.5:
            print(f"  • Many events missing network metrics - detection may be less accurate")

        # Summary
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)

        if report['ready_for_training']:
            print("✓ Data is ready for training!")
        else:
            print("❌ Data needs improvement before training")

        if issues:
            print(f"\n⚠️  {len(issues)} issues found - review above for details")

        print("\n")

        return report


def main():
    """Example validation."""

    print("Data Validation Example")
    print("")

    # Example with synthetic data
    from src import SyntheticEventGenerator

    generator = SyntheticEventGenerator(seed=42)

    print("[1] Generating sample events...")
    normal_events = generator.generate_normal_events(count=500)
    attack_events = generator.generate_anomalous_events(count=50)

    all_events = normal_events + attack_events

    print(f"    Generated {len(all_events)} events\n")

    # Validate
    validator = DataValidator()
    report = validator.validate_events(all_events)

    # Show how to use report
    print("\n" + "=" * 80)
    print("USING VALIDATION REPORT")
    print("=" * 80)

    if report['ready_for_training']:
        print("\n✓ Proceeding with training:")

        # Separate normal from attacks
        normal = [e for e in all_events if not e.threat_intel_match]
        attacks = [e for e in all_events if e.threat_intel_match]

        print(f"  Training set: {len(normal)} normal events")
        print(f"  Test set:     {len(attacks)} attack events")

        print("\n  Code to train:")
        print("  >>> from src import DetectionEngine")
        print("  >>> engine = DetectionEngine()")
        print(f"  >>> engine.train(normal_events[:{len(normal)}])")
        print(f"  >>> results = engine.detect(attack_events[:{len(attacks)}])")

    print("\n")


if __name__ == "__main__":
    main()
