# Security Data Sources - Complete Guide

Comprehensive list of data sources for training the Security Detection Engine.

## 🎓 Public Datasets (Free)

### Network Traffic & IDS

#### **CICIDS2017** ⭐ Recommended for Beginners
- **URL**: https://www.unb.ca/cic/datasets/ids-2017.html
- **Size**: ~7GB (full week), individual days ~700MB-2GB
- **Format**: CSV (pre-extracted features from PCAP)
- **Contains**:
  - Normal traffic
  - Brute Force, DoS, DDoS, Web attacks
  - Infiltration, Botnet, Port scans
- **Best for**: Network anomaly detection, attack classification
- **Parser**: `parse_csv_dataset.py` → `parse_cicids2017()`

**Quick Download**:
```bash
# Registration required at UNB website
# Then download Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
```

#### **CICIDS2018**
- **URL**: https://www.unb.ca/cic/datasets/ids-2018.html
- **Similar to CICIDS2017** but with updated attack types

#### **NSL-KDD** ⭐ Great for Learning
- **URL**: https://www.unb.ca/cic/datasets/nsl.html
- **Mirror**: https://github.com/defcom17/NSL_KDD
- **Size**: ~50MB
- **Format**: CSV (41 features)
- **Contains**: Network intrusion patterns
- **Best for**: Classic IDS testing, benchmarking
- **Parser**: `parse_csv_dataset.py` → `parse_nsl_kdd()`

**Quick Download**:
```bash
cd examples/data_integration
./download_sample_dataset.sh
# Select option 1
```

#### **UNSW-NB15**
- **URL**: https://research.unsw.edu.au/projects/unsw-nb15-dataset
- **Size**: ~100GB (full), 700MB (features)
- **Format**: CSV + PCAP
- **Contains**: Modern network attacks (2015)
- **Best for**: Modern threat detection

#### **CTU-13**
- **URL**: https://www.stratosphereips.org/datasets-ctu13
- **Contains**: Real botnet traffic from malware
- **Format**: NetFlow, PCAP
- **Best for**: Botnet detection, C2 analysis

### System & Authentication Logs

#### **LANL Cyber Dataset** ⭐ Excellent for Insider Threats
- **URL**: https://csr.lanl.gov/data/cyber1/
- **Size**: ~50GB
- **Contains**: 90 days of enterprise logs
  - Authentication (58 days)
  - Process creation
  - Network flows
  - DNS queries
- **Best for**: Lateral movement, insider threats, user behavior
- **Format**: CSV

**Example Events**:
- `auth.txt`: User authentication events
- `proc.txt`: Process start/stop
- `flows.txt`: Network connections
- `dns.txt`: DNS queries

#### **Los Alamos Auth Logs**
- **URL**: https://csr.lanl.gov/data/auth/
- **Size**: ~3GB
- **Contains**: Authentication events only
- **Best for**: User behavior profiling

### Web Application Security

#### **HTTP DATASET CSIC 2010**
- **URL**: http://www.isi.csic.es/dataset/
- **Size**: ~50MB
- **Contains**:
  - 36,000 normal requests
  - 25,000 attack requests (SQLi, XSS, LDAP injection, etc.)
- **Format**: Text/HTTP
- **Best for**: Web application firewalls, attack detection

#### **ADFA Intrusion Detection Datasets**
- **URL**: https://www.unsw.adfa.edu.au/unsw-canberra-cyber/cybersecurity/ADFA-IDS-Datasets/
- **Contains**: Linux and Windows system call traces
- **Best for**: Host-based intrusion detection

### Cloud Security

#### **AWS CloudTrail Sample**
- **URL**: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-examples.html
- **Format**: JSON
- **Contains**: AWS API calls and events
- **Parser**: `parse_json_logs.py` → `parse_aws_cloudtrail()`

### Malware & Endpoint

#### **EMBER** (Elastic Malware Benchmark)
- **URL**: https://github.com/elastic/ember
- **Size**: ~1.1M PE files
- **Contains**: Labeled malware samples
- **Best for**: Malware detection, binary analysis

#### **SOREL-20M**
- **URL**: https://github.com/sophos/SOREL-20M
- **Size**: 20 million files
- **Contains**: PE files with labels and features
- **Best for**: Large-scale malware research

#### **VirusTotal**
- **URL**: https://www.virustotal.com/gui/intelligence-overview
- **API Access**: Free tier available
- **Best for**: Threat intelligence enrichment

### Windows Event Logs

#### **EVTX Attack Samples** ⭐ Great for Windows
- **URL**: https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES
- **Size**: ~100MB
- **Contains**: Real Windows event logs from attacks
- **Format**: EVTX (Windows Event Log format)
- **Best for**: Windows attack detection

**Quick Download**:
```bash
cd examples/data_integration
./download_sample_dataset.sh
# Select option 3
```

#### **SANS DFIR Datasets**
- **URL**: https://www.sans.org/blog/dfir-dataset-web-server-compromise/
- **Contains**: Various incident response scenarios

### Honeypot Data

#### **Kyoto University Honeypot**
- **URL**: http://www.takakura.com/Kyoto_data/
- **Size**: Daily updates (3+ years of data)
- **Contains**: Real attack traffic captured by honeypots
- **Format**: CSV
- **Best for**: Real-world attack patterns

## 🏢 Your Own Infrastructure

### Linux/Unix Systems

#### Auth Logs
```bash
# Location
/var/log/auth.log      # Debian/Ubuntu
/var/log/secure        # RedHat/CentOS/Fedora

# Parser
from parse_syslog import SyslogParser
events = parser.parse_file('/var/log/auth.log')
```

#### System Logs
```bash
/var/log/syslog        # General system logs
/var/log/messages      # System messages
```

#### Application Logs
```bash
/var/log/apache2/access.log    # Apache
/var/log/nginx/access.log      # Nginx
/var/log/mysql/mysql.log       # MySQL
```

### Windows Systems

#### Event Logs
```powershell
# Export to CSV
Get-WinEvent -LogName Security |
  Export-Csv -Path security_events.csv

# Common Event IDs:
# 4624 - Successful logon
# 4625 - Failed logon
# 4648 - Logon using explicit credentials
# 4672 - Special privileges assigned
```

#### PowerShell Script Logging
```powershell
Get-WinEvent -LogName "Microsoft-Windows-PowerShell/Operational"
```

### Network Devices

#### Firewall Logs
Most firewalls can export to syslog format:
- pfSense: Status → System Logs
- Cisco ASA: `logging host`
- Fortinet: Log & Report → Log Settings

#### Switch/Router
```bash
# Cisco IOS
logging host <your-server>
logging trap informational
```

### SIEM Platforms

#### Splunk
```bash
# Export search results
# In Splunk UI: Search → Export → JSON

# Or via REST API
curl -u admin:password \
  "https://localhost:8089/services/search/jobs/export" \
  -d search="search index=* earliest=-7d"
```

#### Elasticsearch
```bash
# Install elasticdump
npm install -g elasticdump

# Export
elasticdump \
  --input=http://localhost:9200/logs-* \
  --output=export.jsonl \
  --type=data \
  --limit=10000
```

#### QRadar
```bash
# Use AQL (Ariel Query Language) API
curl -X POST https://qradar/api/ariel/searches \
  -H "SEC: $TOKEN" \
  -d "query_expression=SELECT * FROM events LAST 7 DAYS"
```

### Cloud Platforms

#### AWS
```bash
# CloudTrail
aws cloudtrail lookup-events \
  --max-results 1000 > cloudtrail.json

# VPC Flow Logs
aws ec2 describe-flow-logs
```

#### Azure
```bash
# Activity Logs
az monitor activity-log list \
  --start-time 2025-12-01 > azure_logs.json
```

#### GCP
```bash
# Cloud Audit Logs
gcloud logging read \
  --format json \
  --limit 10000 > gcp_logs.json
```

## 🔧 Data Collection Tools

### Log Shippers

#### **Filebeat** (Elastic)
```yaml
# filebeat.yml
filebeat.inputs:
- type: log
  paths:
    - /var/log/auth.log
output.file:
  path: "/tmp/filebeat"
  filename: events.jsonl
```

#### **Logstash**
```ruby
input {
  file { path => "/var/log/auth.log" }
}
output {
  file { path => "/tmp/output.jsonl" }
}
```

#### **Fluentd**
```
<source>
  @type tail
  path /var/log/auth.log
  tag system.auth
</source>
```

### Network Capture

#### **tcpdump**
```bash
# Capture traffic
tcpdump -i eth0 -w capture.pcap

# Convert to features with CICFlowMeter
# https://github.com/ahlashkari/CICFlowMeter
```

#### **Wireshark/tshark**
```bash
# Export to JSON
tshark -r capture.pcap -T json > traffic.json
```

## 📊 Recommended Data Collection Strategy

### For Learning (Public Datasets)

**Week 1: Start Simple**
```
1. Download NSL-KDD (5MB)
   ./download_sample_dataset.sh

2. Train and test
   python train_with_real_data.py
```

**Week 2: Network Traffic**
```
1. Download CICIDS2017 Friday afternoon (~700MB)
2. Parse and train
3. Compare detection rates
```

**Week 3: System Logs**
```
1. Use your own /var/log/auth.log
2. Train on 7 days of normal behavior
3. Test detection on known attacks
```

### For Production (Your Infrastructure)

**Phase 1: Baseline (2-4 weeks)**
```
1. Collect normal traffic:
   - Authentication logs (daily)
   - Network flows (sample 10%)
   - Process creation events

2. Ensure only normal behavior:
   - No active incidents
   - Typical business hours
   - Representative workload
```

**Phase 2: Training**
```
1. Aggregate 1-2 weeks of normal data
2. Train detection models
3. Save models for production
```

**Phase 3: Detection**
```
1. Run detection on new events
2. Review alerts daily
3. Tune thresholds weekly
4. Retrain monthly
```

## 🎯 Quick Start Checklist

- [ ] Choose a data source:
  - [ ] Public dataset (NSL-KDD recommended)
  - [ ] Your own logs (/var/log/auth.log)
  - [ ] SIEM export (Elasticsearch/Splunk)

- [ ] Download/collect data:
  - [ ] Run `./download_sample_dataset.sh` OR
  - [ ] Export from your systems

- [ ] Parse data:
  - [ ] Use appropriate parser (CSV/JSON/Syslog)
  - [ ] Verify events parse correctly

- [ ] Separate normal/attack:
  - [ ] Normal for training
  - [ ] Attacks for testing

- [ ] Train engine:
  ```python
  engine.train(normal_events, save_models=True)
  ```

- [ ] Test detection:
  ```python
  results = engine.detect(test_events)
  ```

- [ ] Review and tune:
  - [ ] Check detection rate
  - [ ] Adjust thresholds if needed
  - [ ] Export alerts

## 📚 Additional Resources

### Tutorials
- **NSL-KDD Tutorial**: https://www.unb.ca/cic/datasets/nsl.html
- **CICIDS Documentation**: https://www.unb.ca/cic/datasets/ids-2017.html

### Tools
- **CICFlowMeter**: PCAP to features - https://github.com/ahlashkari/CICFlowMeter
- **python-evtx**: Parse Windows EVTX - https://github.com/williballenthin/python-evtx
- **elasticdump**: Export from Elasticsearch - https://github.com/elasticsearch-dump/elasticsearch-dump

### Standards
- **ECS (Elastic Common Schema)**: https://www.elastic.co/guide/en/ecs/current/
- **OCSF (Open Cybersecurity Schema)**: https://github.com/ocsf/ocsf-schema
- **Syslog RFC**: https://datatracker.ietf.org/doc/html/rfc5424

---

**Need help?** Check the parsers in `examples/data_integration/` or open an issue!
