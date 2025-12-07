# Mejores Prácticas - Motor de Detección de Seguridad

**Versión**: 1.0.0
**Fecha**: Diciembre 2025

---

## 📑 Tabla de Contenidos

1. [Recolección y Calidad de Datos](#recolección-y-calidad-de-datos)
2. [Entrenamiento de Modelos](#entrenamiento-de-modelos)
3. [Operación Diaria](#operación-diaria)
4. [Gestión de Alertas](#gestión-de-alertas)
5. [Seguridad del Sistema](#seguridad-del-sistema)
6. [Rendimiento y Escalabilidad](#rendimiento-y-escalabilidad)
7. [Mantenimiento](#mantenimiento)
8. [Documentación y Auditoría](#documentación-y-auditoría)

---

## Recolección y Calidad de Datos

### ✅ DO: Normalizar Datos en la Fuente

```python
# BIEN: Normalizar al parsear
evento = SecurityEvent(
    timestamp=datetime.fromisoformat(raw_timestamp),
    source_ip=normalize_ip(raw_ip),  # Función de normalización
    user=raw_user.lower().strip(),   # Consistencia
    category=EventCategory.AUTHENTICATION
)
```

```python
# MAL: Datos inconsistentes
evento = SecurityEvent(
    source_ip="192.168.001.100",  # Formato inconsistente
    user="JOHN.DOE ",             # Mayúsculas y espacios
)
```

**Por qué**: Datos consistentes mejoran la detección y reducen falsos positivos.

---

### ✅ DO: Enriquecer Eventos Tempranamente

```python
# Agregar contexto en el momento de ingesta
evento.asset_criticality = obtener_criticidad_desde_cmdb(evento.hostname)
evento.geo_location = geoip_lookup(evento.source_ip)
evento.threat_intel_match = check_threat_feeds(evento.source_ip)
```

**Por qué**: El contexto enriquecido mejora la precisión del scoring.

---

### ❌ DON'T: Usar Datos con Ataques para Entrenamiento

```python
# MAL: Incluir ataques en baseline
todos_eventos = obtener_eventos_completos()
engine.train(todos_eventos)  # Incluye ataques!
```

```python
# BIEN: Solo eventos normales
eventos_normales = [
    e for e in todos_eventos
    if not e.threat_intel_match  # Excluir ataques conocidos
]
engine.train(eventos_normales)
```

**Por qué**: Entrenar con ataques "normaliza" el comportamiento malicioso.

---

### ✅ DO: Validar Calidad de Datos

```python
from validate_parsed_data import DataValidator

validator = DataValidator()
report = validator.validate_events(eventos)

if not report['ready_for_training']:
    print("⚠ Datos no listos:")
    for issue in report['issues']:
        print(f"  - {issue}")
    sys.exit(1)
```

**Por qué**: Datos de mala calidad = Modelos de mala calidad.

---

## Entrenamiento de Modelos

### ✅ DO: Usar Ventana de Tiempo Representativa

```python
# BIEN: 1-2 semanas de actividad normal
from datetime import datetime, timedelta

hace_2_semanas = datetime.now() - timedelta(days=14)
eventos_baseline = [
    e for e in eventos
    if hace_2_semanas <= e.timestamp <= datetime.now()
]

engine.train(eventos_baseline)
```

**Recomendaciones por tamaño**:
- **Empresa pequeña (<50 usuarios)**: 7-14 días
- **Empresa mediana (50-500)**: 14-30 días
- **Empresa grande (>500)**: 30-60 días

---

### ❌ DON'T: Entrenar Durante Incidentes

```python
# MAL: Entrenar durante ataque activo
# (puede incluir comportamiento anómalo)
eventos_hoy = obtener_eventos_de_hoy()
engine.train(eventos_hoy)  # ¡Puede haber ataque en curso!
```

```python
# BIEN: Entrenar solo en períodos confirmados normales
# Verificar que no hubo incidentes en el período
if not hubo_incidentes_en_periodo(inicio, fin):
    engine.train(eventos_periodo)
else:
    print("⚠ Período contiene incidente, no entrenar")
```

---

### ✅ DO: Mantener Múltiples Versiones de Modelos

```bash
models_storage/
  isolation_forest_v1_20251201.joblib
  isolation_forest_v2_20251208.joblib  ← Actual
  isolation_forest_v3_20251215.joblib  ← En prueba
```

```python
# Guardar con timestamp
from datetime import datetime

timestamp = datetime.now().strftime('%Y%m%d')
model_path = f"models_storage/isolation_forest_v{timestamp}.joblib"
detector.save_model(model_path)
```

**Por qué**: Permite rollback si nueva versión genera problemas.

---

### ✅ DO: Probar Modelos Antes de Producción

```python
# 1. Entrenar modelo nuevo
engine_nuevo = DetectionEngine()
engine_nuevo.train(datos_nuevos, save_models=False)

# 2. Probar en datos conocidos
resultados_nuevo = engine_nuevo.detect(datos_prueba)

# 3. Comparar con modelo actual
engine_actual = DetectionEngine()
engine_actual.load_models()
resultados_actual = engine_actual.detect(datos_prueba)

# 4. Comparar métricas
print(f"Modelo actual:  {resultados_actual['anomalies_count']} anomalías")
print(f"Modelo nuevo:   {resultados_nuevo['anomalies_count']} anomalías")

# 5. Si mejora, promover a producción
if es_mejor(resultados_nuevo, resultados_actual):
    engine_nuevo.train(datos_nuevos, save_models=True)
```

---

## Operación Diaria

### ✅ DO: Ejecutar Detección Regularmente

```bash
# Cron job - Ejecutar cada hora
0 * * * * /opt/detection-engine/bin/run_detection.sh
```

```python
# run_detection.sh
from src import DetectionEngine
from datetime import datetime, timedelta

engine = DetectionEngine()
engine.load_models()

# Analizar última hora
una_hora_atras = datetime.now() - timedelta(hours=1)
eventos = obtener_eventos_desde(una_hora_atras)

resultados = engine.detect(eventos, generate_alerts=True)

# Exportar con timestamp
timestamp = datetime.now().strftime('%Y%m%d_%H%M')
engine.export_alerts(resultados['alerts'], f'output/alertas_{timestamp}.json')
```

---

### ✅ DO: Revisar Alertas Diariamente

```python
# Script de revisión matutina
import json

# Cargar alertas de últimas 24 horas
with open('output/alertas_*.json') as f:
    alertas = json.load(f)

# Priorizar por severidad
criticas = [a for a in alertas if a['severity'] == 'critical']
altas = [a for a in alertas if a['severity'] == 'high']

print(f"Alertas pendientes:")
print(f"  Críticas: {len(criticas)} - REVISAR AHORA")
print(f"  Altas:    {len(altas)} - Revisar en <1 hora")
```

**Tiempos de respuesta recomendados**:
- **Críticas**: <15 minutos
- **Altas**: <1 hora
- **Medias**: <4 horas
- **Bajas**: <24 horas

---

### ✅ DO: Mantener Registro de Falsos Positivos

```python
# Crear base de datos de FPs
import sqlite3

conn = sqlite3.connect('false_positives.db')
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS false_positives (
        alert_id TEXT,
        fecha DATE,
        usuario TEXT,
        razon TEXT,
        analista TEXT
    )
''')

# Al marcar FP
cursor.execute('''
    INSERT INTO false_positives VALUES (?, ?, ?, ?, ?)
''', (alert_id, fecha, usuario, razon, analista))

conn.commit()
```

**Por qué**: Identificar patrones de FP para ajustar configuración.

---

## Gestión de Alertas

### ✅ DO: Usar Sistema de Tickets

```python
# Integración con sistema de tickets
def crear_ticket_para_alerta(alerta):
    if alerta.severity in ['critical', 'high']:
        ticket = {
            'titulo': alerta.title,
            'descripcion': alerta.description,
            'prioridad': alerta.severity,
            'asignado_a': 'SOC-Team'
        }

        # API de tu sistema de tickets
        crear_ticket_jira(ticket)
        # O ServiceNow, etc.
```

---

### ❌ DON'T: Ignorar Alertas de Baja Severidad

```python
# MAL: Solo revisar críticas
alertas_criticas = [a for a in alertas if a.severity == 'critical']
# Ignora todo lo demás
```

```python
# BIEN: Revisar todo, pero priorizar
def procesar_alertas(alertas):
    # Críticas primero
    for alerta in [a for a in alertas if a.severity == 'critical']:
        investigar_inmediatamente(alerta)

    # Luego altas
    for alerta in [a for a in alertas if a.severity == 'high']:
        investigar_pronto(alerta)

    # Medias y bajas en batch semanal
    alertas_menores = [a for a in alertas if a.severity in ['medium', 'low']]
    if len(alertas_menores) > 100:  # Muestra si hay muchas
        alertas_muestra = random.sample(alertas_menores, 20)
        revisar_muestra(alertas_muestra)
```

**Por qué**: Ataques sofisticados pueden generar señales débiles.

---

### ✅ DO: Documentar Investigaciones

```python
# Agregar notas a alertas
alerta['status'] = 'investigating'
alerta['analyst'] = 'juan.perez'
alerta['notes'] = '''
Investigación inicial:
- Usuario confirmó actividad legítima
- VPN desde hotel durante viaje de negocios
- Geo-location anómala pero justificada
Acción: Cerrar como FP
'''
alerta['resolution'] = 'false_positive'
alerta['closed_at'] = datetime.now()

# Guardar para aprendizaje
with open('investigations/resolved_alerts.json', 'a') as f:
    json.dump(alerta, f)
    f.write('\n')
```

---

## Seguridad del Sistema

### ✅ DO: Proteger Credenciales

```python
# BIEN: Variables de entorno
import os

API_KEY = os.environ.get('THREAT_INTEL_API_KEY')
DB_PASSWORD = os.environ.get('DB_PASSWORD')
```

```python
# MAL: Hardcodear en código
API_KEY = "sk_live_abc123xyz"  # ¡NUNCA!
```

---

### ✅ DO: Encriptar Datos Sensibles

```python
# Encriptar logs antes de almacenar (si contienen PII)
from cryptography.fernet import Fernet

key = Fernet.generate_key()
cipher = Fernet(key)

# Encriptar datos sensibles
evento.user = cipher.encrypt(evento.user.encode()).decode()

# Guardar key en key management system (KMS)
# NO en el código
```

---

### ✅ DO: Implementar RBAC

```python
# Control de acceso basado en roles
class Usuario:
    def __init__(self, nombre, rol):
        self.nombre = nombre
        self.rol = rol

def puede_ver_alertas(usuario, severidad):
    permisos = {
        'analista_junior': ['low', 'medium'],
        'analista_senior': ['low', 'medium', 'high'],
        'soc_lead': ['low', 'medium', 'high', 'critical']
    }
    return severidad in permisos.get(usuario.rol, [])
```

---

### ❌ DON'T: Ejecutar como Root

```bash
# MAL
sudo python detection_engine.py

# BIEN: Usuario dedicado
sudo useradd -r -s /bin/false detection-engine
sudo -u detection-engine python detection_engine.py
```

---

## Rendimiento y Escalabilidad

### ✅ DO: Procesar en Batches

```python
# BIEN: Batch processing
batch_size = 1000

for i in range(0, len(eventos), batch_size):
    batch = eventos[i:i+batch_size]
    resultados_batch = engine.detect(batch)
    procesar_resultados(resultados_batch)
```

```python
# MAL: Uno por uno
for evento in eventos:  # Muy lento
    resultado = engine.detect([evento])
```

---

### ✅ DO: Usar Caching

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def obtener_criticidad_asset(hostname):
    # Cache para evitar consultas repetidas a CMDB
    return cmdb_lookup(hostname)

# Uso
criticidad = obtener_criticidad_asset('server01')  # Primera vez: consulta
criticidad = obtener_criticidad_asset('server01')  # Segunda vez: cache
```

---

### ✅ DO: Monitorear Rendimiento

```python
import time

def detectar_con_metricas(eventos):
    start = time.time()
    resultados = engine.detect(eventos)
    elapsed = time.time() - start

    # Registrar métricas
    throughput = len(eventos) / elapsed
    latency = elapsed

    log_metrics({
        'throughput_eps': throughput,
        'latency_seconds': latency,
        'events_processed': len(eventos)
    })

    if throughput < 100:  # <100 eventos/segundo
        print("⚠ Rendimiento bajo, investigar")

    return resultados
```

---

## Mantenimiento

### ✅ DO: Backup Regular de Modelos

```bash
#!/bin/bash
# backup_models.sh

BACKUP_DIR="/backup/detection-models"
SOURCE_DIR="/opt/detection-engine/models_storage"
DATE=$(date +%Y%m%d)

# Crear backup
tar -czf "$BACKUP_DIR/models_$DATE.tar.gz" -C "$SOURCE_DIR" .

# Mantener últimos 30 días
find "$BACKUP_DIR" -name "models_*.tar.gz" -mtime +30 -delete

# Verificar integridad
tar -tzf "$BACKUP_DIR/models_$DATE.tar.gz" > /dev/null
if [ $? -eq 0 ]; then
    echo "✓ Backup exitoso: models_$DATE.tar.gz"
else
    echo "✗ Error en backup"
    exit 1
fi
```

Programar en cron:
```bash
# Backup diario a las 2 AM
0 2 * * * /usr/local/bin/backup_models.sh
```

---

### ✅ DO: Actualizar Sistema Regularmente

```bash
# Proceso de actualización
# 1. Backup
./backup_models.sh

# 2. Pull latest code
git pull origin main

# 3. Actualizar dependencias
pip install -r requirements.txt --upgrade

# 4. Ejecutar tests
pytest tests/

# 5. Si todo OK, reiniciar servicio
sudo systemctl restart detection-engine
```

---

### ✅ DO: Rotar Logs

```bash
# /etc/logrotate.d/detection-engine
/var/log/detection-engine/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 detection-engine detection-engine
    postrotate
        systemctl reload detection-engine > /dev/null 2>&1 || true
    endscript
}
```

---

## Documentación y Auditoría

### ✅ DO: Mantener Changelog

```markdown
# CHANGELOG.md

## [1.1.0] - 2025-12-15
### Añadido
- Nuevo detector de secuencias LSTM
- Integración con API de VirusTotal

### Cambiado
- Umbral de severidad crítica: 0.90 → 0.95
- Contamination de Isolation Forest: 0.10 → 0.12

### Arreglado
- Bug en parseo de timestamps UTC
```

---

### ✅ DO: Auditar Cambios de Configuración

```python
import json
from datetime import datetime

def registrar_cambio_config(cambio, usuario):
    audit_entry = {
        'timestamp': datetime.now().isoformat(),
        'usuario': usuario,
        'cambio': cambio,
        'config_anterior': cargar_config_actual(),
        'config_nueva': cargar_config_propuesta()
    }

    with open('logs/config_audit.jsonl', 'a') as f:
        json.dump(audit_entry, f)
        f.write('\n')
```

---

### ✅ DO: Documentar Casos de Uso Específicos

```yaml
# casos_uso/brute_force_ssh.yaml
nombre: "Detección de Brute Force SSH"
descripcion: "Detectar intentos de fuerza bruta en SSH"

configuracion:
  detection:
    statistical:
      enabled: true
      z_score_threshold: 2.0
    isolation_forest:
      enabled: false

  scoring:
    thresholds:
      critical: 0.80

notas: |
  - Optimizado para detectar spikes de failed logins
  - Genera ~5-10 alertas/día en ambiente normal
  - FP rate observado: 3%
```

---

## Checklist de Mejores Prácticas

### Diario
- [ ] Revisar alertas críticas y altas
- [ ] Verificar que detección se ejecutó correctamente
- [ ] Monitorear rendimiento del sistema

### Semanal
- [ ] Revisar muestra de alertas medias/bajas
- [ ] Analizar tasa de falsos positivos
- [ ] Revisar logs del sistema

### Mensual
- [ ] Re-entrenar modelos con baseline actualizado
- [ ] Revisar y ajustar umbrales
- [ ] Analizar métricas de detección
- [ ] Actualizar sistema si hay nuevas versiones

### Trimestral
- [ ] Auditoría de seguridad del sistema
- [ ] Revisión de casos de uso y configuraciones
- [ ] Capacitación del equipo en nuevas funcionalidades
- [ ] Benchmark de rendimiento

---

## Métricas Clave a Monitorear

| Métrica | Objetivo | Alerta si |
|---------|----------|-----------|
| **Tasa de Falsos Positivos** | <5% | >10% |
| **Throughput** | >500 eventos/seg | <100 eventos/seg |
| **Latencia de detección** | <60s | >300s |
| **Uptime del sistema** | >99.5% | <99% |
| **Alertas críticas/día** | 2-10 | >50 o 0 |
| **Tiempo de investigación** | <30 min | >2 horas |

---

## Recursos Adicionales

- **Manual de Usuario**: Para operación día a día
- **Manual de Configuración**: Para tuning detallado
- **Troubleshooting**: Para resolver problemas
- **GitHub Issues**: Para reportar bugs o solicitar features

---

**Última actualización**: Diciembre 2025
**Versión del documento**: 1.0.0
