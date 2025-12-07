# Manual de Instalación - Motor de Detección de Seguridad

**Versión**: 1.0.0
**Fecha**: Diciembre 2025
**Audiencia**: Administradores de Sistemas, DevOps

---

## Tabla de Contenidos

1. [Requisitos del Sistema](#requisitos-del-sistema)
2. [Instalación Local](#instalación-local)
3. [Instalación con Docker](#instalación-con-docker)
4. [Instalación en Producción](#instalación-en-producción)
5. [Verificación de Instalación](#verificación-de-instalación)
6. [Configuración Post-Instalación](#configuración-post-instalación)
7. [Troubleshooting](#troubleshooting)

---

## Requisitos del Sistema

### Requisitos Mínimos

| Componente | Especificación |
|------------|----------------|
| **Sistema Operativo** | Linux (Ubuntu 20.04+, CentOS 8+, Debian 11+)<br>macOS 11+<br>Windows 10/11 (con WSL2) |
| **Python** | 3.11 o superior |
| **CPU** | 2 cores |
| **RAM** | 4 GB |
| **Disco** | 10 GB disponibles |
| **Red** | Acceso a internet (solo para instalación) |

### Requisitos Recomendados (Producción)

| Componente | Especificación |
|------------|----------------|
| **CPU** | 4+ cores |
| **RAM** | 8-16 GB |
| **Disco** | 50-100 GB SSD |
| **Red** | 1 Gbps |

### Dependencias del Sistema

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    gcc \
    g++ \
    git
```

#### CentOS/RHEL
```bash
sudo dnf install -y \
    python311 \
    python3-pip \
    gcc \
    gcc-c++ \
    git
```

#### macOS
```bash
# Instalar Homebrew si no está instalado
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Instalar Python 3.11
brew install python@3.11 git
```

---

## Instalación Local

### Método 1: Instalación Rápida (Recomendada)

```bash
# 1. Descargar el proyecto
git clone https://github.com/yourcompany/security-detection-engine.git
cd security-detection-engine

# 2. Ejecutar script de instalación rápida
chmod +x quickstart.sh
./quickstart.sh
```

El script automáticamente:
- ✅ Crea entorno virtual
- ✅ Instala dependencias
- ✅ Crea directorios necesarios
- ✅ Ejecuta ejemplo de prueba

**Tiempo estimado**: 5-10 minutos

### Método 2: Instalación Manual

#### Paso 1: Clonar Repositorio

```bash
git clone https://github.com/yourcompany/security-detection-engine.git
cd security-detection-engine
```

#### Paso 2: Crear Entorno Virtual

```bash
# Crear entorno virtual
python3.11 -m venv venv

# Activar entorno virtual
# En Linux/macOS:
source venv/bin/activate

# En Windows:
venv\Scripts\activate
```

#### Paso 3: Instalar Dependencias

```bash
# Actualizar pip
pip install --upgrade pip

# Instalar dependencias del proyecto
pip install -r requirements.txt
```

**Dependencias principales instaladas**:
- numpy (procesamiento numérico)
- pandas (manipulación de datos)
- scikit-learn (machine learning)
- pydantic (validación de datos)
- loguru (logging)
- pyyaml (configuración)

#### Paso 4: Crear Directorios

```bash
mkdir -p logs models_storage output data/datasets
```

#### Paso 5: Verificar Instalación

```bash
python -c "from src import DetectionEngine; print('✓ Instalación exitosa')"
```

Si no hay errores, la instalación fue exitosa.

---

## Instalación con Docker

### Opción 1: Docker Compose (Recomendada)

```bash
# 1. Clonar repositorio
git clone https://github.com/yourcompany/security-detection-engine.git
cd security-detection-engine

# 2. Construir imagen
docker-compose build

# 3. Ejecutar ejemplo
docker-compose up
```

### Opción 2: Docker Manual

```bash
# Construir imagen
docker build -t security-detection-engine:latest .

# Ejecutar contenedor
docker run -it \
    -v $(pwd)/config:/app/config \
    -v $(pwd)/models_storage:/app/models_storage \
    -v $(pwd)/output:/app/output \
    security-detection-engine:latest \
    python examples/basic_usage.py
```

### Persistencia de Datos con Docker

Crear volúmenes para persistencia:

```bash
# Crear volúmenes
docker volume create detection-engine-models
docker volume create detection-engine-logs
docker volume create detection-engine-output

# Usar en docker run
docker run -it \
    -v detection-engine-models:/app/models_storage \
    -v detection-engine-logs:/app/logs \
    -v detection-engine-output:/app/output \
    security-detection-engine:latest
```

---

## Instalación en Producción

### Arquitectura Recomendada

```
┌─────────────────────────────────────────────┐
│           Load Balancer (opcional)          │
└────────────────┬────────────────────────────┘
                 │
    ┌────────────┴────────────┐
    │                         │
┌───▼────┐              ┌────▼────┐
│ Engine │              │ Engine  │
│ Node 1 │              │ Node 2  │
└───┬────┘              └────┬────┘
    │                         │
    └────────┬────────┬───────┘
             │        │
      ┌──────▼──┐  ┌──▼────────┐
      │ Storage │  │ Kafka     │
      │ (NFS)   │  │ (opcional)│
      └─────────┘  └───────────┘
```

### Paso 1: Preparar Servidor

```bash
# Actualizar sistema
sudo apt-get update && sudo apt-get upgrade -y

# Instalar dependencias
sudo apt-get install -y \
    python3.11 \
    python3.11-venv \
    nginx \
    supervisor \
    nfs-common

# Crear usuario de servicio
sudo useradd -r -s /bin/false detection-engine
```

### Paso 2: Instalar Aplicación

```bash
# Crear directorio de aplicación
sudo mkdir -p /opt/security-detection-engine
cd /opt/security-detection-engine

# Clonar código
sudo git clone https://github.com/yourcompany/security-detection-engine.git .

# Crear entorno virtual
sudo python3.11 -m venv venv
sudo venv/bin/pip install -r requirements.txt

# Ajustar permisos
sudo chown -R detection-engine:detection-engine /opt/security-detection-engine
```

### Paso 3: Configurar Almacenamiento Compartido (opcional)

Si usas múltiples nodos, configurar NFS:

```bash
# Montar volumen NFS para modelos
sudo mkdir -p /opt/security-detection-engine/models_storage
sudo mount -t nfs nfs-server:/exports/models /opt/security-detection-engine/models_storage

# Agregar a /etc/fstab para montaje automático
echo "nfs-server:/exports/models /opt/security-detection-engine/models_storage nfs defaults 0 0" | sudo tee -a /etc/fstab
```

### Paso 4: Configurar Supervisor

Crear `/etc/supervisor/conf.d/detection-engine.conf`:

```ini
[program:detection-engine-worker]
command=/opt/security-detection-engine/venv/bin/python -m src.workers.detection_worker
directory=/opt/security-detection-engine
user=detection-engine
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/detection-engine/worker.log
environment=PYTHONPATH="/opt/security-detection-engine"
```

Aplicar configuración:

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start detection-engine-worker
```

### Paso 5: Configurar Nginx (API opcional)

Si planeas exponer API REST, configurar Nginx:

```nginx
# /etc/nginx/sites-available/detection-engine
server {
    listen 80;
    server_name detection-api.yourcompany.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Habilitar sitio:

```bash
sudo ln -s /etc/nginx/sites-available/detection-engine /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Paso 6: Configurar Systemd (Alternativa a Supervisor)

Crear `/etc/systemd/system/detection-engine.service`:

```ini
[Unit]
Description=Security Detection Engine
After=network.target

[Service]
Type=simple
User=detection-engine
Group=detection-engine
WorkingDirectory=/opt/security-detection-engine
Environment="PYTHONPATH=/opt/security-detection-engine"
ExecStart=/opt/security-detection-engine/venv/bin/python -m src.workers.detection_worker
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Habilitar servicio:

```bash
sudo systemctl daemon-reload
sudo systemctl enable detection-engine
sudo systemctl start detection-engine
sudo systemctl status detection-engine
```

---

## Verificación de Instalación

### Test 1: Verificar Dependencias

```bash
python << 'EOF'
import sys

modules = [
    'numpy', 'pandas', 'sklearn', 'scipy',
    'pydantic', 'loguru', 'yaml'
]

print("Verificando módulos...")
for module in modules:
    try:
        __import__(module)
        print(f"  ✓ {module}")
    except ImportError:
        print(f"  ✗ {module} - ERROR")
        sys.exit(1)

print("\n✓ Todas las dependencias están instaladas")
EOF
```

### Test 2: Verificar Imports del Proyecto

```bash
python << 'EOF'
try:
    from src import DetectionEngine, SyntheticEventGenerator
    from src.models import SecurityEvent, Alert
    from src.detectors import IsolationForestDetector

    print("✓ Imports del proyecto exitosos")
except Exception as e:
    print(f"✗ Error al importar: {e}")
    exit(1)
EOF
```

### Test 3: Ejecutar Suite de Tests

```bash
# Instalar pytest si no está incluido
pip install pytest

# Ejecutar tests
pytest tests/ -v
```

**Resultado esperado**:
```
tests/test_basic.py::TestSyntheticEventGenerator::test_generate_normal_events PASSED
tests/test_basic.py::TestDetectionEngine::test_engine_initialization PASSED
tests/test_basic.py::TestDetectionEngine::test_training PASSED
...
============= X passed in Y.YY seconds =============
```

### Test 4: Ejecutar Ejemplo Completo

```bash
python examples/basic_usage.py
```

**Debe mostrar**:
- Entrenamiento completado
- Detección ejecutada
- Alertas generadas
- Archivos exportados

---

## Configuración Post-Instalación

### 1. Ajustar Configuración

Editar `config/detection_config.yaml`:

```yaml
# Ajustar según tu ambiente
detection:
  isolation_forest:
    contamination: 0.1  # % esperado de anomalías
    n_estimators: 100

  statistical:
    z_score_threshold: 3.0

logging:
  level: 'INFO'  # DEBUG, INFO, WARNING, ERROR
  output:
    file_path: './logs/detection_engine.log'
```

### 2. Configurar Logging

```bash
# Crear directorio de logs
mkdir -p /var/log/detection-engine

# Configurar rotación de logs
sudo tee /etc/logrotate.d/detection-engine << 'EOF'
/var/log/detection-engine/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 detection-engine detection-engine
    sharedscripts
    postrotate
        systemctl reload detection-engine > /dev/null 2>&1 || true
    endscript
}
EOF
```

### 3. Configurar Permisos

```bash
# Dar acceso a logs del sistema
sudo usermod -a -G adm detection-engine

# Si necesita leer /var/log/auth.log
sudo setfacl -m u:detection-engine:r /var/log/auth.log
```

### 4. Configurar Backup de Modelos

```bash
# Script de backup
sudo tee /usr/local/bin/backup-detection-models.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/backup/detection-models"
SOURCE_DIR="/opt/security-detection-engine/models_storage"

mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/models_$(date +%Y%m%d_%H%M%S).tar.gz -C $SOURCE_DIR .

# Mantener solo últimos 30 backups
ls -t $BACKUP_DIR/models_*.tar.gz | tail -n +31 | xargs -r rm
EOF

sudo chmod +x /usr/local/bin/backup-detection-models.sh

# Programar en crontab
echo "0 2 * * * /usr/local/bin/backup-detection-models.sh" | sudo crontab -u detection-engine -
```

---

## Troubleshooting

### Problema: "ModuleNotFoundError: No module named 'X'"

**Solución**:
```bash
# Verificar que el entorno virtual está activado
which python
# Debe mostrar: /path/to/venv/bin/python

# Re-instalar dependencias
pip install -r requirements.txt
```

### Problema: "Permission denied" al leer logs

**Solución**:
```bash
# Agregar usuario al grupo adm
sudo usermod -a -G adm $(whoami)

# O usar ACL
sudo setfacl -m u:$(whoami):r /var/log/auth.log

# Re-login para aplicar cambios de grupo
```

### Problema: "Insufficient training data"

**Solución**:
Este no es un error de instalación, sino operacional. Ver Manual de Usuario.

### Problema: Rendimiento lento

**Soluciones**:
```bash
# 1. Verificar uso de CPU/RAM
top
htop

# 2. Aumentar workers (si aplica)
# En configuración de supervisor/systemd:
numprocs=4  # Múltiples procesos

# 3. Optimizar configuración
# En detection_config.yaml:
detection:
  isolation_forest:
    n_estimators: 50  # Reducir (era 100)
```

### Problema: Docker no inicia

**Solución**:
```bash
# Ver logs
docker-compose logs

# Reconstruir imagen
docker-compose build --no-cache

# Verificar recursos
docker system df
```

---

## Desinstalación

### Desinstalación Local

```bash
# 1. Desactivar entorno virtual
deactivate

# 2. Eliminar directorio
cd ..
rm -rf security-detection-engine
```

### Desinstalación en Producción

```bash
# 1. Detener servicio
sudo systemctl stop detection-engine
sudo systemctl disable detection-engine

# 2. Eliminar archivos de configuración
sudo rm /etc/systemd/system/detection-engine.service
sudo rm /etc/supervisor/conf.d/detection-engine.conf
sudo rm /etc/nginx/sites-enabled/detection-engine

# 3. Eliminar aplicación
sudo rm -rf /opt/security-detection-engine

# 4. Eliminar usuario
sudo userdel detection-engine

# 5. Eliminar logs (opcional)
sudo rm -rf /var/log/detection-engine
```

---

## Próximos Pasos

Después de instalar:

1. **Leer Manual de Usuario**: `docs/usuario/MANUAL_USUARIO.md`
2. **Configurar sistema**: `docs/configuracion/MANUAL_CONFIGURACION.md`
3. **Integrar datos**: `docs/integracion/MANUAL_INTEGRACION.md`
4. **Entrenar primer modelo**: Ver Manual de Usuario, sección "Inicio Rápido"

---

## Checklist de Instalación

- [ ] Requisitos del sistema verificados
- [ ] Dependencias del sistema instaladas
- [ ] Código descargado/clonado
- [ ] Entorno virtual creado
- [ ] Dependencias Python instaladas
- [ ] Directorios creados
- [ ] Tests de verificación pasados
- [ ] Ejemplo básico ejecutado exitosamente
- [ ] Configuración ajustada
- [ ] Logs configurados
- [ ] Backup configurado (producción)
- [ ] Servicio configurado (producción)

---

**Última actualización**: Diciembre 2025
**Versión del documento**: 1.0.0
