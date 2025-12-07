# Fuentes de Datos de Seguridad - Guía Completa

Lista completa de fuentes de datos para entrenar el Motor de Detección de Seguridad.

## 🎓 Datasets Públicos (Gratuitos)

### Tráfico de Red e IDS

#### **CICIDS2017** ⭐ Recomendado para Principiantes
- **URL**: https://www.unb.ca/cic/datasets/ids-2017.html
- **Tamaño**: ~7GB (semana completa), días individuales ~700MB-2GB
- **Formato**: CSV (features pre-extraídas de PCAP)
- **Contiene**:
  - Tráfico normal
  - Brute Force, DoS, DDoS, Ataques web
  - Infiltración, Botnet, Escaneo de puertos
- **Mejor para**: Detección de anomalías de red, clasificación de ataques
- **Parser**: `parse_csv_dataset.py` → `parse_cicids2017()`

**Descarga Rápida**:
```bash
# Registro requerido en sitio web de UNB
# Luego descargar Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
```

#### **CICIDS2018**
- **URL**: https://www.unb.ca/cic/datasets/ids-2018.html
- **Similar a CICIDS2017** pero con tipos de ataque actualizados

#### **NSL-KDD** ⭐ Excelente para Aprender
- **URL**: https://www.unb.ca/cic/datasets/nsl.html
- **Espejo**: https://github.com/defcom17/NSL_KDD
- **Tamaño**: ~50MB
- **Formato**: CSV (41 features)
- **Contiene**: Patrones de intrusión de red
- **Mejor para**: Testing clásico de IDS, benchmarking
- **Parser**: `parse_csv_dataset.py` → `parse_nsl_kdd()`

**Descarga Rápida**:
```bash
cd examples/data_integration
./download_sample_dataset.sh
# Seleccionar opción 1
```

#### **UNSW-NB15**
- **URL**: https://research.unsw.edu.au/projects/unsw-nb15-dataset
- **Tamaño**: ~100GB (completo), 700MB (features)
- **Formato**: CSV + PCAP
- **Contiene**: Ataques de red modernos (2015)
- **Mejor para**: Detección de amenazas modernas

#### **CTU-13**
- **URL**: https://www.stratosphereips.org/datasets-ctu13
- **Contiene**: Tráfico real de botnet desde malware
- **Formato**: NetFlow, PCAP
- **Mejor para**: Detección de botnet, análisis C2

### Logs de Sistema y Autenticación

#### **LANL Cyber Dataset** ⭐ Excelente para Amenazas Internas
- **URL**: https://csr.lanl.gov/data/cyber1/
- **Tamaño**: ~50GB
- **Contiene**: 90 días de logs empresariales
  - Autenticación (58 días)
  - Creación de procesos
  - Flujos de red
  - Consultas DNS
- **Mejor para**: Movimiento lateral, amenazas internas, comportamiento de usuarios
- **Formato**: CSV

**Eventos de Ejemplo**:
- `auth.txt`: Eventos de autenticación de usuarios
- `proc.txt`: Inicio/detención de procesos
- `flows.txt`: Conexiones de red
- `dns.txt`: Consultas DNS

#### **Los Alamos Auth Logs**
- **URL**: https://csr.lanl.gov/data/auth/
- **Tamaño**: ~3GB
- **Contiene**: Solo eventos de autenticación
- **Mejor para**: Perfilado de comportamiento de usuarios

### Seguridad de Aplicaciones Web

#### **HTTP DATASET CSIC 2010**
- **URL**: http://www.isi.csic.es/dataset/
- **Tamaño**: ~50MB
- **Contiene**:
  - 36,000 peticiones normales
  - 25,000 peticiones de ataque (SQLi, XSS, inyección LDAP, etc.)
- **Formato**: Texto/HTTP
- **Mejor para**: Firewalls de aplicación web, detección de ataques

#### **ADFA Intrusion Detection Datasets**
- **URL**: https://www.unsw.adfa.edu.au/unsw-canberra-cyber/cybersecurity/ADFA-IDS-Datasets/
- **Contiene**: Trazas de llamadas del sistema Linux y Windows
- **Mejor para**: Detección de intrusiones basada en host

### Seguridad Cloud

#### **Muestra de AWS CloudTrail**
- **URL**: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-examples.html
- **Formato**: JSON
- **Contiene**: Llamadas a API de AWS y eventos
- **Parser**: `parse_json_logs.py` → `parse_aws_cloudtrail()`

### Malware y Endpoint

#### **EMBER** (Elastic Malware Benchmark)
- **URL**: https://github.com/elastic/ember
- **Tamaño**: ~1.1M archivos PE
- **Contiene**: Muestras de malware etiquetadas
- **Mejor para**: Detección de malware, análisis binario

#### **SOREL-20M**
- **URL**: https://github.com/sophos/SOREL-20M
- **Tamaño**: 20 millones de archivos
- **Contiene**: Archivos PE con etiquetas y features
- **Mejor para**: Investigación de malware a gran escala

#### **VirusTotal**
- **URL**: https://www.virustotal.com/gui/intelligence-overview
- **Acceso API**: Tier gratuito disponible
- **Mejor para**: Enriquecimiento de threat intelligence

### Logs de Eventos de Windows

#### **EVTX Attack Samples** ⭐ Excelente para Windows
- **URL**: https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES
- **Tamaño**: ~100MB
- **Contiene**: Logs de eventos de Windows reales de ataques
- **Formato**: EVTX (formato Windows Event Log)
- **Mejor para**: Detección de ataques en Windows

**Descarga Rápida**:
```bash
cd examples/data_integration
./download_sample_dataset.sh
# Seleccionar opción 3
```

#### **Datasets DFIR de SANS**
- **URL**: https://www.sans.org/blog/dfir-dataset-web-server-compromise/
- **Contiene**: Varios escenarios de respuesta a incidentes

### Datos de Honeypot

#### **Kyoto University Honeypot**
- **URL**: http://www.takakura.com/Kyoto_data/
- **Tamaño**: Actualizaciones diarias (3+ años de datos)
- **Contiene**: Tráfico de ataque real capturado por honeypots
- **Formato**: CSV
- **Mejor para**: Patrones de ataque del mundo real

## 🏢 Tu Propia Infraestructura

### Sistemas Linux/Unix

#### Logs de Autenticación
```bash
# Ubicación
/var/log/auth.log      # Debian/Ubuntu
/var/log/secure        # RedHat/CentOS/Fedora

# Parser
from parse_syslog import SyslogParser
events = parser.parse_file('/var/log/auth.log')
```

#### Logs del Sistema
```bash
/var/log/syslog        # Logs generales del sistema
/var/log/messages      # Mensajes del sistema
```

#### Logs de Aplicación
```bash
/var/log/apache2/access.log    # Apache
/var/log/nginx/access.log      # Nginx
/var/log/mysql/mysql.log       # MySQL
```

### Sistemas Windows

#### Event Logs
```powershell
# Exportar a CSV
Get-WinEvent -LogName Security |
  Export-Csv -Path security_events.csv

# Event IDs comunes:
# 4624 - Inicio de sesión exitoso
# 4625 - Inicio de sesión fallido
# 4648 - Inicio de sesión con credenciales explícitas
# 4672 - Privilegios especiales asignados
```

#### Logging de Scripts de PowerShell
```powershell
Get-WinEvent -LogName "Microsoft-Windows-PowerShell/Operational"
```

### Dispositivos de Red

#### Logs de Firewall
La mayoría de firewalls pueden exportar a formato syslog:
- pfSense: Estado → Logs del Sistema
- Cisco ASA: `logging host`
- Fortinet: Log & Report → Configuración de Logs

#### Switch/Router
```bash
# Cisco IOS
logging host <tu-servidor>
logging trap informational
```

### Plataformas SIEM

#### Splunk
```bash
# Exportar resultados de búsqueda
# En UI de Splunk: Buscar → Exportar → JSON

# O vía API REST
curl -u admin:password \
  "https://localhost:8089/services/search/jobs/export" \
  -d search="search index=* earliest=-7d"
```

#### Elasticsearch
```bash
# Instalar elasticdump
npm install -g elasticdump

# Exportar
elasticdump \
  --input=http://localhost:9200/logs-* \
  --output=export.jsonl \
  --type=data \
  --limit=10000
```

#### QRadar
```bash
# Usar API AQL (Ariel Query Language)
curl -X POST https://qradar/api/ariel/searches \
  -H "SEC: $TOKEN" \
  -d "query_expression=SELECT * FROM events LAST 7 DAYS"
```

### Plataformas Cloud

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

## 🔧 Herramientas de Recolección de Datos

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

### Captura de Red

#### **tcpdump**
```bash
# Capturar tráfico
tcpdump -i eth0 -w capture.pcap

# Convertir a features con CICFlowMeter
# https://github.com/ahlashkari/CICFlowMeter
```

#### **Wireshark/tshark**
```bash
# Exportar a JSON
tshark -r capture.pcap -T json > traffic.json
```

## 📊 Estrategia de Recolección de Datos Recomendada

### Para Aprendizaje (Datasets Públicos)

**Semana 1: Empezar Simple**
```
1. Descargar NSL-KDD (5MB)
   ./download_sample_dataset.sh

2. Entrenar y probar
   python train_with_real_data.py
```

**Semana 2: Tráfico de Red**
```
1. Descargar CICIDS2017 viernes tarde (~700MB)
2. Parsear y entrenar
3. Comparar tasas de detección
```

**Semana 3: Logs del Sistema**
```
1. Usar tu propio /var/log/auth.log
2. Entrenar con 7 días de comportamiento normal
3. Probar detección en ataques conocidos
```

### Para Producción (Tu Infraestructura)

**Fase 1: Baseline (2-4 semanas)**
```
1. Recolectar tráfico normal:
   - Logs de autenticación (diarios)
   - Flujos de red (muestra 10%)
   - Eventos de creación de procesos

2. Asegurar solo comportamiento normal:
   - Sin incidentes activos
   - Horarios de negocio típicos
   - Carga de trabajo representativa
```

**Fase 2: Entrenamiento**
```
1. Agregar 1-2 semanas de datos normales
2. Entrenar modelos de detección
3. Guardar modelos para producción
```

**Fase 3: Detección**
```
1. Ejecutar detección en eventos nuevos
2. Revisar alertas diariamente
3. Ajustar umbrales semanalmente
4. Re-entrenar mensualmente
```

## 🎯 Checklist de Inicio Rápido

- [ ] Elegir una fuente de datos:
  - [ ] Dataset público (NSL-KDD recomendado)
  - [ ] Tus propios logs (/var/log/auth.log)
  - [ ] Exportación SIEM (Elasticsearch/Splunk)

- [ ] Descargar/recolectar datos:
  - [ ] Ejecutar `./download_sample_dataset.sh` O
  - [ ] Exportar desde tus sistemas

- [ ] Parsear datos:
  - [ ] Usar parser apropiado (CSV/JSON/Syslog)
  - [ ] Verificar que eventos se parsean correctamente

- [ ] Separar normal/ataque:
  - [ ] Normal para entrenamiento
  - [ ] Ataques para testing

- [ ] Entrenar motor:
  ```python
  engine.train(normal_events, save_models=True)
  ```

- [ ] Probar detección:
  ```python
  results = engine.detect(test_events)
  ```

- [ ] Revisar y ajustar:
  - [ ] Verificar tasa de detección
  - [ ] Ajustar umbrales si es necesario
  - [ ] Exportar alertas

## 📚 Recursos Adicionales

### Tutoriales
- **Tutorial NSL-KDD**: https://www.unb.ca/cic/datasets/nsl.html
- **Documentación CICIDS**: https://www.unb.ca/cic/datasets/ids-2017.html

### Herramientas
- **CICFlowMeter**: PCAP a features - https://github.com/ahlashkari/CICFlowMeter
- **python-evtx**: Parsear EVTX de Windows - https://github.com/williballenthin/python-evtx
- **elasticdump**: Exportar desde Elasticsearch - https://github.com/elasticsearch-dump/elasticsearch-dump

### Estándares
- **ECS (Elastic Common Schema)**: https://www.elastic.co/guide/en/ecs/current/
- **OCSF (Open Cybersecurity Schema)**: https://github.com/ocsf/ocsf-schema
- **Syslog RFC**: https://datatracker.ietf.org/doc/html/rfc5424

---

**¿Necesitas ayuda?** Revisa los parsers en `examples/data_integration/` o abre un issue!
