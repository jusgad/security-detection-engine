# Índice de Documentación - Motor de Detección de Seguridad

**Versión del Sistema**: 1.0.0
**Última Actualización**: Diciembre 2025

---

## 📚 Documentación Disponible

### 🎯 Para Usuarios y Analistas

#### 1. **Manual de Usuario** [`usuario/MANUAL_USUARIO.md`](usuario/MANUAL_USUARIO.md)
**Audiencia**: Analistas de Seguridad, Operadores SOC

**Contenido**:
- ✅ Conceptos básicos del sistema
- ✅ Inicio rápido con datos de ejemplo
- ✅ Operaciones diarias (entrenar, detectar, revisar alertas)
- ✅ Interpretación de alertas y niveles de severidad
- ✅ Casos de uso prácticos
- ✅ Preguntas frecuentes

**Cuándo usar**: Si eres un analista que va a usar el sistema día a día.

---

### ⚙️ Para Administradores

#### 2. **Manual de Instalación** [`instalacion/MANUAL_INSTALACION.md`](instalacion/MANUAL_INSTALACION.md)
**Audiencia**: Administradores de Sistemas, DevOps

**Contenido**:
- ✅ Requisitos del sistema
- ✅ Instalación local (Linux/macOS/Windows)
- ✅ Instalación con Docker
- ✅ Instalación en producción (Nginx, Supervisor, Systemd)
- ✅ Verificación y troubleshooting
- ✅ Configuración post-instalación

**Cuándo usar**: Primera vez instalando el sistema o deployment en producción.

---

#### 3. **Manual de Configuración** [`configuracion/MANUAL_CONFIGURACION.md`](configuracion/MANUAL_CONFIGURACION.md)
**Audiencia**: Administradores de Seguridad, Analistas SOC Senior

**Contenido**:
- ✅ Archivo de configuración completo explicado
- ✅ Configuración de cada detector (Isolation Forest, Statistical, Clustering)
- ✅ Configuración de alertas y umbrales
- ✅ Perfiles de configuración por tamaño de ambiente
- ✅ Ajuste fino (tuning) para reducir falsos positivos
- ✅ Ejemplos de configuración por caso de uso

**Cuándo usar**: Para ajustar el sistema a tu ambiente específico o resolver problemas de alertas.

---

#### 4. **Manual de Integración de Datos** [`integracion/MANUAL_INTEGRACION.md`](integracion/MANUAL_INTEGRACION.md)
**Audiencia**: Ingenieros de Integración, Administradores SIEM

**Contenido**:
- ✅ Integración con SIEM (Splunk, Elastic, QRadar)
- ✅ Parsers para diferentes formatos (Syslog, JSON, CSV)
- ✅ Fuentes de datos públicas (CICIDS, NSL-KDD)
- ✅ Colección de logs del sistema
- ✅ Integración con Cloud (AWS, Azure, GCP)
- ✅ Workflows de integración completos

**Cuándo usar**: Cuando necesites conectar el sistema con tus fuentes de datos.

---

#### 5. **Manual de Administración** [`administracion/MANUAL_ADMINISTRACION.md`](administracion/MANUAL_ADMINISTRACION.md)
**Audiencia**: Administradores de Sistemas

**Contenido**:
- ✅ Monitoreo del sistema (métricas, logs)
- ✅ Mantenimiento (backup, actualizaciones)
- ✅ Escalabilidad horizontal
- ✅ Alta disponibilidad
- ✅ Troubleshooting avanzado
- ✅ Optimización de rendimiento

**Cuándo usar**: Para operaciones continuas del sistema en producción.

---

### 👨‍💻 Para Desarrolladores

#### 6. **Manual de Desarrollo** [`desarrollo/MANUAL_DESARROLLO.md`](desarrollo/MANUAL_DESARROLLO.md)
**Audiencia**: Desarrolladores, Data Scientists

**Contenido**:
- ✅ Arquitectura del código
- ✅ Cómo extender el sistema (nuevos detectores)
- ✅ API de desarrollo
- ✅ Guía de testing
- ✅ Contribución al proyecto
- ✅ Creación de plugins

**Cuándo usar**: Si necesitas personalizar o extender el sistema.

---

### 📖 Documentación Complementaria

#### 7. **Guía de Troubleshooting** [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md)
**Audiencia**: Todos

**Contenido**:
- ✅ Problemas comunes y soluciones
- ✅ Mensajes de error explicados
- ✅ Diagnóstico paso a paso
- ✅ FAQ técnico

---

#### 8. **Guía de Mejores Prácticas** [`MEJORES_PRACTICAS.md`](MEJORES_PRACTICAS.md)
**Audiencia**: Todos

**Contenido**:
- ✅ Mejores prácticas operativas
- ✅ Seguridad del sistema
- ✅ Calidad de datos
- ✅ Gestión de alertas

---

#### 9. **Lista de Fuentes de Datos** [`../DATA_SOURCES.md`](../DATA_SOURCES.md)
**Audiencia**: Analistas, Administradores

**Contenido**:
- ✅ 30+ datasets públicos gratuitos
- ✅ URLs de descarga directa
- ✅ Instrucciones para logs propios
- ✅ Herramientas de recolección

---

#### 10. **README Principal** [`../README.md`](../README.md)
**Audiencia**: Todos

**Contenido**:
- ✅ Descripción general del proyecto
- ✅ Features principales
- ✅ Quick start
- ✅ Arquitectura de alto nivel
- ✅ Referencias y roadmap

---

## 🗺️ Rutas de Aprendizaje

### Ruta 1: Analista de Seguridad (Uso Básico)

```
1. README.md (20 min)
   ↓
2. Manual de Usuario (1 hora)
   ↓
3. DATA_SOURCES.md (30 min)
   ↓
4. Manual de Integración - Sección de parsers (30 min)
   ↓
Listo para empezar a usar el sistema ✓
```

**Tiempo total**: ~2.5 horas

---

### Ruta 2: Administrador (Deployment)

```
1. Manual de Instalación (1 hora)
   ↓
2. Manual de Configuración (1.5 horas)
   ↓
3. Manual de Integración (1 hora)
   ↓
4. Manual de Administración (1 hora)
   ↓
Sistema en producción ✓
```

**Tiempo total**: ~4.5 horas

---

### Ruta 3: Desarrollador (Extensión)

```
1. README.md + Arquitectura (30 min)
   ↓
2. Manual de Usuario - Casos de uso (30 min)
   ↓
3. Manual de Desarrollo (2 horas)
   ↓
4. Código fuente en src/ (variable)
   ↓
Listo para desarrollar extensiones ✓
```

**Tiempo total**: ~3+ horas

---

### Ruta 4: Quick Start (Mínimo)

```
1. README.md - Quick Start (15 min)
   ↓
2. Ejecutar quickstart.sh (5 min)
   ↓
3. Manual de Usuario - Inicio Rápido (15 min)
   ↓
Sistema funcionando con datos de ejemplo ✓
```

**Tiempo total**: ~35 minutos

---

## 📂 Estructura de Directorios de Documentación

```
docs/
├── INDICE_DOCUMENTACION.md          ← Este archivo
├── usuario/
│   └── MANUAL_USUARIO.md            ← Para analistas
├── instalacion/
│   └── MANUAL_INSTALACION.md        ← Para sysadmins
├── configuracion/
│   └── MANUAL_CONFIGURACION.md      ← Para tuning
├── integracion/
│   └── MANUAL_INTEGRACION.md        ← Para conectar datos
├── administracion/
│   └── MANUAL_ADMINISTRACION.md     ← Para ops
├── desarrollo/
│   └── MANUAL_DESARROLLO.md         ← Para devs
├── TROUBLESHOOTING.md               ← Solución de problemas
└── MEJORES_PRACTICAS.md             ← Best practices

../
├── README.md                         ← Inicio
└── DATA_SOURCES.md                   ← Fuentes de datos
```

---

## 🎯 Buscar por Necesidad

### "Necesito instalar el sistema"
→ [`instalacion/MANUAL_INSTALACION.md`](instalacion/MANUAL_INSTALACION.md)

### "¿Cómo uso el sistema día a día?"
→ [`usuario/MANUAL_USUARIO.md`](usuario/MANUAL_USUARIO.md)

### "Tengo muchos falsos positivos"
→ [`configuracion/MANUAL_CONFIGURACION.md`](configuracion/MANUAL_CONFIGURACION.md) (Sección: Ajuste Fino)

### "¿Dónde consigo datos para entrenar?"
→ [`../DATA_SOURCES.md`](../DATA_SOURCES.md)

### "¿Cómo conecto mis logs de Elasticsearch?"
→ [`integracion/MANUAL_INTEGRACION.md`](integracion/MANUAL_INTEGRACION.md)

### "¿Cómo interpreto esta alerta?"
→ [`usuario/MANUAL_USUARIO.md`](usuario/MANUAL_USUARIO.md) (Sección: Interpretación de Alertas)

### "Tengo un error X"
→ [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md)

### "Quiero crear un detector personalizado"
→ [`desarrollo/MANUAL_DESARROLLO.md`](desarrollo/MANUAL_DESARROLLO.md)

### "¿Cómo escalo el sistema?"
→ [`administracion/MANUAL_ADMINISTRACION.md`](administracion/MANUAL_ADMINISTRACION.md)

---

## 📝 Estado de Documentación

| Documento | Estado | Idioma | Última Actualización |
|-----------|--------|--------|---------------------|
| README.md | ✅ Completo | EN | 2025-12 |
| Manual de Usuario | ✅ Completo | ES | 2025-12 |
| Manual de Instalación | ✅ Completo | ES | 2025-12 |
| Manual de Configuración | ✅ Completo | ES | 2025-12 |
| Manual de Integración | 🟡 En progreso | ES | 2025-12 |
| Manual de Administración | 🟡 En progreso | ES | 2025-12 |
| Manual de Desarrollo | 🟡 En progreso | ES | 2025-12 |
| Troubleshooting | 🟡 En progreso | ES | 2025-12 |
| Mejores Prácticas | 🟡 En progreso | ES | 2025-12 |
| DATA_SOURCES.md | ✅ Completo | EN/ES | 2025-12 |

---

## 🔄 Actualizaciones de Documentación

### Cómo Mantenerse Actualizado

Los manuales se actualizan cuando:
- Se agregan nuevas funcionalidades
- Se encuentran errores en la documentación
- Los usuarios solicitan clarificaciones

**Verificar versión**:
Cada documento tiene un header con:
```markdown
**Versión**: 1.0.0
**Fecha**: Diciembre 2025
```

---

## 🤝 Contribuir a la Documentación

¿Encontraste un error? ¿Falta información?

1. Crear issue en GitHub con etiqueta `documentation`
2. O enviar Pull Request con correcciones
3. O contactar a: security-team@yourcompany.com

---

## 📞 Soporte

- **Documentación**: Revisar este índice
- **Issues Técnicos**: GitHub Issues
- **Preguntas Generales**: Manual de Usuario - FAQ
- **Emergencias**: Contactar al equipo de seguridad

---

**Este índice se actualiza con cada nuevo documento agregado**

---

**Última actualización del índice**: Diciembre 2025
