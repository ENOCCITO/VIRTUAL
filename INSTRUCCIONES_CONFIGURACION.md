# 🚀 INSTRUCCIONES DE CONFIGURACIÓN - SISTEMA DE LLAVES V2

## 📋 Resumen de Cambios Realizados

✅ **Archivos modificados:**
- `proyecto_llaves/settings.py` - Configurado para usar `sistema_llaves_v2`
- `proyecto_llaves/urls.py` - Agregadas rutas V2
- Directorios `logs/` y `media/` creados

✅ **Archivos V2 ya existentes:**
- `aplicacion_llaves/models_v2.py` - Modelos para la nueva base de datos
- `aplicacion_llaves/views_v2.py` - Vistas del sistema V2
- `aplicacion_llaves/urls_v2.py` - Rutas del sistema V2
- `nueva_base_datos_sistema_llaves.sql` - Script SQL para crear la base de datos
- `migrar_a_v2.py` - Script para migrar datos del sistema anterior

## 🔧 PASOS PARA CONFIGURAR EL SISTEMA

### 1. Crear la Base de Datos
```bash
# Abre Laragon y MySQL
# Ejecuta el script SQL en phpMyAdmin o HeidiSQL:
nueva_base_datos_sistema_llaves.sql
```

### 2. Configurar el Entorno Virtual
```bash
# Activar el entorno virtual
cd proyecto_llaves
venv\Scripts\activate  # En Windows
```

### 3. Instalar Dependencias (si no están instaladas)
```bash
pip install django mysqlclient pillow pyfingerprint pyserial
```

### 4. Ejecutar el Script de Configuración Automática
```bash
python configurar_sistema_v2.py
```

Este script:
- ✅ Verifica la conexión a la base de datos
- ✅ Ejecuta las migraciones de Django
- ✅ Crea un superusuario
- ✅ Verifica la configuración

### 5. Iniciar el Servidor
```bash
python manage.py runserver
```

### 6. Acceder al Sistema V2
- **URL:** http://127.0.0.1:8000/v2/dashboard-v2/
- **Usuario:** admin (o el que creaste)
- **Contraseña:** admin123 (o la que configuraste)

## 🎯 FUNCIONALIDADES DEL SISTEMA V2

### 📊 Dashboard Principal
- Vista general del sistema
- Estadísticas de personal, ambientes y llaves
- Acceso rápido a todas las funciones

### 🏢 Gestión de Ambientes
- **URL:** http://127.0.0.1:8000/v2/consultar-ambientes/
- Consultar todos los ambientes
- Agregar nuevos ambientes desde la misma vista
- Asignar llaves automáticamente

### 📅 Gestión de Programaciones
- **URL:** http://127.0.0.1:8000/v2/consultar-programaciones/
- Consultar programaciones existentes
- Agregar nuevas programaciones
- Configurar horarios y duración

### 👥 Gestión de Personal
- **URL:** http://127.0.0.1:8000/v2/consultar-personal/
- Consultar todo el personal
- Agregar nuevo personal con tipo específico
- Capturar huellas digitales
- Límites automáticos según tipo de personal

## 🔐 TIPOS DE PERSONAL Y PERMISOS

### 👨‍🏫 INSTRUCTORES
- **Límite:** 1 llave por día (día completo) o 2 llaves (medio día)
- **Permisos:** Normales

### 🧹 ASEO
- **Límite:** Sin límite (permisos especiales)
- **Permisos:** Acceso a todas las llaves disponibles

### 🛡️ SEGURIDAD
- **Límite:** Sin límite (permisos especiales)
- **Permisos:** Acceso a todas las llaves disponibles

### 👨‍💼 ADMINISTRATIVO
- **Límite:** 1 llave por día
- **Permisos:** Normales

## 📁 ESTRUCTURA DE ARCHIVOS

```
proyecto_llaves/
├── aplicacion_llaves/
│   ├── models_v2.py          # Modelos V2
│   ├── views_v2.py           # Vistas V2
│   ├── urls_v2.py            # Rutas V2
│   └── templates/            # Plantillas HTML
├── proyecto_llaves/
│   ├── settings.py           # Configuración actualizada
│   └── urls.py               # Rutas principales
├── nueva_base_datos_sistema_llaves.sql
├── migrar_a_v2.py
├── configurar_sistema_v2.py
└── INSTRUCCIONES_CONFIGURACION.md
```

## 🔄 MIGRACIÓN DE DATOS (OPCIONAL)

Si tienes datos en el sistema anterior (`sicefa`):

```bash
python migrar_a_v2.py
```

Este script migrará:
- Personal existente
- Ambientes
- Llaves
- Configuraciones

## 🐛 SOLUCIÓN DE PROBLEMAS

### Error de Conexión a la Base de Datos
1. Verifica que MySQL esté ejecutándose en Laragon
2. Confirma que la base de datos `sistema_llaves_v2` existe
3. Verifica las credenciales en `settings.py`

### Error de Migraciones
```bash
python manage.py makemigrations aplicacion_llaves
python manage.py migrate
```

### Error de Archivos Estáticos
```bash
python manage.py collectstatic
```

### Error de Permisos
- Verifica que el usuario MySQL tenga permisos completos
- Asegúrate de que el directorio del proyecto tenga permisos de escritura

## 📞 SOPORTE

Si encuentras problemas:
1. Revisa los logs en `logs/sistema_llaves.log`
2. Verifica la consola del servidor Django
3. Confirma que todos los archivos están en su lugar correcto

## 🎉 ¡LISTO!

Una vez completados estos pasos, tendrás el Sistema de Gestión de Llaves V2 completamente funcional con todas las características que solicitaste:

- ✅ Consultar y agregar desde la misma vista
- ✅ Asignación automática de llaves a ambientes
- ✅ Tipos de personal con permisos específicos
- ✅ Límites de llaves según tipo de personal
- ✅ Almacenamiento de huellas en LONGBLOB
- ✅ Sistema robusto y escalable

¡Disfruta tu nuevo sistema! 🚀
