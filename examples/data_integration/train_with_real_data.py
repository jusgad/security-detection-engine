"""Complete example: Download, parse, and train with real security datasets."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src import DetectionEngine
from parse_csv_dataset import CSVDatasetParser
from parse_json_logs import JSONLogParser
from parse_syslog import SyslogParser


def example_1_train_with_cicids():
    """
    Example: Train with CICIDS2017 dataset.

    Steps:
    1. Download CICIDS2017 from https://www.unb.ca/cic/datasets/ids-2017.html
    2. Extract the CSV files
    3. Use this script to train
    """
    print("=" * 80)
    print("Example 1: Training with CICIDS2017 Dataset")
    print("=" * 80)

    # Path to downloaded CICIDS CSV file
    # You need to download this first!
    cicids_path = "/path/to/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"

    # Check if file exists
    if not Path(cicids_path).exists():
        print(f"\n⚠️  CICIDS dataset not found at: {cicids_path}")
        print("\nTo use this example:")
        print("1. Download CICIDS2017 from: https://www.unb.ca/cic/datasets/ids-2017.html")
        print("2. Extract the CSV files")
        print("3. Update the cicids_path variable above")
        print("\nFor now, skipping this example...\n")
        return

    # Initialize parser and engine
    parser = CSVDatasetParser()
    engine = DetectionEngine(config_path="../../config/detection_config.yaml")

    # Parse dataset
    print("\n[1] Parsing CICIDS2017 dataset...")
    all_events = parser.parse_cicids2017(cicids_path, limit=50000)  # Limit for demo

    # Separate normal from attack events
    normal_events = [e for e in all_events if not e.threat_intel_match]
    attack_events = [e for e in all_events if e.threat_intel_match]

    print(f"\n[2] Dataset statistics:")
    print(f"    Total events: {len(all_events)}")
    print(f"    Normal events: {len(normal_events)}")
    print(f"    Attack events: {len(attack_events)}")

    # Train on normal events (baseline)
    print(f"\n[3] Training models on normal baseline...")
    engine.train(normal_events[:10000], save_models=True)  # Use subset for training

    print(f"\n[4] Testing detection on mixed data...")
    # Test on a mix
    test_events = normal_events[10000:10500] + attack_events[:100]

    results = engine.detect(test_events, generate_alerts=True)

    print(f"\n[5] Detection Results:")
    print(f"    Events processed: {results['total_events']}")
    print(f"    Anomalies detected: {results['anomalies_count']}")
    print(f"    Alerts generated: {results['alerts_count']}")
    print(f"    Detection rate: {results['anomalies_count']/len(attack_events)*100:.1f}% of actual attacks")

    # Show top alerts
    if results['alerts']:
        print(f"\n[6] Top Critical Alerts:")
        for alert in results['alerts'][:5]:
            if alert.severity.value in ['critical', 'high']:
                print(f"    - {alert.title} (score: {alert.risk_score:.2f})")

    # Export
    print(f"\n[7] Exporting alerts...")
    engine.export_alerts(results['alerts'], '../../output/cicids_alerts.json')


def example_2_train_with_your_logs():
    """
    Example: Train with your own syslog/auth.log files.
    """
    print("\n" + "=" * 80)
    print("Example 2: Training with Your Own Syslog")
    print("=" * 80)

    # Path to your auth.log (Linux/Unix)
    # Common locations:
    # - /var/log/auth.log (Debian/Ubuntu)
    # - /var/log/secure (RedHat/CentOS)
    syslog_path = "/var/log/auth.log"

    if not Path(syslog_path).exists():
        print(f"\n⚠️  Syslog not found at: {syslog_path}")
        print("\nTo use this example:")
        print("1. Update syslog_path to your actual log location")
        print("2. Ensure you have read permissions (may need sudo)")
        print("\nFor now, skipping this example...\n")
        return

    parser = SyslogParser()
    engine = DetectionEngine(config_path="../../config/detection_config.yaml")

    print(f"\n[1] Parsing syslog from {syslog_path}...")
    events = parser.parse_file(syslog_path)

    print(f"\n[2] Parsed {len(events)} authentication events")

    if len(events) < 100:
        print(f"⚠️  Too few events ({len(events)}) for training. Need at least 100.")
        return

    # Use 80% for training, 20% for testing
    split_idx = int(len(events) * 0.8)
    training_events = events[:split_idx]
    test_events = events[split_idx:]

    print(f"\n[3] Training on {len(training_events)} events...")
    engine.train(training_events, save_models=True)

    print(f"\n[4] Testing on {len(test_events)} events...")
    results = engine.detect(test_events, generate_alerts=True)

    print(f"\n[5] Results:")
    print(f"    Anomalies: {results['anomalies_count']}")
    print(f"    Alerts: {results['alerts_count']}")

    if results['alerts']:
        print(f"\n    Top alerts:")
        for alert in results['alerts'][:3]:
            print(f"    - {alert.title}")


def example_3_train_with_elasticsearch():
    """
    Example: Train with Elasticsearch export.
    """
    print("\n" + "=" * 80)
    print("Example 3: Training with Elasticsearch Export")
    print("=" * 80)

    # Export from Elasticsearch using:
    # elasticdump --input=http://localhost:9200/logs-* --output=elastic_export.jsonl --type=data

    es_export_path = "/path/to/elastic_export.jsonl"

    if not Path(es_export_path).exists():
        print(f"\n⚠️  Elasticsearch export not found at: {es_export_path}")
        print("\nTo use this example:")
        print("1. Export data from Elasticsearch:")
        print("   elasticdump --input=http://localhost:9200/logs-* \\")
        print("               --output=elastic_export.jsonl --type=data")
        print("2. Update es_export_path variable")
        print("\nFor now, skipping this example...\n")
        return

    parser = JSONLogParser()
    engine = DetectionEngine(config_path="../../config/detection_config.yaml")

    print(f"\n[1] Parsing Elasticsearch export...")
    events = parser.parse_elasticsearch_export(es_export_path, limit=10000)

    print(f"\n[2] Parsed {len(events)} events")

    # Train and test
    split_idx = int(len(events) * 0.8)
    engine.train(events[:split_idx], save_models=True)

    results = engine.detect(events[split_idx:], generate_alerts=True)

    print(f"\n[3] Results:")
    print(f"    Anomalies: {results['anomalies_count']}")
    print(f"    Alerts: {results['alerts_count']}")


def quick_start_guide():
    """Show quick start guide for getting real data."""

    print("\n" + "=" * 80)
    print("QUICK START: Getting Real Security Data")
    print("=" * 80)

    print("""
📥 OPTION 1: Download Public Datasets (Easiest)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. CICIDS2017 (Recommended for beginners):
   URL: https://www.unb.ca/cic/datasets/ids-2017.html
   Size: ~2GB
   Contains: Network traffic with labeled attacks

   Steps:
   a) Download "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"
   b) Run: python train_with_real_data.py --cicids /path/to/file.csv

2. NSL-KDD (Classic dataset):
   URL: https://www.unb.ca/cic/datasets/nsl.html
   Size: ~50MB
   Contains: Network intrusion data

   Steps:
   a) Download KDDTrain+.txt
   b) Use: CSVDatasetParser().parse_nsl_kdd('KDDTrain+.txt')

3. LANL Cyber Dataset (Advanced):
   URL: https://csr.lanl.gov/data/cyber1/
   Size: ~50GB
   Contains: 90 days of real enterprise logs


📊 OPTION 2: Use Your Own Logs
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Linux System Logs:
   Location: /var/log/auth.log or /var/log/secure

   Parse with:
   >>> from parse_syslog import SyslogParser
   >>> parser = SyslogParser()
   >>> events = parser.parse_file('/var/log/auth.log')

2. Firewall Logs (pfSense, Cisco, etc.):
   - Export to syslog format
   - Use SyslogParser or custom regex patterns

3. Application Logs:
   - Export to JSON
   - Use JSONLogParser with custom field mapping


🔗 OPTION 3: Connect to Live Sources
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Elasticsearch:
   Export with elasticdump:
   $ elasticdump --input=http://localhost:9200/logs-* \\
                 --output=export.jsonl --type=data

   Then parse with JSONLogParser

2. Splunk:
   Export search results to JSON
   Parse with JSONLogParser

3. AWS CloudTrail:
   Download logs from S3
   Parse with parse_aws_cloudtrail()


📝 SAMPLE WORKFLOW
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# 1. Get data (choose one):
wget https://example.com/cicids2017.csv

# 2. Parse data:
from parse_csv_dataset import CSVDatasetParser
parser = CSVDatasetParser()
events = parser.parse_cicids2017('cicids2017.csv')

# 3. Separate normal from attacks:
normal = [e for e in events if not e.threat_intel_match]
attacks = [e for e in events if e.threat_intel_match]

# 4. Train on normal baseline:
from src import DetectionEngine
engine = DetectionEngine()
engine.train(normal[:5000], save_models=True)

# 5. Test detection:
results = engine.detect(attacks[:100], generate_alerts=True)

# 6. Review alerts:
for alert in results['alerts']:
    print(f"{alert.severity}: {alert.title}")

""")


def main():
    """Run examples based on available data."""

    print("Real Data Training Examples")
    print("=" * 80)

    # Show quick start guide first
    quick_start_guide()

    print("\n" + "=" * 80)
    print("Attempting to run examples with available data...")
    print("=" * 80)

    # Try each example (will skip if data not available)
    try:
        example_1_train_with_cicids()
    except Exception as e:
        print(f"Example 1 skipped: {e}")

    try:
        example_2_train_with_your_logs()
    except Exception as e:
        print(f"Example 2 skipped: {e}")

    try:
        example_3_train_with_elasticsearch()
    except Exception as e:
        print(f"Example 3 skipped: {e}")

    print("\n" + "=" * 80)
    print("To run specific examples, download the datasets first!")
    print("See the quick start guide above for instructions.")
    print("=" * 80)


if __name__ == "__main__":
    main()
