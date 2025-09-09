# 🔑 RECREACIÓN DEL SISTEMA DE LLAVES

## 📋 Descripción

Este conjunto de scripts permite recrear completamente el sistema de llaves con una nueva distribución circular mejorada. Cada módulo tendrá exactamente **26 posiciones**:

- **25 llaves normales** distribuidas en 360°
- **1 punto cero** en la posición 0° (llave maestra)

## 🎯 Características del Nuevo Sistema

### Distribución Angular
- **Punto cero**: Posición 0, Ángulo 0°
- **Llave 1**: Posición 1, Ángulo 14.4°
- **Llave 2**: Posición 2, Ángulo 28.8°
- **Llave 3**: Posición 3, Ángulo 43.2°
- **...**
- **Llave 25**: Posición 25, Ángulo 360°

### Módulos
- **Módulo 1**: LLAVE-M1-P0, LLAVE-M1-L01, LLAVE-M1-L02, ..., LLAVE-M1-L25
- **Módulo 2**: LLAVE-M2-P0, LLAVE-M2-L01, LLAVE-M2-L02, ..., LLAVE-M2-L25
- **Módulo 3**: LLAVE-M3-P0, LLAVE-M3-L01, LLAVE-M3-L02, ..., LLAVE-M3-L25
- **Módulo 4**: LLAVE-M4-P0, LLAVE-M4-L01, LLAVE-M4-L02, ..., LLAVE-M4-L25

### Total de Posiciones
- **4 módulos × 26 posiciones = 104 posiciones totales**
- **4 puntos cero + 100 llaves normales**

## 🚀 Pasos para la Recreación

### 1. Verificar Estado Actual
```bash
cd proyecto_llaves
python verificar_estado_actual.py
```

Este script te mostrará:
- Cuántas llaves existen actualmente
- Distribución por módulos
- Asignaciones activas
- Problemas de integridad

### 2. Hacer Backup (RECOMENDADO)
```bash
python backup_llaves.py
```

**⚠️ IMPORTANTE**: Este paso es crucial para preservar tus datos existentes.

El backup incluye:
- Todas las llaves existentes
- Todas las asignaciones
- Ambientes con llaves asignadas
- Archivos de resumen legibles

### 3. Recrear Sistema
```bash
python recrear_sistema_llaves.py
```

Este script:
- Elimina todas las llaves existentes
- Crea el ambiente "ALMACEN LLAVES"
- Crea las 104 posiciones (4 módulos × 26 posiciones)
- Asigna posiciones angulares precisas
- Verifica la integridad del sistema

## 📁 Archivos Creados

### Scripts Principales
- `verificar_estado_actual.py` - Verifica el estado antes de proceder
- `backup_llaves.py` - Hace backup completo del sistema
- `recrear_sistema_llaves.py` - Recrea el sistema completo

### Archivos de Backup
- `backup_llaves_[timestamp]/` - Directorio con todos los backups
  - `llaves_backup.json` - Backup completo de llaves
  - `llaves_resumen.json` - Resumen legible de llaves
  - `asignaciones_backup.json` - Backup de asignaciones
  - `asignaciones_resumen.json` - Resumen de asignaciones
  - `ambientes_con_llaves_resumen.json` - Resumen de ambientes
  - `info_backup.json` - Información del backup

## ⚠️ Advertencias Importantes

### Antes de Proceder
1. **Haz backup de tu base de datos completa**
2. **Verifica que no haya asignaciones activas críticas**
3. **Asegúrate de tener permisos de escritura en la base de datos**

### Lo que se Eliminará
- **TODAS las llaves existentes**
- **TODAS las asignaciones de llaves**
- **Relaciones entre ambientes y llaves**

### Lo que se Preservará
- **Ambientes** (excepto relaciones con llaves)
- **Personal**
- **Programaciones**
- **Logs de acceso**
- **Administradores**

## 🔄 Restauración

Si necesitas restaurar el sistema anterior:

1. **Restaurar desde backup de base de datos** (recomendado)
2. **Usar archivos JSON del backup**:
   - `llaves_backup.json` para restaurar llaves
   - `asignaciones_backup.json` para restaurar asignaciones

## 📊 Verificación Post-Recreación

Después de recrear el sistema, puedes verificar:

```bash
python verificar_estado_actual.py
```

Deberías ver:
- **Total de llaves: 104**
- **Módulo 1: 26 posiciones**
- **Módulo 2: 26 posiciones**
- **Módulo 3: 26 posiciones**
- **Módulo 4: 26 posiciones**
- **Puntos cero: 4**
- **Llaves con ángulo: 104**

## 🎯 Beneficios del Nuevo Sistema

1. **Distribución Angular Precisa**: Cada llave tiene una posición angular exacta
2. **Punto Cero Dedicado**: Posición especial para llave maestra
3. **Sistema Modular**: 4 módulos independientes y organizados
4. **Escalabilidad**: Fácil agregar más módulos si es necesario
5. **Integridad**: Sin posiciones duplicadas o conflictivas

## 🆘 Solución de Problemas

### Error de Conexión a Base de Datos
- Verifica que `settings_v2.py` esté configurado correctamente
- Asegúrate de que la base de datos esté accesible

### Error de Permisos
- Verifica que tengas permisos de escritura en la base de datos
- Asegúrate de que Django pueda crear/modificar tablas

### Error de Transacción
- Si falla la recreación, la base de datos se mantendrá intacta
- Revisa los logs para identificar el problema específico

## 📞 Soporte

Si encuentras problemas:

1. **Revisa los mensajes de error** en la consola
2. **Verifica los logs** de Django
3. **Confirma la configuración** de la base de datos
4. **Haz backup** antes de intentar solucionar problemas

---

**🎉 ¡Tu nuevo sistema de llaves estará listo con distribución circular perfecta!**
