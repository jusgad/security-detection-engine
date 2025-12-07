# Data Integration Guide

This directory contains parsers and examples for integrating real security data with the Detection Engine.

## Available Parsers

### 1. `parse_syslog.py` - Linux System Logs
Parse authentication logs (auth.log, secure, syslog).

**Supported events:**
- SSH login attempts (success/failed)
- Sudo command execution
- PAM authentication

**Usage:**
```python
from parse_syslog import SyslogParser

parser = SyslogParser()
events = parser.parse_file('/var/log/auth.log')
```

### 2. `parse_csv_dataset.py` - CSV Security Datasets
Parse popular public security datasets.

**Supported formats:**
- CICIDS2017/2018
- NSL-KDD
- Generic CSV (with custom mapping)

**Usage:**
```python
from parse_csv_dataset import CSVDatasetParser

parser = CSVDatasetParser()

# CICIDS2017
events = parser.parse_cicids2017('Friday-WorkingHours.csv')

# NSL-KDD
events = parser.parse_nsl_kdd('KDDTrain+.txt')

# Generic CSV
mapping = {
    'timestamp': 'datetime_column',
    'source_ip': 'src_ip_column',
    'user': 'username_column'
}
events = parser.parse_generic_csv('your_data.csv', mapping)
```

### 3. `parse_json_logs.py` - JSON/JSONL Logs
Parse modern JSON-based log formats.

**Supported formats:**
- Elasticsearch exports (ECS format)
- AWS CloudTrail
- Generic JSONL
- Splunk exports

**Usage:**
```python
from parse_json_logs import JSONLogParser

parser = JSONLogParser()

# Elasticsearch
events = parser.parse_elasticsearch_export('elastic_export.jsonl')

# AWS CloudTrail
events = parser.parse_aws_cloudtrail('cloudtrail.json')

# Generic JSONL
mapping = {'source_ip': 'src_ip', 'user': 'username'}
events = parser.parse_jsonl_file('logs.jsonl', mapping)
```

## Quick Start with Real Data

### Option 1: Public Datasets (Recommended for Learning)

#### CICIDS2017 - Network Traffic Dataset
```bash
# 1. Download
wget https://www.unb.ca/cic/datasets/ids-2017.html
# (Select Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv)

# 2. Parse and train
python train_with_real_data.py
```

#### NSL-KDD - Classic IDS Dataset
```bash
# 1. Download
wget https://www.unb.ca/cic/datasets/nsl.html

# 2. Use in code
from parse_csv_dataset import CSVDatasetParser
parser = CSVDatasetParser()
events = parser.parse_nsl_kdd('KDDTrain+.txt')
```

### Option 2: Your Own Infrastructure Logs

#### Linux Server Logs
```python
from src import DetectionEngine
from parse_syslog import SyslogParser

# Parse auth logs
parser = SyslogParser()
events = parser.parse_file('/var/log/auth.log')

# Filter to last 7 days for baseline
from datetime import datetime, timedelta
week_ago = datetime.now() - timedelta(days=7)
recent_events = [e for e in events if e.timestamp > week_ago]

# Train
engine = DetectionEngine()
engine.train(recent_events, save_models=True)
```

#### Elasticsearch Logs
```bash
# 1. Export from Elasticsearch
elasticdump \
  --input=http://localhost:9200/logs-* \
  --output=elastic_export.jsonl \
  --type=data \
  --limit=10000

# 2. Parse and train
python
>>> from parse_json_logs import JSONLogParser
>>> from src import DetectionEngine
>>>
>>> parser = JSONLogParser()
>>> events = parser.parse_elasticsearch_export('elastic_export.jsonl')
>>>
>>> engine = DetectionEngine()
>>> engine.train(events[:5000], save_models=True)
```

#### Firewall/Network Logs
```python
# If your firewall exports syslog:
from parse_syslog import SyslogParser
events = parser.parse_file('firewall.log')

# If it exports CSV:
from parse_csv_dataset import CSVDatasetParser
mapping = {
    'timestamp': 'date_time',
    'source_ip': 'src',
    'destination_ip': 'dst',
    'bytes_sent': 'bytes'
}
events = parser.parse_generic_csv('firewall.csv', mapping)
```

## Public Dataset Sources

### Network Traffic
- **CICIDS2017**: https://www.unb.ca/cic/datasets/ids-2017.html
  - Multiple attack types, labeled data
  - Size: ~2GB per day
  - Best for: Network anomaly detection

- **UNSW-NB15**: https://research.unsw.edu.au/projects/unsw-nb15-dataset
  - Modern attack types
  - Size: ~100GB
  - Best for: Modern threat detection

### System & Authentication Logs
- **LANL Cyber Dataset**: https://csr.lanl.gov/data/cyber1/
  - 90 days of enterprise data
  - Size: ~50GB
  - Best for: Insider threats, lateral movement

- **Los Alamos Auth Logs**: https://csr.lanl.gov/data/auth/
  - Authentication events
  - Best for: User behavior analysis

### Web Application
- **HTTP DATASET CSIC 2010**: http://www.isi.csic.es/dataset/
  - Web attack patterns
  - Best for: Web application security

### Malware & EDR
- **EMBER**: https://github.com/elastic/ember
  - 1.1M PE files
  - Best for: Malware detection

- **SOREL-20M**: https://github.com/sophos/SOREL-20M
  - 20M files with labels
  - Best for: Advanced malware analysis

## Common Workflows

### Workflow 1: Training with Public Dataset
```python
from src import DetectionEngine
from parse_csv_dataset import CSVDatasetParser

# 1. Parse dataset
parser = CSVDatasetParser()
all_events = parser.parse_cicids2017('cicids.csv', limit=50000)

# 2. Separate normal from attacks
normal = [e for e in all_events if not e.threat_intel_match]
attacks = [e for e in all_events if e.threat_intel_match]

print(f"Normal: {len(normal)}, Attacks: {len(attacks)}")

# 3. Train on normal baseline
engine = DetectionEngine()
engine.train(normal[:10000], save_models=True)

# 4. Test on attacks
results = engine.detect(attacks[:500], generate_alerts=True)

print(f"Detection rate: {results['anomalies_count']/len(attacks[:500])*100:.1f}%")
```

### Workflow 2: Training with Your Logs
```python
from src import DetectionEngine
from parse_syslog import SyslogParser

# 1. Parse your logs
parser = SyslogParser()
events = parser.parse_file('/var/log/auth.log')

# 2. Split training/test (80/20)
split = int(len(events) * 0.8)
train_events = events[:split]
test_events = events[split:]

# 3. Train
engine = DetectionEngine()
engine.train(train_events, save_models=True)

# 4. Test
results = engine.detect(test_events, generate_alerts=True)

# 5. Review high-severity alerts
critical = [a for a in results['alerts'] if a.severity.value == 'critical']
for alert in critical:
    print(f"⚠️  {alert.title}")
    print(f"   User: {alert.event.user}, IP: {alert.event.source_ip}")
```

### Workflow 3: Continuous Learning
```python
from src import DetectionEngine
from datetime import datetime, timedelta

engine = DetectionEngine()

# Load existing models
try:
    engine.load_models()
    print("Loaded existing models")
except:
    # Train new models with 7-day baseline
    baseline_events = get_last_n_days_events(7)
    engine.train(baseline_events, save_models=True)

# Detect on today's events
today_events = get_today_events()
results = engine.detect(today_events, generate_alerts=True)

# Review and export
engine.export_alerts(results['alerts'], f'alerts_{datetime.now():%Y%m%d}.json')

# Retrain weekly with updated baseline
if datetime.now().weekday() == 0:  # Monday
    weekly_events = get_last_n_days_events(7)
    engine.train(weekly_events, save_models=True)
    print("Models retrained with new baseline")
```

## Creating Custom Parsers

### Template for Custom Parser
```python
from src.models import SecurityEvent, EventCategory
from datetime import datetime

class MyCustomParser:
    """Parse your custom log format."""

    def parse_file(self, file_path: str):
        events = []

        with open(file_path, 'r') as f:
            for line in f:
                # Your parsing logic
                fields = self.parse_line(line)

                if fields:
                    event = SecurityEvent(
                        timestamp=fields.get('timestamp', datetime.utcnow()),
                        event_id=fields['id'],
                        source="MySource",
                        category=EventCategory.NETWORK,
                        user=fields.get('user'),
                        source_ip=fields.get('src_ip'),
                        # ... map other fields
                    )
                    events.append(event)

        return events

    def parse_line(self, line: str):
        """Implement your parsing logic."""
        # Use regex, JSON parsing, or custom logic
        pass
```

## Troubleshooting

### "Not enough training data"
- **Solution**: Collect at least 100-500 events for initial training
- Better: 1000+ events for robust baseline

### "Too many false positives"
- **Solution**: Adjust thresholds in `config/detection_config.yaml`
- Increase `contamination` rate
- Use more training data to better establish baseline

### "Missing detections"
- **Solution**: Lower detection thresholds
- Ensure training data represents true normal behavior
- Add more detection methods

### "Parsing errors"
- **Solution**: Check log format matches parser expectations
- Use `raw_data` field to inspect problematic events
- Create custom parser for your specific format

## Best Practices

1. **Training Data Quality**
   - Use only normal/benign events for training
   - Minimum 500-1000 events recommended
   - Cover different time periods (working hours + off-hours)

2. **Baseline Updates**
   - Retrain weekly/monthly with recent normal data
   - Keep models versioned
   - Monitor for concept drift

3. **Feature Engineering**
   - Enrich events with context (geo, threat intel)
   - Add business context (asset criticality)
   - Time-based features (hour, day of week)

4. **Alert Management**
   - Start with higher thresholds
   - Gradually tune based on feedback
   - Use rate limiting to prevent fatigue

## Next Steps

1. Choose a data source (public dataset or your logs)
2. Use appropriate parser
3. Train detection engine
4. Review and tune alerts
5. Integrate into your SOC workflow

For more examples, see `train_with_real_data.py`.
