# 📋 Documentación del Sistema de Huellas Digitales

## 🎯 Descripción General

El sistema de gestión de llaves V2 incluye funcionalidad completa para la captura y almacenamiento de huellas digitales del personal. Esta funcionalidad permite el control de acceso biométrico a los ambientes del sistema.

## 🔧 Configuración del Hardware

### Sensor de Huella Digital
- **Puerto**: COM3 (configurable)
- **Protocolo**: Serial (RS-232)
- **Velocidad**: 9600 baudios
- **Timeout**: 5 segundos

### Requisitos del Sistema
- Windows 10/11
- Puerto COM disponible
- Driver del sensor instalado
- Python con pyserial

## 🚀 Instalación y Configuración

### 1. Instalar Dependencias
```bash
pip install pyserial==3.5
```

### 2. Verificar Conexión
```bash
python test_huella.py
```

### 3. Configurar Puerto (si es necesario)
Editar `aplicacion_llaves/huella_utils.py`:
```python
sensor = SensorHuella(puerto='COM3')  # Cambiar puerto si es necesario
```

## 📱 Uso del Sistema

### Captura de Huella en Modal de Agregar Personal

1. **Abrir Modal de Agregar Personal**
   - Ir a "Gestión de Personal"
   - Hacer clic en "Agregar Personal"

2. **Llenar Datos Básicos**
   - Completar nombre y apellidos (obligatorio)
   - Llenar otros campos según necesidad

3. **Capturar Huella Digital**
   - En la sección "Registro de Huella Digital"
   - Hacer clic en "Capturar Huella"
   - Seguir las instrucciones en pantalla

4. **Proceso de Captura**
   - El sistema se conecta al puerto COM3
   - Inicializa el sensor de huella
   - Guía al usuario para colocar el dedo
   - Captura y procesa la imagen
   - Verifica la calidad de la huella
   - Almacena los datos en la base de datos

5. **Guardar Personal**
   - Hacer clic en "Guardar Personal"
   - La huella se almacena junto con los datos del personal

### Captura de Huella para Personal Existente

1. **Acceder a la Lista de Personal**
   - Ir a "Gestión de Personal"

2. **Seleccionar Personal**
   - Buscar el personal en la lista
   - Hacer clic en el botón de huella (👆)

3. **Capturar Huella**
   - Seguir el mismo proceso que para nuevo personal

## 🗄️ Almacenamiento en Base de Datos

### Estructura de Datos
```sql
-- Campo huella_digital en tabla personal
huella_digital LONGBLOB  -- Datos binarios de la huella
fecha_registro_huella DATETIME  -- Fecha de captura
```

### Formato de Almacenamiento
- **Tipo**: LONGBLOB (MySQL)
- **Codificación**: Base64 para transmisión
- **Tamaño**: ~512 bytes por huella
- **Calidad**: 70-100% (mínimo recomendado: 70%)

## 🔍 Funcionalidades Técnicas

### Clase SensorHuella
```python
from aplicacion_llaves.huella_utils import SensorHuella

# Crear instancia
sensor = SensorHuella(puerto='COM3')

# Conectar
if sensor.conectar():
    # Inicializar
    if sensor.inicializar_sensor():
        # Capturar huella
        huella = sensor.capturar_huella()
        if huella:
            print(f"Huella capturada: {huella['tamaño']} bytes")
    
    # Desconectar
    sensor.desconectar()
```

### Funciones de Utilidad
```python
from aplicacion_llaves.huella_utils import (
    capturar_huella_simulada,
    procesar_huella_para_almacenamiento,
    decodificar_huella_desde_almacenamiento
)

# Captura simulada (para desarrollo)
huella_sim = capturar_huella_simulada()

# Procesar para almacenamiento
datos_codificados = procesar_huella_para_almacenamiento(huella_sim['datos'])

# Decodificar desde almacenamiento
datos_originales = decodificar_huella_desde_almacenamiento(datos_codificados)
```

## 🛠️ Solución de Problemas

### Error: "No se pudo conectar al sensor"
**Causas posibles:**
- Sensor no conectado
- Puerto incorrecto
- Driver no instalado
- Puerto ocupado por otra aplicación

**Soluciones:**
1. Verificar conexión física del sensor
2. Verificar puerto en Administrador de dispositivos
3. Instalar driver del sensor
4. Cerrar otras aplicaciones que usen el puerto

### Error: "No se pudo capturar la huella"
**Causas posibles:**
- Sensor no inicializado correctamente
- Dedo no colocado correctamente
- Calidad de imagen insuficiente
- Problemas de iluminación

**Soluciones:**
1. Limpiar sensor con paño suave
2. Asegurar iluminación adecuada
3. Colocar dedo completamente en el sensor
4. Intentar con otro dedo

### Modo Simulación
Si el sensor real no está disponible, el sistema automáticamente:
1. Detecta la falta de conexión
2. Activa el modo simulación
3. Genera datos de huella simulados
4. Permite probar la funcionalidad

## 📊 Monitoreo y Logs

### Logs del Sistema
```python
# Los logs se guardan en:
logs/sistema_llaves.log

# Ejemplo de log de captura:
2024-01-15 10:30:15 - INFO - Conectado al sensor de huella en COM3
2024-01-15 10:30:16 - INFO - Sensor inicializado correctamente
2024-01-15 10:30:18 - INFO - Huella capturada: 512 bytes, calidad: 85%
```

### Métricas de Calidad
- **Excelente**: 90-100%
- **Buena**: 80-89%
- **Aceptable**: 70-79%
- **Rechazada**: <70%

## 🔒 Seguridad

### Protección de Datos
- Los datos de huella se almacenan en formato binario
- No se pueden recuperar como imagen original
- Solo se usan para comparación biométrica
- Cumple con estándares de privacidad

### Verificación de Huella
```python
# Verificar huella capturada contra almacenada
if sensor.verificar_huella(huella_almacenada):
    print("Huella verificada correctamente")
else:
    print("Huella no coincide")
```

## 🚀 Próximas Mejoras

### Funcionalidades Planificadas
- [ ] Soporte para múltiples huellas por persona
- [ ] Verificación en tiempo real
- [ ] Integración con control de acceso físico
- [ ] Reportes de uso de huellas
- [ ] Backup automático de datos biométricos

### Optimizaciones Técnicas
- [ ] Algoritmos de comparación mejorados
- [ ] Compresión de datos de huella
- [ ] Caché de verificación
- [ ] Soporte para más tipos de sensores

## 📞 Soporte Técnico

### Información de Contacto
- **Desarrollador**: Sistema de Llaves V2
- **Versión**: 2.0
- **Fecha**: Enero 2024

### Recursos Adicionales
- `test_huella.py` - Script de pruebas
- `huella_utils.py` - Utilidades técnicas
- `DOCUMENTACION_HUELLA.md` - Esta documentación

---

**Nota**: Esta funcionalidad está diseñada para funcionar tanto con sensores reales como en modo simulación para desarrollo y pruebas.
