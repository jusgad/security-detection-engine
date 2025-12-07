# Guía de Troubleshooting - Motor de Detección de Seguridad

**Versión**: 1.0.0
**Fecha**: Diciembre 2025

---

## 📑 Índice de Problemas

- [Problemas de Instalación](#problemas-de-instalación)
- [Problemas de Entrenamiento](#problemas-de-entrenamiento)
- [Problemas de Detección](#problemas-de-detección)
- [Problemas con Alertas](#problemas-con-alertas)
- [Problemas de Rendimiento](#problemas-de-rendimiento)
- [Problemas de Integración](#problemas-de-integración)

---

## Problemas de Instalación

### ❌ Error: "ModuleNotFoundError: No module named 'X'"

**Síntomas**:
```
ModuleNotFoundError: No module named 'pandas'
```

**Causas Comunes**:
1. Entorno virtual no activado
2. Dependencias no instaladas
3. Python incorrecto

**Solución**:

```bash
# 1. Verificar que estás en el entorno virtual
which python
# Debe mostrar: /path/to/venv/bin/python

# Si NO estás en el venv:
source venv/bin/activate  # Linux/Mac
# O
venv\Scripts\activate     # Windows

# 2. Re-instalar dependencias
pip install -r requirements.txt

# 3. Verificar instalación
python -c "import pandas; print('OK')"
```

---

### ❌ Error: "Permission denied" al leer logs

**Síntomas**:
```
PermissionError: [Errno 13] Permission denied: '/var/log/auth.log'
```

**Solución**:

```bash
# Opción 1: Agregar usuario al grupo adm
sudo usermod -a -G adm $USER
# Logout y login para aplicar

# Opción 2: Usar ACL
sudo setfacl -m u:$USER:r /var/log/auth.log

# Opción 3: Ejecutar con sudo (NO recomendado)
sudo python script.py
```

---

### ❌ Error: "No such file or directory: config/detection_config.yaml"

**Síntomas**:
```
FileNotFoundError: config/detection_config.yaml
```

**Causa**: Ejecutando desde directorio incorrecto

**Solución**:

```bash
# Verificar directorio actual
pwd

# Debe estar en el directorio raíz del proyecto
cd /path/to/security-detection-engine

# Verificar que existe config
ls config/detection_config.yaml

# Si no existe, crear desde template
cp config/detection_config.yaml.example config/detection_config.yaml
```

---

## Problemas de Entrenamiento

### ❌ Error: "Insufficient training data"

**Síntomas**:
```
ValueError: Insufficient training data: 45 events (minimum: 100)
```

**Causa**: Pocos eventos para entrenar el modelo

**Soluciones**:

**Opción 1**: Recolectar más datos
```python
# Extender período de recolección
# En vez de 1 día, usar 7 días
eventos = obtener_eventos_ultimos_n_dias(7)
```

**Opción 2**: Reducir mínimo en configuración
```yaml
# config/detection_config.yaml
detection:
  min_training_samples: 50  # Era 100
```

**Opción 3**: Combinar múltiples fuentes
```python
# Combinar diferentes fuentes
eventos_auth = parser_syslog.parse_file('/var/log/auth.log')
eventos_nginx = parser_nginx.parse_file('/var/log/nginx/access.log')

todos_eventos = eventos_auth + eventos_nginx
```

---

### ❌ Error: "No clusters found! All points classified as noise"

**Síntomas**:
```
WARNING: No clusters found! All points classified as noise
```

**Causa**: Parámetros de DBSCAN demasiado restrictivos

**Solución**:

```yaml
# config/detection_config.yaml
detection:
  clustering:
    algorithm: 'dbscan'
    dbscan_eps: 1.0        # Aumentar (era 0.5)
    dbscan_min_samples: 3  # Reducir (era 5)
```

O cambiar a KMeans:

```yaml
detection:
  clustering:
    algorithm: 'kmeans'  # Más robusto
    kmeans_n_clusters: 5
```

---

### ❌ Warning: "Training data may contain attacks"

**Síntomas**:
```
WARNING: 45% of training data flagged as threat_intel_match
```

**Causa**: Datos de entrenamiento contaminados con ataques

**Solución**:

```python
# Filtrar solo eventos normales
eventos_todos = parser.parse_file('logs.csv')

# Remover eventos con threat intel match
eventos_normales = [
    e for e in eventos_todos
    if not e.threat_intel_match
]

# Entrenar solo con normales
engine.train(eventos_normales)
```

---

## Problemas de Detección

### ❌ Error: "Model must be trained before detection"

**Síntomas**:
```
ValueError: Model must be trained before detection
```

**Causa**: Intentando detectar sin entrenar

**Solución**:

```python
from src import DetectionEngine

engine = DetectionEngine()

# Opción 1: Entrenar nuevo modelo
engine.train(eventos_entrenamiento, save_models=True)

# Opción 2: Cargar modelo existente
engine.load_models()

# Ahora sí detectar
resultados = engine.detect(eventos_test)
```

---

### ❌ Problema: "Demasiados falsos positivos"

**Síntomas**:
- >20% de alertas son falsos positivos
- Alertas de actividades claramente normales

**Diagnóstico**:

```python
# Revisar muestra de alertas
for alerta in resultados['alerts'][:20]:
    print(f"{alerta.severity}: {alerta.title}")
    print(f"  Score: {alerta.risk_score}")
    print(f"  Usuario: {alerta.event.user}")
    print()
```

**Soluciones**:

**1. Aumentar umbrales**:
```yaml
scoring:
  thresholds:
    critical: 0.95  # Era 0.90
    high: 0.85      # Era 0.75
    medium: 0.70    # Era 0.50
```

**2. Reducir sensibilidad**:
```yaml
detection:
  isolation_forest:
    contamination: 0.05  # Era 0.10

  statistical:
    z_score_threshold: 3.5  # Era 3.0
```

**3. Re-entrenar con más datos**:
```python
# Usar período más largo para baseline
eventos_baseline = obtener_eventos_ultimos_30_dias()
engine.train(eventos_baseline, save_models=True)
```

**4. Excluir actividades conocidas**:
```python
# Whitelist de IPs conocidas
IPS_CONOCIDAS = ['10.0.1.100', '10.0.1.101']

eventos_filtrados = [
    e for e in eventos
    if e.source_ip not in IPS_CONOCIDAS
]
```

---

### ❌ Problema: "Pocas o ninguna detección"

**Síntomas**:
- 0 alertas generadas
- Ataques conocidos no detectados

**Diagnóstico**:

```python
# Verificar scores de eventos
for anomalia in resultados['anomalies'][:10]:
    print(f"Score: {anomalia['risk_score']:.2f}")
    print(f"Evento: {anomalia['event'].event_id}")
```

**Soluciones**:

**1. Reducir umbrales**:
```yaml
scoring:
  thresholds:
    low: 0.15   # Era 0.25
    medium: 0.40  # Era 0.50
```

**2. Aumentar sensibilidad**:
```yaml
detection:
  isolation_forest:
    contamination: 0.15  # Era 0.10

  statistical:
    z_score_threshold: 2.5  # Era 3.0
```

**3. Verificar baseline**:
```python
# ¿El baseline incluye comportamiento normal?
# Si entrenaste con datos anómalos, re-entrenar
engine.train(datos_verdaderamente_normales, save_models=True)
```

**4. Habilitar todos los detectores**:
```yaml
detection:
  isolation_forest:
    enabled: true
  statistical:
    enabled: true
  clustering:
    enabled: true
```

---

## Problemas con Alertas

### ❌ Problema: "Alertas no se exportan"

**Síntomas**:
```
FileNotFoundError: [Errno 2] No such file or directory: 'output/alerts.json'
```

**Causa**: Directorio output no existe

**Solución**:

```bash
# Crear directorio
mkdir -p output

# O en Python
import os
os.makedirs('output', exist_ok=True)
```

---

### ❌ Problema: "No puedo leer alertas JSON"

**Síntomas**:
```
JSONDecodeError: Expecting value: line 1 column 1
```

**Causa**: Archivo JSON corrupto o vacío

**Solución**:

```python
import json

try:
    with open('output/alerts.json') as f:
        alertas = json.load(f)
except json.JSONDecodeError:
    print("Archivo corrupto, regenerar alertas")
    # Re-ejecutar detección
```

---

## Problemas de Rendimiento

### ❌ Problema: "Detección muy lenta"

**Síntomas**:
- >5 minutos para procesar 1000 eventos
- CPU al 100% por largo tiempo

**Diagnóstico**:

```python
import time

start = time.time()
resultados = engine.detect(eventos)
elapsed = time.time() - start

print(f"Tiempo: {elapsed:.2f}s")
print(f"Throughput: {len(eventos)/elapsed:.0f} eventos/s")
```

**Soluciones**:

**1. Reducir n_estimators**:
```yaml
detection:
  isolation_forest:
    n_estimators: 50  # Era 100
```

**2. Limitar max_samples**:
```yaml
detection:
  isolation_forest:
    max_samples: 5000  # Para datasets grandes
```

**3. Usar solo métodos rápidos**:
```yaml
detection:
  isolation_forest:
    enabled: false  # Más lento
  statistical:
    enabled: true   # Más rápido
  clustering:
    enabled: false
```

**4. Procesar en batches**:
```python
# En vez de procesar todo de una vez
batch_size = 1000
for i in range(0, len(eventos), batch_size):
    batch = eventos[i:i+batch_size]
    resultados_batch = engine.detect(batch)
```

**5. Usar multiprocessing**:
```python
from multiprocessing import Pool

def procesar_batch(eventos):
    engine = DetectionEngine()
    engine.load_models()
    return engine.detect(eventos)

# Dividir en batches
batches = [eventos[i:i+1000] for i in range(0, len(eventos), 1000)]

# Procesar en paralelo
with Pool(4) as pool:
    resultados = pool.map(procesar_batch, batches)
```

---

### ❌ Problema: "Alto uso de memoria"

**Síntomas**:
- Proceso usa >4GB RAM
- OOMKiller mata el proceso

**Solución**:

**1. Procesar en batches más pequeños**:
```python
batch_size = 500  # Reducir de 1000
```

**2. Liberar memoria**:
```python
import gc

for batch in batches:
    resultados = engine.detect(batch)
    # Procesar resultados
    del resultados
    gc.collect()
```

**3. Usar menos features**:
```python
# En detector personalizado
def extract_features(self, events):
    # Solo features esenciales
    return df[['bytes_sent', 'failed_login_count']]
```

---

## Problemas de Integración

### ❌ Error: "CSV parsing error"

**Síntomas**:
```
ParserError: Error tokenizing data
```

**Solución**:

```python
import pandas as pd

# Usar parámetros robustos
df = pd.read_csv(
    'data.csv',
    encoding='utf-8',
    on_bad_lines='skip',  # Ignorar líneas malas
    low_memory=False
)
```

---

### ❌ Error: "Invalid timestamp format"

**Síntomas**:
```
ValueError: time data '2025-12-07' does not match format
```

**Solución**:

```python
from datetime import datetime

# Detectar formato automáticamente
timestamp = pd.to_datetime(timestamp_str, infer_datetime_format=True)

# O especificar formato
timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
```

---

## 🔍 Diagnóstico General

### Checklist de Diagnóstico

```python
# Script de diagnóstico
python << 'EOF'
import sys
from src import DetectionEngine

print("=== DIAGNÓSTICO SISTEMA ===\n")

# 1. Verificar imports
try:
    from src import DetectionEngine, SyntheticEventGenerator
    print("✓ Imports OK")
except Exception as e:
    print(f"✗ Error en imports: {e}")
    sys.exit(1)

# 2. Verificar configuración
try:
    engine = DetectionEngine()
    print(f"✓ Configuración cargada")
    print(f"  Detectores: {len(engine.detectors)}")
except Exception as e:
    print(f"✗ Error en configuración: {e}")

# 3. Verificar modelos
try:
    engine.load_models()
    print(f"✓ Modelos cargados")
except Exception as e:
    print(f"⚠ No hay modelos entrenados: {e}")

# 4. Verificar directorios
import os
dirs = ['logs', 'models_storage', 'output']
for d in dirs:
    if os.path.exists(d):
        print(f"✓ Directorio {d} existe")
    else:
        print(f"✗ Falta directorio {d}")

print("\n=== FIN DIAGNÓSTICO ===")
EOF
```

---

## 📞 ¿Necesitas Más Ayuda?

Si el problema persiste:

1. **Revisar logs**:
```bash
tail -100 logs/detection_engine.log
```

2. **Habilitar DEBUG**:
```yaml
logging:
  level: 'DEBUG'
```

3. **Crear issue** en GitHub con:
   - Descripción del problema
   - Mensaje de error completo
   - Pasos para reproducir
   - Versión del sistema

4. **Contactar soporte**: security-team@yourcompany.com

---

**Última actualización**: Diciembre 2025
