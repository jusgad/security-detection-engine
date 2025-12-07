# Motor de Detección de Seguridad

Un sistema modular de detección de anomalías basado en ML para eventos de seguridad. Diseñado para detectar patrones sutiles y ataques de baja y lenta propagación (low-and-slow) que las herramientas de seguridad tradicionales suelen pasar por alto.

## Características

- **Múltiples Algoritmos de Detección**:
  - **Isolation Forest**: Detección de anomalías no supervisada para datos de alta dimensionalidad
  - **Métodos Estadísticos**: Z-Score, Z-Score Modificado, EWMA, detección basada en percentiles
  - **Clustering**: DBSCAN y K-Means para análisis de comportamiento baseline

- **Generación Inteligente de Alertas**:
  - Puntuación de riesgo compuesta de múltiples métodos de detección
  - Clasificación de severidad consciente del contexto (Crítico, Alto, Medio, Bajo)
  - Mapeo al framework MITRE ATT&CK
  - Rate limiting para prevenir fatiga de alertas

- **Arquitectura Modular**:
  - Fácil de extender con nuevos detectores
  - Parámetros de detección configurables
  - Persistencia y versionado de modelos
  - Soporte para Docker

- **Características Listas para Producción**:
  - Procesamiento eficiente en batch y tiempo real
  - Entrenamiento y persistencia de modelos
  - Exportación de alertas (JSON, CSV)
  - Logging completo

## Vista General de la Arquitectura

```
┌─────────────────────────────────────────────────────┐
│                Eventos de Seguridad                  │
│         (Logs, Tráfico de Red, Datos EDR)           │
└───────────────────┬─────────────────────────────────┘
                    │
    ┌───────────────▼────────────────┐
    │      Motor de Detección        │
    │  ┌──────────────────────────┐  │
    │  │  Extracción Features     │  │
    │  └────────────┬─────────────┘  │
    │               │                 │
    │  ┌────────────▼─────────────┐  │
    │  │   Detectores ML          │  │
    │  │  • Isolation Forest      │  │
    │  │  • Análisis Estadístico  │  │
    │  │  • Clustering            │  │
    │  └────────────┬─────────────┘  │
    │               │                 │
    │  ┌────────────▼─────────────┐  │
    │  │   Motor de Alertas       │  │
    │  │  • Risk Scoring          │  │
    │  │  • Clasificación Severidad│ │
    │  │  • Mapeo MITRE           │  │
    │  └──────────────────────────┘  │
    └───────────────┬─────────────────┘
                    │
    ┌───────────────▼─────────────────┐
    │       Alertas e Informes        │
    └─────────────────────────────────┘
```

## Instalación

### Requisitos Previos

- Python 3.11+
- pip

### Instalación Local

```bash
# Clonar el repositorio
cd security-detection-engine

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### Instalación con Docker

```bash
# Construir la imagen Docker
docker-compose build

# Ejecutar el ejemplo
docker-compose up
```

## Inicio Rápido

### Uso Básico

```python
from src import DetectionEngine, SyntheticEventGenerator

# 1. Inicializar el motor de detección
engine = DetectionEngine(config_path="config/detection_config.yaml")

# 2. Generar o cargar datos de entrenamiento
generator = SyntheticEventGenerator(seed=42)
training_events = generator.generate_normal_events(count=500)

# 3. Entrenar los modelos
engine.train(training_events, save_models=True)

# 4. Detectar anomalías en nuevos eventos
test_events = generator.generate_normal_events(count=100)
results = engine.detect(test_events, generate_alerts=True)

# 5. Revisar resultados
print(f"Anomalías detectadas: {results['anomalies_count']}")
print(f"Alertas generadas: {results['alerts_count']}")

# 6. Exportar alertas
engine.export_alerts(results['alerts'], 'output/alerts.json')
```

### Ejecutando Ejemplos

```bash
# Ejemplo básico
python examples/basic_usage.py

# Uso avanzado con simulación en tiempo real
python examples/advanced_usage.py
```

## Configuración

Edita `config/detection_config.yaml` para personalizar los parámetros de detección:

```yaml
detection:
  isolation_forest:
    enabled: true
    contamination: 0.1  # Tasa de anomalías esperada
    n_estimators: 100

  statistical:
    enabled: true
    z_score_threshold: 3.0
    ewma_alpha: 0.3

  clustering:
    enabled: true
    algorithm: 'dbscan'  # o 'kmeans'

scoring:
  weights:
    isolation_forest: 0.4
    statistical: 0.3
    clustering: 0.3

  thresholds:
    critical: 0.9
    high: 0.75
    medium: 0.5
    low: 0.25
```

## Métodos de Detección

### 1. Isolation Forest

**Mejor para**: Anomalías de alta dimensionalidad, patrones de ataque desconocidos

Isolation Forest aísla anomalías seleccionando aleatoriamente features y valores de división. Las anomalías son más fáciles de aislar (requieren menos divisiones) que los puntos normales.

**Casos de uso**:
- Detectar patrones de ataque novedosos
- Combinaciones inusuales de features
- Outliers en datos de comportamiento complejos

### 2. Detección Estadística

**Mejor para**: Anomalías basadas en métricas, violaciones de umbrales

Implementa múltiples métodos estadísticos:
- **Z-Score**: Detecta desviaciones de la media (asume distribución normal)
- **Z-Score Modificado**: Más robusto ante outliers, usa desviación absoluta de la mediana
- **EWMA**: Detecta cambios graduales a lo largo del tiempo
- **Percentil**: Detección basada en umbrales

**Casos de uso**:
- Volumen de tráfico inusual
- Conteos de login anormales
- Picos/caídas de métricas

### 3. Clustering

**Mejor para**: Análisis de comportamiento de grupos, comparación con pares

Usa DBSCAN o K-Means para agrupar eventos similares. Los puntos que no encajan en ningún cluster se marcan como anomalías.

**Casos de uso**:
- Perfilado de comportamiento de usuarios
- Agrupación y comparación de endpoints
- Detectar comportamiento atípico dentro de grupos de pares

## Trabajando con Datos Reales

Para usar el motor de detección con tus propios datos de seguridad:

### 1. Crear Objetos SecurityEvent

```python
from datetime import datetime
from src.models import SecurityEvent, EventCategory

event = SecurityEvent(
    timestamp=datetime.utcnow(),
    event_id="unique_id_123",
    source="TuSIEM",
    category=EventCategory.AUTHENTICATION,
    user="juan.perez",
    source_ip="10.0.1.100",
    hostname="workstation01",
    failed_login_count=0,
    success_login_count=1,
    asset_criticality="medium"
)
```

### 2. Parsear desde Logs

```python
import json
from src.models import SecurityEvent, EventCategory

def parse_log_to_event(log_line):
    """Parsear tu formato de log a SecurityEvent."""
    log_data = json.loads(log_line)

    return SecurityEvent(
        timestamp=datetime.fromisoformat(log_data['timestamp']),
        event_id=log_data['id'],
        source=log_data['source'],
        category=EventCategory(log_data['category']),
        user=log_data.get('user'),
        source_ip=log_data.get('src_ip'),
        # ... mapear otros campos
    )

# Cargar tus logs
events = []
with open('tus_logs.jsonl', 'r') as f:
    for line in f:
        events.append(parse_log_to_event(line))

# Ejecutar detección
results = engine.detect(events)
```

### 3. Integración con Fuentes de Datos

El motor está diseñado para integrarse con:
- **Plataformas SIEM** (Splunk, Elastic, etc.)
- **Agregadores de logs** (Logstash, Fluentd)
- **Soluciones EDR/XDR** (CrowdStrike, SentinelOne, etc.)
- **Seguridad Cloud** (AWS CloudTrail, Azure Sentinel)

## Parsers de Datos Incluidos

El proyecto incluye parsers para múltiples formatos:

### Logs de Sistema (Linux/Unix)
```python
from examples.data_integration.parse_syslog import SyslogParser

parser = SyslogParser()
events = parser.parse_file('/var/log/auth.log')
```

### Datasets CSV (CICIDS, NSL-KDD)
```python
from examples.data_integration.parse_csv_dataset import CSVDatasetParser

parser = CSVDatasetParser()
events = parser.parse_cicids2017('cicids.csv')
# o
events = parser.parse_nsl_kdd('KDDTrain+.txt')
```

### Logs JSON (Elasticsearch, AWS CloudTrail)
```python
from examples.data_integration.parse_json_logs import JSONLogParser

parser = JSONLogParser()
events = parser.parse_elasticsearch_export('elastic_export.jsonl')
# o
events = parser.parse_aws_cloudtrail('cloudtrail.json')
```

## Fuentes de Datos Públicas

Ver [`DATA_SOURCES_ES.md`](DATA_SOURCES_ES.md) para una lista completa de datasets públicos gratuitos, incluyendo:

- **CICIDS2017**: Tráfico de red con ataques etiquetados (~2GB)
- **NSL-KDD**: Dataset clásico de IDS (~50MB)
- **LANL**: 90 días de logs empresariales reales (~50GB)
- **Logs de Windows**: Muestras de eventos de ataques
- Y 20+ fuentes más...

## Rendimiento

Benchmarks en datos sintéticos (Python 3.11, CPU de 8 núcleos):

- **Entrenamiento**: ~500 eventos/segundo
- **Detección**: ~1000-2000 eventos/segundo (modo batch)
- **Memoria**: ~200-500 MB (dependiendo del tamaño del modelo)

Consejos de optimización:
- Procesar eventos en batches para mejor throughput
- Usar tasa de contaminación apropiada (menor = más rápido)
- Pre-filtrar eventos para reducir volumen
- Escalar horizontalmente con múltiples instancias del motor

## Estructura del Proyecto

```
security-detection-engine/
├── config/
│   └── detection_config.yaml       # Configuración
├── src/
│   ├── detectors/                  # Algoritmos de detección
│   │   ├── base_detector.py
│   │   ├── isolation_forest_detector.py
│   │   ├── statistical_detector.py
│   │   └── clustering_detector.py
│   ├── models/                     # Modelos de datos
│   │   ├── event.py
│   │   └── detection_result.py
│   ├── data_generators/            # Datos sintéticos
│   │   └── synthetic_events.py
│   ├── utils/                      # Utilidades
│   │   ├── config_loader.py
│   │   └── logger.py
│   ├── detection_engine.py         # Motor principal
│   └── alert_engine.py             # Generación de alertas
├── examples/
│   ├── basic_usage.py
│   ├── advanced_usage.py
│   └── data_integration/           # Parsers de datos
├── docs/                           # Documentación en español
│   ├── usuario/
│   ├── instalacion/
│   ├── configuracion/
│   └── ...
├── tests/                          # Tests unitarios
├── docker/
├── models_storage/                 # Modelos entrenados
├── logs/                          # Logs de aplicación
├── output/                        # Alertas exportadas
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README_ES.md                   # Este archivo
```

## Documentación Completa

Toda la documentación está disponible en español en la carpeta `docs/`:

- **[Inicio](docs/README_ES.md)** - Índice de documentación
- **[Manual de Usuario](docs/usuario/MANUAL_USUARIO.md)** - Guía para analistas
- **[Manual de Instalación](docs/instalacion/MANUAL_INSTALACION.md)** - Instalación paso a paso
- **[Manual de Configuración](docs/configuracion/MANUAL_CONFIGURACION.md)** - Ajuste del sistema
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Solución de problemas
- **[Mejores Prácticas](docs/MEJORES_PRACTICAS.md)** - Guía operativa
- **[Fuentes de Datos](DATA_SOURCES_ES.md)** - Datasets disponibles

## Extendiendo el Motor

### Agregar un Nuevo Detector

```python
from src.detectors import BaseDetector
from src.models import AnomalyScore

class MiDetectorPersonalizado(BaseDetector):
    """Tu algoritmo de detección personalizado."""

    def __init__(self, config):
        super().__init__("MiDetector", config)
        # Inicializar tu detector

    def train(self, events):
        """Entrenar con datos baseline."""
        X = self.extract_features(events)
        # Entrenar tu modelo
        self.is_trained = True

    def detect(self, events):
        """Detectar anomalías."""
        X = self.extract_features(events)
        scores = []

        for i, event in enumerate(events):
            # Tu lógica de detección
            score = AnomalyScore(
                method=self.name,
                score=0.5,  # 0-1
                confidence=0.8,
                details={}
            )
            scores.append(score)

        return scores
```

### Extracción de Features Personalizada

Sobrescribe `extract_features()` en tu detector para usar features personalizadas:

```python
def extract_features(self, events):
    """Extraer features personalizadas."""
    features = []

    for event in events:
        feature_dict = {
            'mi_metrica_personalizada': self.calcular_metrica(event),
            # ... otras features
        }
        features.append(feature_dict)

    return pd.DataFrame(features)
```

## Solución de Problemas

### Problemas Comunes

**1. Error "Insufficient training data"**

Incrementa datos de entrenamiento o reduce `min_training_samples` en config.

**2. Demasiados falsos positivos**

- Incrementa umbrales de detección en config
- Ajusta parámetro `contamination`
- Asegúrate que datos de entrenamiento representen comportamiento normal

**3. Faltan anomalías**

- Disminuye umbrales
- Incrementa tasa de `contamination`
- Agrega más métodos de detección
- Verifica que extracción de features capture señales relevantes

**4. Rendimiento lento**

- Procesa eventos en batches en vez de uno por uno
- Reduce `n_estimators` para Isolation Forest
- Pre-filtra eventos de bajo valor
- Usa métodos estadísticos simples para streams de alto volumen

Ver [Guía de Troubleshooting](docs/TROUBLESHOOTING.md) para más detalles.

## Roadmap

- [ ] Interfaz API REST para detección remota
- [ ] Procesamiento de stream en tiempo real con integración Kafka
- [ ] Detección de anomalías en secuencias basada en LSTM
- [ ] Correlación de entidades basada en grafos (Neo4j)
- [ ] Pipeline de re-entrenamiento automático de modelos
- [ ] Exportación de métricas Prometheus
- [ ] Dashboard web para visualización de alertas
- [ ] Soporte multi-tenant

## Contribuir

¡Las contribuciones son bienvenidas! Áreas de mejora:

- Algoritmos de detección adicionales
- Integración con plataformas SIEM específicas
- Optimizaciones de rendimiento
- Tests unitarios y benchmarks
- Mejoras en documentación

## Licencia

Licencia MIT - Ver archivo LICENSE para detalles

## Consideraciones de Seguridad

Esta herramienta está diseñada para propósitos de **seguridad defensiva**:

- Testing de penetración autorizado
- Investigación y educación en seguridad
- Threat hunting en ambientes autorizados
- Operaciones de seguridad y respuesta a incidentes

**No usar** para acceso no autorizado, actividades de ataque, o propósitos maliciosos.

## Referencias

- MITRE ATT&CK Framework: https://attack.mitre.org/
- Paper de Isolation Forest: Liu et al., 2008
- Elastic Common Schema: https://www.elastic.co/guide/en/ecs/current/index.html

## Soporte

Para preguntas o problemas:
- Abre un issue en el repositorio
- Revisa los ejemplos en `examples/`
- Consulta la configuración en `config/detection_config.yaml`
- Lee la documentación completa en `docs/`

---

Construido con Python, scikit-learn, y un enfoque en detección de seguridad práctica.

**Para comenzar**: Lee el [Manual de Usuario](docs/usuario/MANUAL_USUARIO.md) o ejecuta `./quickstart.sh`
