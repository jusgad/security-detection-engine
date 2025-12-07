# Manual de Configuración - Motor de Detección de Seguridad

**Versión**: 1.0.0
**Fecha**: Diciembre 2025
**Audiencia**: Administradores de Seguridad, Analistas SOC

---

## Tabla de Contenidos

1. [Introducción](#introducción)
2. [Archivo de Configuración Principal](#archivo-de-configuración-principal)
3. [Configuración de Detectores](#configuración-de-detectores)
4. [Configuración de Alertas](#configuración-de-alertas)
5. [Configuración de Modelos](#configuración-de-modelos)
6. [Configuración de Logging](#configuración-de-logging)
7. [Perfiles de Configuración](#perfiles-de-configuración)
8. [Ajuste Fino (Tuning)](#ajuste-fino-tuning)

---

## Introducción

El sistema utiliza un archivo de configuración centralizado en formato YAML:
```
config/detection_config.yaml
```

Este archivo controla todos los aspectos del motor de detección.

---

## Archivo de Configuración Principal

### Estructura Completa

```yaml
# config/detection_config.yaml

# ========================================
# CONFIGURACIÓN DE DETECCIÓN
# ========================================
detection:
  # Isolation Forest
  isolation_forest:
    enabled: true
    contamination: 0.1
    n_estimators: 100
    max_samples: 'auto'
    random_state: 42

  # Detector Estadístico
  statistical:
    enabled: true
    z_score_threshold: 3.0
    modified_z_score_threshold: 3.5
    ewma_alpha: 0.3
    percentile_threshold: 99

  # Clustering
  clustering:
    enabled: true
    algorithm: 'dbscan'
    dbscan_eps: 0.5
    dbscan_min_samples: 5
    kmeans_n_clusters: 5

  # Baseline window (segundos)
  baseline_window: 86400  # 24 horas

  # Mínimo de muestras para entrenar
  min_training_samples: 100

# ========================================
# CONFIGURACIÓN DE SCORING Y ALERTAS
# ========================================
scoring:
  # Pesos por método de detección
  weights:
    isolation_forest: 0.4
    statistical: 0.3
    clustering: 0.3

  # Umbrales de severidad
  thresholds:
    critical: 0.9
    high: 0.75
    medium: 0.5
    low: 0.25

  # Rate limiting de alertas
  rate_limiting:
    enabled: true
    max_alerts_per_minute: 100

# ========================================
# CONFIGURACIÓN DE MODELOS
# ========================================
models:
  storage_path: './models_storage'
  auto_save: true
  versioning: true
  retention_days: 30

# ========================================
# CONFIGURACIÓN DE LOGGING
# ========================================
logging:
  level: 'INFO'
  format: '<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - <level>{message}</level>'
  output:
    console: true
    file: true
    file_path: './logs/detection_engine.log'
    rotation: '500 MB'
    retention: '10 days'
```

---

## Configuración de Detectores

### Isolation Forest

**Parámetro**: `contamination`
- **Descripción**: Proporción esperada de anomalías en el dataset
- **Valores**: 0.01 - 0.3
- **Por defecto**: 0.1 (10%)
- **Cuándo ajustar**:
  - Si hay demasiados falsos positivos → **Disminuir** a 0.05
  - Si falta detectar anomalías → **Aumentar** a 0.15

```yaml
contamination: 0.05  # Más conservador (menos alertas)
contamination: 0.15  # Más agresivo (más alertas)
```

**Parámetro**: `n_estimators`
- **Descripción**: Número de árboles en el bosque
- **Valores**: 50 - 200
- **Por defecto**: 100
- **Cuándo ajustar**:
  - Para mejor precisión → **Aumentar** a 150-200
  - Para mejor rendimiento → **Disminuir** a 50

```yaml
n_estimators: 50   # Más rápido
n_estimators: 200  # Más preciso
```

**Parámetro**: `max_samples`
- **Descripción**: Número de muestras para entrenar cada árbol
- **Valores**: 'auto', o un número entero
- **Por defecto**: 'auto'
- **Cuándo ajustar**:
  - Con datasets grandes → Fijar a 5000-10000 para acelerar

```yaml
max_samples: 5000  # Para datasets >50k eventos
```

### Statistical Detector

**Parámetro**: `z_score_threshold`
- **Descripción**: Número de desviaciones estándar para considerar anomalía
- **Valores**: 2.0 - 4.0
- **Por defecto**: 3.0
- **Cuándo ajustar**:
  - Datos con mucha variabilidad → **Aumentar** a 3.5-4.0
  - Quieres ser más sensible → **Disminuir** a 2.5

```yaml
z_score_threshold: 2.5  # Más sensible
z_score_threshold: 4.0  # Más conservador
```

**Parámetro**: `ewma_alpha`
- **Descripción**: Factor de suavizado para EWMA
- **Valores**: 0.1 - 0.5
- **Por defecto**: 0.3
- **Cuándo ajustar**:
  - Para detectar cambios graduales → **Disminuir** a 0.1-0.2
  - Para responder rápido a cambios → **Aumentar** a 0.4-0.5

```yaml
ewma_alpha: 0.1  # Respuesta lenta, cambios graduales
ewma_alpha: 0.5  # Respuesta rápida
```

**Parámetro**: `percentile_threshold`
- **Descripción**: Percentil para umbrales
- **Valores**: 95 - 99.9
- **Por defecto**: 99
- **Cuándo ajustar**:
  - Para más sensibilidad → **Disminuir** a 95-97
  - Para menos falsos positivos → **Aumentar** a 99.5-99.9

```yaml
percentile_threshold: 95    # Más alertas
percentile_threshold: 99.9  # Menos alertas, más específicas
```

### Clustering Detector

**Parámetro**: `algorithm`
- **Descripción**: Algoritmo de clustering
- **Valores**: 'dbscan' o 'kmeans'
- **Por defecto**: 'dbscan'
- **Cuándo usar cada uno**:
  - **DBSCAN**: Para datos con clusters de forma irregular, cuando no sabes cuántos clusters hay
  - **KMeans**: Para datos bien separados, cuando sabes el número aproximado de clusters

```yaml
algorithm: 'dbscan'  # Más flexible
algorithm: 'kmeans'  # Más rápido, requiere saber k
```

**Parámetros DBSCAN**:

```yaml
dbscan_eps: 0.5           # Radio de vecindario
dbscan_min_samples: 5     # Mínimo de puntos por cluster
```

**Ajustes**:
- Si muchos puntos se marcan como ruido → **Aumentar** `eps` o **disminuir** `min_samples`
- Si muy pocos outliers → **Disminuir** `eps` o **aumentar** `min_samples`

**Parámetros KMeans**:

```yaml
kmeans_n_clusters: 5      # Número de clusters
```

**Ajustes**:
- Basado en tu conocimiento del ambiente (ej. 5 grupos de usuarios típicos)

---

## Configuración de Alertas

### Pesos de Métodos de Detección

```yaml
scoring:
  weights:
    isolation_forest: 0.4
    statistical: 0.3
    clustering: 0.3
```

**Significado**: El score final es un promedio ponderado.

**Ajustes según tu caso de uso**:

```yaml
# Para ambientes con patrones predecibles (empresas pequeñas)
weights:
  isolation_forest: 0.2
  statistical: 0.5
  clustering: 0.3

# Para ambientes complejos (empresas grandes)
weights:
  isolation_forest: 0.5
  statistical: 0.25
  clustering: 0.25

# Solo statistical (más rápido)
weights:
  isolation_forest: 0.0
  statistical: 1.0
  clustering: 0.0
```

### Umbrales de Severidad

```yaml
thresholds:
  critical: 0.9   # Score >= 0.9
  high: 0.75      # Score >= 0.75
  medium: 0.5     # Score >= 0.5
  low: 0.25       # Score >= 0.25
```

**Escenarios de ajuste**:

#### Escenario 1: Demasiadas Alertas
```yaml
thresholds:
  critical: 0.95  # ↑ Más restrictivo
  high: 0.85      # ↑
  medium: 0.70    # ↑
  low: 0.50       # ↑
```

#### Escenario 2: Pocas Alertas (Threat Hunting)
```yaml
thresholds:
  critical: 0.85  # ↓ Más sensible
  high: 0.65      # ↓
  medium: 0.40    # ↓
  low: 0.15       # ↓
```

#### Escenario 3: Solo Críticas y Altas
```yaml
thresholds:
  critical: 0.80
  high: 0.60
  medium: 0.95    # Prácticamente deshabilitado
  low: 0.95       # Prácticamente deshabilitado
```

### Rate Limiting

```yaml
rate_limiting:
  enabled: true
  max_alerts_per_minute: 100
```

**Cuándo ajustar**:
- Ataque en curso → Aumentar temporalmente a 500-1000
- Operación normal → 50-100 es suficiente

---

## Configuración de Modelos

### Storage Path

```yaml
models:
  storage_path: './models_storage'
```

**Para producción con NFS**:
```yaml
storage_path: '/mnt/nfs/detection-models'
```

### Auto-save

```yaml
auto_save: true  # Guardar modelos después de entrenar
```

**Cuándo deshabilitar**:
- Cuando estás experimentando y no quieres sobrescribir modelos productivos

### Versioning

```yaml
versioning: true  # Mantener múltiples versiones de modelos
```

**Con versioning habilitado**, los modelos se guardan como:
```
models_storage/
  isolation_forest_v1.joblib
  isolation_forest_v2.joblib
  isolation_forest_v3.joblib
```

### Retention

```yaml
retention_days: 30  # Eliminar modelos >30 días
```

---

## Configuración de Logging

### Nivel de Log

```yaml
logging:
  level: 'INFO'
```

**Niveles disponibles**:
- **DEBUG**: Información muy detallada (desarrollo)
- **INFO**: Información general (producción normal)
- **WARNING**: Solo advertencias y errores
- **ERROR**: Solo errores

**Por ambiente**:
```yaml
# Desarrollo
level: 'DEBUG'

# Producción
level: 'INFO'

# Producción optimizada
level: 'WARNING'
```

### Rotación de Logs

```yaml
output:
  file: true
  file_path: './logs/detection_engine.log'
  rotation: '500 MB'    # Rotar cuando alcance 500MB
  retention: '10 days'  # Mantener 10 días
```

**Ajustes por volumen**:

```yaml
# Alto volumen (>10k eventos/día)
rotation: '1 GB'
retention: '7 days'

# Bajo volumen (<1k eventos/día)
rotation: '100 MB'
retention: '30 days'
```

---

## Perfiles de Configuración

### Perfil: Ambiente Pequeño (< 1000 eventos/día)

```yaml
# config/small_environment.yaml
detection:
  isolation_forest:
    enabled: true
    contamination: 0.08
    n_estimators: 50

  statistical:
    enabled: true
    z_score_threshold: 2.5

  clustering:
    enabled: false  # No necesario para volumen bajo

  min_training_samples: 50

scoring:
  thresholds:
    critical: 0.85
    high: 0.70
    medium: 0.50
    low: 0.30

logging:
  level: 'INFO'
```

### Perfil: Ambiente Mediano (1k-10k eventos/día)

```yaml
# config/medium_environment.yaml
detection:
  isolation_forest:
    enabled: true
    contamination: 0.1
    n_estimators: 100

  statistical:
    enabled: true
    z_score_threshold: 3.0

  clustering:
    enabled: true
    algorithm: 'dbscan'

  min_training_samples: 100

scoring:
  thresholds:
    critical: 0.90
    high: 0.75
    medium: 0.50
    low: 0.25

logging:
  level: 'INFO'
```

### Perfil: Ambiente Grande (> 10k eventos/día)

```yaml
# config/large_environment.yaml
detection:
  isolation_forest:
    enabled: true
    contamination: 0.12
    n_estimators: 100
    max_samples: 10000  # Limitar para rendimiento

  statistical:
    enabled: true
    z_score_threshold: 3.5

  clustering:
    enabled: true
    algorithm: 'kmeans'  # Más rápido que DBSCAN
    kmeans_n_clusters: 8

  min_training_samples: 500

scoring:
  weights:
    isolation_forest: 0.5
    statistical: 0.3
    clustering: 0.2

  thresholds:
    critical: 0.95
    high: 0.80
    medium: 0.60
    low: 0.40

  rate_limiting:
    max_alerts_per_minute: 500

logging:
  level: 'WARNING'  # Solo warnings y errores
```

### Perfil: Threat Hunting

```yaml
# config/threat_hunting.yaml
detection:
  isolation_forest:
    enabled: true
    contamination: 0.20  # Muy agresivo

  statistical:
    enabled: true
    z_score_threshold: 2.0  # Muy sensible
    percentile_threshold: 95

  clustering:
    enabled: true

scoring:
  thresholds:
    critical: 0.70
    high: 0.50
    medium: 0.30
    low: 0.10  # Capturar todo

  rate_limiting:
    enabled: false  # Sin límites
```

---

## Ajuste Fino (Tuning)

### Proceso de Tuning

#### Paso 1: Baseline

```bash
# Ejecutar con configuración por defecto
python examples/basic_usage.py
```

**Métricas a medir**:
- Número de alertas generadas
- Distribución de severidades
- Tasa de falsos positivos (revisar manualmente 50 alertas)

#### Paso 2: Ajustar Umbrales

Si FP rate > 20%:

```yaml
scoring:
  thresholds:
    critical: 0.92  # +0.02
    high: 0.77      # +0.02
    medium: 0.52    # +0.02
    low: 0.27       # +0.02
```

#### Paso 3: Ajustar Detectores

Si un detector genera muchos FP:

```yaml
# Reducir peso del detector problemático
weights:
  isolation_forest: 0.3  # Era 0.4
  statistical: 0.4       # Era 0.3
  clustering: 0.3
```

O deshabilitar:

```yaml
detection:
  clustering:
    enabled: false  # Si genera muchos FP
```

#### Paso 4: Validar

```bash
# Re-ejecutar con nueva configuración
python examples/basic_usage.py

# Comparar métricas
```

### Matriz de Decisión

| Problema | Solución |
|----------|----------|
| Demasiadas alertas | ↑ Umbrales, ↓ contamination, ↑ z_score |
| Pocas alertas | ↓ Umbrales, ↑ contamination, ↓ z_score |
| Muchos FP del detector X | ↓ Peso del detector X o deshabilitar |
| Rendimiento lento | ↓ n_estimators, usar KMeans, ↑ max_samples |
| Falta detectar ataques sutiles | ↑ contamination, ↓ z_score, habilitar todos los detectores |

---

## Ejemplos de Configuración por Caso de Uso

### Caso 1: Detección de Brute Force

```yaml
detection:
  statistical:
    enabled: true
    z_score_threshold: 2.0  # Detectar rápido spikes

  isolation_forest:
    enabled: false  # No necesario para este caso

scoring:
  thresholds:
    critical: 0.80
```

### Caso 2: Detección de Data Exfiltration

```yaml
detection:
  statistical:
    enabled: true
    percentile_threshold: 95  # Detectar volumen alto

  isolation_forest:
    enabled: true  # Patrones inusuales de conexión
```

### Caso 3: Detección de Insider Threats

```yaml
detection:
  clustering:
    enabled: true  # Comparar con peer groups
    algorithm: 'dbscan'

  isolation_forest:
    enabled: true
    contamination: 0.05  # Insiders son raros

scoring:
  thresholds:
    low: 0.15  # Capturar anomalías sutiles
```

---

## Verificación de Configuración

### Script de Validación

```bash
python << 'EOF'
import yaml
from pathlib import Path

config_path = 'config/detection_config.yaml'

with open(config_path) as f:
    config = yaml.safe_load(f)

# Validaciones
assert 0 < config['detection']['isolation_forest']['contamination'] < 0.5
assert config['scoring']['thresholds']['critical'] > config['scoring']['thresholds']['high']
assert config['scoring']['thresholds']['high'] > config['scoring']['thresholds']['medium']

print("✓ Configuración válida")
EOF
```

---

## Backup y Versionado de Configuración

```bash
# Crear backup antes de cambios
cp config/detection_config.yaml config/detection_config.yaml.backup_$(date +%Y%m%d)

# Usar git para versionado
cd config
git init
git add detection_config.yaml
git commit -m "Configuración inicial"
```

---

**Última actualización**: Diciembre 2025
**Versión del documento**: 1.0.0
