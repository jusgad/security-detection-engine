# Documentación en Español - Motor de Detección de Seguridad

Bienvenido a la documentación completa del Motor de Detección de Seguridad.

## 🚀 Inicio Rápido

### Para Nuevos Usuarios

1. **Lee primero**: [`usuario/MANUAL_USUARIO.md`](usuario/MANUAL_USUARIO.md)
2. **Instala**: [`instalacion/MANUAL_INSTALACION.md`](instalacion/MANUAL_INSTALACION.md)
3. **Ejecuta**: `./quickstart.sh` en la raíz del proyecto

### Para Ver Toda la Documentación

Consulta el **[Índice de Documentación](INDICE_DOCUMENTACION.md)** para una guía completa.

---

## 📚 Manuales Disponibles

### 1️⃣ Para Usuarios y Analistas

#### [**Manual de Usuario**](usuario/MANUAL_USUARIO.md)
Cómo usar el sistema día a día para detectar amenazas.

**Incluye**:
- Conceptos básicos
- Operaciones diarias
- Interpretación de alertas
- Casos de uso reales
- FAQ

**Tiempo de lectura**: ~1 hora

---

### 2️⃣ Para Instalación y Configuración

#### [**Manual de Instalación**](instalacion/MANUAL_INSTALACION.md)
Cómo instalar el sistema (local, Docker, producción).

**Incluye**:
- Requisitos del sistema
- Instalación paso a paso
- Docker deployment
- Configuración de producción
- Verificación y troubleshooting

**Tiempo de lectura**: ~1 hora

#### [**Manual de Configuración**](configuracion/MANUAL_CONFIGURACION.md)
Cómo ajustar el sistema a tu ambiente.

**Incluye**:
- Explicación de cada parámetro
- Perfiles por tamaño de empresa
- Ajuste fino (tuning)
- Reducción de falsos positivos

**Tiempo de lectura**: ~1.5 horas

---

### 3️⃣ Para Operaciones

#### [**Guía de Troubleshooting**](TROUBLESHOOTING.md)
Solución de problemas comunes.

**Incluye**:
- Problemas de instalación
- Problemas de detección
- Problemas de rendimiento
- Scripts de diagnóstico

**Tiempo de lectura**: Consulta según necesidad

#### [**Mejores Prácticas**](MEJORES_PRACTICAS.md)
Recomendaciones para operación óptima.

**Incluye**:
- Calidad de datos
- Entrenamiento de modelos
- Gestión de alertas
- Seguridad del sistema
- Mantenimiento

**Tiempo de lectura**: ~1 hora

---

## 🔍 Encuentra lo que Necesitas

### Por Rol

**Eres Analista de Seguridad?**
→ [Manual de Usuario](usuario/MANUAL_USUARIO.md)

**Eres Administrador de Sistemas?**
→ [Manual de Instalación](instalacion/MANUAL_INSTALACION.md) + [Manual de Configuración](configuracion/MANUAL_CONFIGURACION.md)

**Eres Ingeniero DevOps?**
→ [Manual de Instalación](instalacion/MANUAL_INSTALACION.md) - Sección Producción

**Eres SOC Lead?**
→ [Manual de Usuario](usuario/MANUAL_USUARIO.md) + [Mejores Prácticas](MEJORES_PRACTICAS.md)

---

### Por Tarea

**"Necesito instalar el sistema"**
→ [Manual de Instalación](instalacion/MANUAL_INSTALACION.md)

**"Tengo muchos falsos positivos"**
→ [Manual de Configuración](configuracion/MANUAL_CONFIGURACION.md) → Sección "Ajuste Fino"

**"¿Dónde consigo datos para entrenar?"**
→ [../DATA_SOURCES.md](../DATA_SOURCES.md)

**"No entiendo esta alerta"**
→ [Manual de Usuario](usuario/MANUAL_USUARIO.md) → Sección "Interpretación de Alertas"

**"El sistema está lento"**
→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) → "Problemas de Rendimiento"

**"¿Cómo integro con mi SIEM?"**
→ [Ejemplos de integración](../examples/data_integration/)

---

## 📊 Progreso de Lectura Sugerido

### Nivel 1: Básico (2-3 horas)
```
✓ Manual de Usuario
✓ Ejecutar quickstart.sh
✓ Revisar ejemplos básicos
```

**Resultado**: Puedes usar el sistema con datos de ejemplo.

### Nivel 2: Operacional (4-6 horas)
```
✓ Nivel 1
✓ Manual de Instalación
✓ Manual de Configuración
✓ DATA_SOURCES.md
```

**Resultado**: Puedes implementar el sistema con tus datos.

### Nivel 3: Avanzado (8-10 horas)
```
✓ Nivel 2
✓ Mejores Prácticas
✓ Troubleshooting
✓ Ejemplos de integración
```

**Resultado**: Puedes operar el sistema en producción.

---

## 🆘 ¿Necesitas Ayuda?

### 1. Busca en la Documentación
Usa el [Índice de Documentación](INDICE_DOCUMENTACION.md) para encontrar el tema específico.

### 2. Revisa Troubleshooting
La mayoría de problemas comunes están documentados en [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

### 3. Consulta FAQ
Cada manual tiene su sección de preguntas frecuentes.

### 4. Contacta Soporte
- **GitHub Issues**: Para bugs y feature requests
- **Email**: security-team@yourcompany.com

---

## 📝 Estado de Documentación

| Documento | Estado | Última Actualización |
|-----------|--------|---------------------|
| Manual de Usuario | ✅ Completo | Dic 2025 |
| Manual de Instalación | ✅ Completo | Dic 2025 |
| Manual de Configuración | ✅ Completo | Dic 2025 |
| Troubleshooting | ✅ Completo | Dic 2025 |
| Mejores Prácticas | ✅ Completo | Dic 2025 |
| Índice de Documentación | ✅ Completo | Dic 2025 |

---

## 🌐 Documentación en Otros Idiomas

- **Inglés**: Ver [`../README.md`](../README.md) (documentación técnica principal)
- **Español**: Estás aquí ✓

---

## 🤝 Contribuir a la Documentación

¿Encontraste un error? ¿Algo no está claro?

1. Abre un issue en GitHub con tag `documentation`
2. O envía un Pull Request con correcciones
3. O contacta al equipo de documentación

---

## 📖 Convenciones de Documentación

- ✅ **DO**: Mejores prácticas recomendadas
- ❌ **DON'T**: Prácticas a evitar
- ⚠️ **ADVERTENCIA**: Información crítica
- 💡 **TIP**: Consejo útil
- 📌 **NOTA**: Información adicional

---

**¡Feliz detección de amenazas! 🔒🛡️**

---

Para comenzar, ve a: [Manual de Usuario](usuario/MANUAL_USUARIO.md)
