# Manual de Usuario - Motor de Detección de Seguridad

**Versión**: 1.0.0
**Fecha**: Diciembre 2025
**Audiencia**: Analistas de Seguridad, Operadores SOC

---

## Tabla de Contenidos

1. [Introducción](#introducción)
2. [Conceptos Básicos](#conceptos-básicos)
3. [Inicio Rápido](#inicio-rápido)
4. [Operaciones Diarias](#operaciones-diarias)
5. [Interpretación de Alertas](#interpretación-de-alertas)
6. [Casos de Uso](#casos-de-uso)
7. [Preguntas Frecuentes](#preguntas-frecuentes)

---

## Introducción

### ¿Qué es el Motor de Detección de Seguridad?

El Motor de Detección de Seguridad es una herramienta de análisis que utiliza **Machine Learning** para identificar comportamientos anómalos en eventos de seguridad. Está diseñado para detectar:

- ✅ Ataques de baja y lenta propagación (low-and-slow)
- ✅ Movimiento lateral temprano
- ✅ Comportamientos anómalos de usuarios
- ✅ Patrones de ataque sutiles que pasan desapercibidos

### ¿Para quién es esta herramienta?

- **Analistas SOC**: Para investigación proactiva de amenazas
- **Threat Hunters**: Para búsqueda de amenazas avanzadas
- **Equipos de Respuesta a Incidentes**: Para análisis forense
- **Administradores de Seguridad**: Para monitoreo continuo

---

## Conceptos Básicos

### Componentes Principales

#### 1. **Eventos de Seguridad (SecurityEvent)**
Representación normalizada de logs del sistema:
- Autenticaciones (login exitoso/fallido)
- Tráfico de red
- Ejecución de procesos
- Acceso a archivos

#### 2. **Detectores**
Algoritmos que analizan eventos:
- **Isolation Forest**: Detecta anomalías complejas
- **Estadístico**: Detecta desviaciones de métricas
- **Clustering**: Detecta comportamientos fuera de grupo

#### 3. **Alertas (Alert)**
Notificaciones de comportamiento anómalo con:
- Nivel de severidad (Crítico/Alto/Medio/Bajo)
- Puntuación de riesgo (0-1)
- Descripción del comportamiento
- Mapeo a MITRE ATT&CK

### Flujo de Trabajo

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Eventos   │ ---> │  Detección   │ ---> │   Alertas   │
│ (Logs, Red) │      │  (ML Models) │      │ (Revisión)  │
└─────────────┘      └──────────────┘      └─────────────┘
```

---

## Inicio Rápido

### Paso 1: Verificar Instalación

```bash
# Activar entorno virtual
source venv/bin/activate

# Verificar instalación
python -c "from src import DetectionEngine; print('✓ Instalación correcta')"
```

### Paso 2: Primera Detección con Datos de Ejemplo

```bash
# Ejecutar ejemplo básico
python examples/basic_usage.py
```

**Resultado esperado**:
```
✓ Modelos entrenados
✓ Detección completada
✓ X alertas generadas
✓ Alertas exportadas a output/alerts.json
```

### Paso 3: Revisar Alertas Generadas

```bash
# Ver alertas en formato legible
cat output/alerts.json | python -m json.tool | less

# O abrir en editor
nano output/alerts.json
```

---

## Operaciones Diarias

### 1. Entrenar Modelos con Datos Normales

El sistema necesita aprender qué es "normal" en tu entorno.

#### ¿Cuándo entrenar?

- **Primera vez**: Al implementar el sistema
- **Semanalmente**: Para actualizar baseline
- **Después de cambios**: Nueva infraestructura, usuarios, etc.

#### Procedimiento

```python
from src import DetectionEngine
from parse_syslog import SyslogParser

# 1. Recolectar datos normales (última semana)
parser = SyslogParser()
eventos = parser.parse_file('/var/log/auth.log')

# Filtrar última semana
from datetime import datetime, timedelta
semana_pasada = datetime.now() - timedelta(days=7)
eventos_recientes = [e for e in eventos if e.timestamp > semana_pasada]

# 2. Entrenar
engine = DetectionEngine()
engine.train(eventos_recientes, save_models=True)

print(f"✓ Modelos entrenados con {len(eventos_recientes)} eventos")
```

**⚠️ IMPORTANTE**: Solo usar eventos **normales** para entrenamiento. Excluir:
- Períodos con incidentes conocidos
- Ataques de prueba
- Mantenimientos programados

### 2. Ejecutar Detección Diaria

```python
from src import DetectionEngine

# Cargar modelos entrenados
engine = DetectionEngine()
engine.load_models()

# Obtener eventos de hoy
from parse_syslog import SyslogParser
parser = SyslogParser()
eventos_hoy = parser.parse_file('/var/log/auth.log')

# Detectar anomalías
resultados = engine.detect(eventos_hoy, generate_alerts=True)

# Exportar alertas
engine.export_alerts(
    resultados['alerts'],
    f"output/alertas_{datetime.now():%Y%m%d}.json"
)

# Resumen
print(f"Eventos analizados: {resultados['total_events']}")
print(f"Anomalías detectadas: {resultados['anomalies_count']}")
print(f"Alertas generadas: {resultados['alerts_count']}")
```

### 3. Automatizar con Cron

Crear script `/usr/local/bin/detection_daily.sh`:

```bash
#!/bin/bash
cd /opt/security-detection-engine
source venv/bin/activate

python << 'EOF'
from src import DetectionEngine
from parse_syslog import SyslogParser
from datetime import datetime

engine = DetectionEngine()
engine.load_models()

parser = SyslogParser()
eventos = parser.parse_file('/var/log/auth.log')

# Filtrar últimas 24 horas
ayer = datetime.now() - timedelta(days=1)
eventos_recientes = [e for e in eventos if e.timestamp > ayer]

resultados = engine.detect(eventos_recientes, generate_alerts=True)

# Exportar
fecha = datetime.now().strftime('%Y%m%d')
engine.export_alerts(resultados['alerts'], f'output/alertas_{fecha}.json')

# Alertas críticas por email (opcional)
criticas = [a for a in resultados['alerts'] if a.severity.value == 'critical']
if criticas:
    # Enviar notificación
    print(f"ALERTA: {len(criticas)} alertas críticas detectadas")
EOF
```

Programar en crontab:

```bash
# Ejecutar diariamente a las 8 AM
0 8 * * * /usr/local/bin/detection_daily.sh
```

---

## Interpretación de Alertas

### Estructura de una Alerta

```json
{
  "alert_id": "uuid-1234",
  "severity": "high",
  "risk_score": 0.87,
  "title": "Actividad de autenticación sospechosa para usuario admin",
  "description": "Anomalía detectada con puntuación de riesgo 0.87...",
  "event": {
    "user": "admin",
    "source_ip": "185.220.101.1",
    "failed_login_count": 50
  },
  "mitre_tactics": ["Credential Access"],
  "mitre_techniques": ["T1110"]
}
```

### Niveles de Severidad

| Nivel | Risk Score | Significado | Acción Recomendada |
|-------|------------|-------------|-------------------|
| **CRITICAL** | 0.90 - 1.00 | Amenaza inmediata confirmada | Investigar INMEDIATAMENTE |
| **HIGH** | 0.75 - 0.89 | Comportamiento muy sospechoso | Investigar en <1 hora |
| **MEDIUM** | 0.50 - 0.74 | Anomalía significativa | Revisar en <4 horas |
| **LOW** | 0.25 - 0.49 | Desviación menor | Revisar cuando sea posible |
| **INFO** | 0.00 - 0.24 | Informativo | Opcional |

### Pasos para Investigar una Alerta

#### 1. **Revisión Inicial** (2-5 minutos)

```python
# Cargar alerta
import json
with open('output/alertas_20251207.json') as f:
    alertas = json.load(f)

# Ver alerta específica
alerta = alertas[0]
print(f"Título: {alerta['title']}")
print(f"Usuario: {alerta['event']['user']}")
print(f"IP Origen: {alerta['event']['source_ip']}")
print(f"Severidad: {alerta['severity']}")
```

**Preguntas clave**:
- ¿El usuario es conocido?
- ¿La IP es interna o externa?
- ¿El horario es normal para este usuario?
- ¿Hay contexto que explique la anomalía?

#### 2. **Contexto Adicional** (5-15 minutos)

Buscar eventos relacionados:

```bash
# Buscar otros eventos del mismo usuario
grep "usuario_sospechoso" /var/log/auth.log

# Buscar eventos de la misma IP
grep "185.220.101.1" /var/log/auth.log

# Ver actividad reciente
tail -100 /var/log/auth.log | grep "usuario_sospechoso"
```

#### 3. **Clasificación** (1-2 minutos)

Marcar la alerta como:

- ✅ **Verdadero Positivo (TP)**: Amenaza real → Escalar a respuesta a incidentes
- ❌ **Falso Positivo (FP)**: Comportamiento legítimo → Documentar y ajustar umbrales
- ❓ **Requiere más investigación**: Necesita análisis profundo

#### 4. **Documentación**

Actualizar el evento:

```python
# Agregar notas del analista
alerta['analyst_notes'] = "Usuario confirmó actividad legítima - Mantenimiento programado"
alerta['false_positive'] = True
alerta['status'] = 'resolved'

# Guardar
with open('output/alertas_revisadas.json', 'w') as f:
    json.dump(alertas, f, indent=2)
```

### Ejemplos de Alertas Comunes

#### **Ejemplo 1: Brute Force Attack**

```
Título: Actividad de autenticación sospechosa para usuario root
Severidad: CRITICAL
Risk Score: 0.95

Descripción:
  - 127 intentos de login fallidos desde 185.220.101.1
  - IP coincide con indicadores de amenaza
  - Fuera de horario habitual (03:45 AM)

MITRE ATT&CK:
  - Tactic: Credential Access
  - Technique: T1110 (Brute Force)

Acción Recomendada:
  1. Bloquear IP 185.220.101.1 en firewall
  2. Verificar si hubo login exitoso después
  3. Revisar logs de otros sistemas desde esta IP
  4. Considerar cambio de contraseña
```

#### **Ejemplo 2: Data Exfiltration**

```
Título: Transferencia de datos inusual desde host crítico
Severidad: HIGH
Risk Score: 0.82

Descripción:
  - 250 MB enviados a IP externa (45.142.212.61)
  - 3x mayor que promedio histórico
  - Destino desconocido (no en whitelist)

MITRE ATT&CK:
  - Tactic: Exfiltration
  - Technique: T1041 (Exfiltration Over C2 Channel)

Acción Recomendada:
  1. Identificar qué datos fueron transferidos
  2. Revisar proceso que generó el tráfico
  3. Verificar legitimidad de la IP destino
  4. Considerar aislar host si es comprometido
```

#### **Ejemplo 3: Lateral Movement**

```
Título: Patrón de movimiento lateral detectado
Severidad: HIGH
Risk Score: 0.78

Descripción:
  - Usuario admin conectó a 15 hosts en 5 minutos
  - Patrón inusual de conexiones internas
  - Uso de credenciales explícitas (runas/psexec)

MITRE ATT&CK:
  - Tactic: Lateral Movement
  - Technique: T1021 (Remote Services)

Acción Recomendada:
  1. Verificar si es actividad de administrador legítima
  2. Revisar qué comandos se ejecutaron en cada host
  3. Verificar integridad de credenciales admin
  4. Buscar indicadores de compromiso en hosts accedidos
```

---

## Casos de Uso

### Caso 1: Detección de Compromiso de Cuenta

**Escenario**: Detectar cuentas comprometidas por comportamiento anómalo.

**Procedimiento**:

```python
from src import DetectionEngine
from parse_syslog import SyslogParser

# 1. Entrenar con 30 días de actividad normal
parser = SyslogParser()
eventos_30dias = parser.parse_file('/var/log/auth.log')

# Filtrar solo eventos de autenticación
auth_events = [e for e in eventos_30dias if e.category.value == 'authentication']

# Entrenar
engine = DetectionEngine()
engine.train(auth_events, save_models=True)

# 2. Detectar en eventos recientes
eventos_hoy = parser.parse_file('/var/log/auth.log')
auth_hoy = [e for e in eventos_hoy if e.category.value == 'authentication']

resultados = engine.detect(auth_hoy, generate_alerts=True)

# 3. Revisar usuarios con alertas
usuarios_sospechosos = {}
for alerta in resultados['alerts']:
    user = alerta.event.user
    if user:
        if user not in usuarios_sospechosos:
            usuarios_sospechosos[user] = []
        usuarios_sospechosos[user].append(alerta)

# Mostrar usuarios con más alertas
for user, alertas in sorted(usuarios_sospechosos.items(),
                            key=lambda x: len(x[1]), reverse=True):
    print(f"Usuario: {user} - {len(alertas)} alertas")
```

### Caso 2: Monitoreo de Activos Críticos

**Escenario**: Monitorear servidores críticos con mayor sensibilidad.

```python
# Configurar criticidad de activos en eventos
for evento in eventos:
    if evento.hostname in ['db-prod', 'web-prod', 'dc01']:
        evento.asset_criticality = 'critical'
    elif evento.hostname.startswith('prod-'):
        evento.asset_criticality = 'high'

# El motor automáticamente aumentará el risk_score para activos críticos
resultados = engine.detect(eventos, generate_alerts=True)

# Filtrar solo alertas de activos críticos
alertas_criticas = [
    a for a in resultados['alerts']
    if a.event.asset_criticality in ['critical', 'high']
]

print(f"Alertas en activos críticos: {len(alertas_criticas)}")
```

### Caso 3: Threat Hunting Proactivo

**Escenario**: Búsqueda proactiva de indicadores sutiles de compromiso.

```python
# Configurar umbrales más bajos para threat hunting
import yaml

# Modificar config temporalmente
config = yaml.safe_load(open('config/detection_config.yaml'))
config['scoring']['thresholds']['low'] = 0.15  # Más sensible
config['detection']['isolation_forest']['contamination'] = 0.15

# Guardar config temporal
with open('/tmp/hunting_config.yaml', 'w') as f:
    yaml.dump(config, f)

# Usar config de hunting
engine = DetectionEngine(config_path='/tmp/hunting_config.yaml')
engine.load_models()

# Analizar 7 días de datos
eventos_7dias = obtener_eventos_ultimos_7_dias()
resultados = engine.detect(eventos_7dias, generate_alerts=True)

print(f"Alertas en modo hunting: {resultados['alerts_count']}")

# Revisar manualmente alertas de bajo score para patrones
alertas_bajo_score = [
    a for a in resultados['alerts']
    if 0.15 <= a.risk_score < 0.40
]
```

---

## Preguntas Frecuentes

### ¿Con qué frecuencia debo entrenar los modelos?

**Recomendación**:
- **Inicial**: Con 1-2 semanas de datos normales
- **Actualización**: Semanal o mensual
- **Re-entrenamiento completo**: Después de cambios mayores

### ¿Cuántos falsos positivos son normales?

**Esperado**:
- **Configuración por defecto**: 5-15% de falsos positivos
- **Después de ajustes**: 2-5%
- **Sistema maduro**: <2%

**Si tienes >20% FP**: Ajustar umbrales o re-entrenar con más datos.

### ¿Qué hago si detecto demasiados/pocos eventos?

**Demasiados (>100 alertas/día)**:
```yaml
# En config/detection_config.yaml
scoring:
  thresholds:
    critical: 0.95  # Aumentar (era 0.90)
    high: 0.80      # Aumentar (era 0.75)
    medium: 0.60    # Aumentar (era 0.50)
```

**Muy pocos (<5 alertas/semana)**:
```yaml
# En config/detection_config.yaml
scoring:
  thresholds:
    low: 0.20       # Disminuir (era 0.25)

detection:
  isolation_forest:
    contamination: 0.15  # Aumentar (era 0.10)
```

### ¿Cómo integro con mi SIEM existente?

Ver **Manual de Integración** (`docs/integracion/MANUAL_INTEGRACION.md`).

Resumen rápido:
1. Exportar datos del SIEM (JSON/CSV)
2. Parsear con los scripts incluidos
3. Ejecutar detección
4. Re-ingerir alertas al SIEM

### ¿Los modelos funcionan en tiempo real?

**Respuesta**: Casi en tiempo real (near real-time).

- **Latencia típica**: <30 segundos para lotes de 100 eventos
- **Throughput**: 1000-2000 eventos/segundo en modo batch
- **Para verdadero tiempo real**: Ver **Manual de Administración** (sección Kafka)

### ¿Qué pasa si cambio mi infraestructura?

**Ejemplos**:
- Nuevos usuarios → Re-entrenar modelos
- Nuevos servidores → Actualizar baseline
- Cambio de horarios → Re-entrenar con nuevo patrón

**Proceso**:
1. Recolectar 1-2 semanas de datos con nueva configuración
2. Re-entrenar modelos
3. Comparar alertas antes/después
4. Ajustar umbrales si es necesario

---

## Soporte y Recursos Adicionales

### Documentación Complementaria

- **Manual de Instalación**: `docs/instalacion/MANUAL_INSTALACION.md`
- **Manual de Configuración**: `docs/configuracion/MANUAL_CONFIGURACION.md`
- **Manual de Integración**: `docs/integracion/MANUAL_INTEGRACION.md`
- **Guía de Troubleshooting**: `docs/TROUBLESHOOTING.md`

### Contacto

- **Issues**: GitHub Issues del proyecto
- **Email**: security-team@yourcompany.com

---

**Última actualización**: Diciembre 2025
**Versión del documento**: 1.0.0
