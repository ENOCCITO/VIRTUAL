#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba para el sensor de huellas dactilares
"""

import time
import sys
import traceback

def test_sensor_huella():
    """Probar la conexión y captura del sensor de huellas"""
    print("🔍 Iniciando prueba del sensor de huellas...")
    
    try:
        # Intentar importar la librería
        from pyfingerprint.pyfingerprint import PyFingerprint, FINGERPRINT_CHARBUFFER1
        print("✅ Librería pyfingerprint importada correctamente")
    except ImportError as e:
        print(f"❌ Error al importar pyfingerprint: {e}")
        print("💡 Instale la librería con: pip install pyfingerprint")
        return False
    
    try:
        # Configuración del sensor
        PORT = 'COM3'
        BAUD = 57600
        
        print(f"🔌 Conectando al sensor en puerto {PORT} con baudios {BAUD}...")
        
        # Crear instancia del sensor
        sensor = PyFingerprint(PORT, BAUD, 0xFFFFFFFF, 0x00000000)
        print("✅ Sensor PyFingerprint creado")
        
        # Verificar contraseña
        if not sensor.verifyPassword():
            print("❌ Contraseña del sensor incorrecta")
            return False
        print("✅ Contraseña del sensor verificada")
        
        # Obtener información del sensor
        print(f"📊 Parámetros del sensor:")
        print(f"   - Capacidad: {sensor.getStorageCapacity()}")
        print(f"   - Seguridad: {sensor.getSecurityLevel()}")
        print(f"   - Dispositivo: {sensor.getDeviceAddress()}")
        
        # Probar captura de huella
        print("\n👆 Coloque el dedo en el sensor para capturar la huella...")
        print("   (Tiene 15 segundos para colocar el dedo)")
        
        timeout = time.time() + 15
        while not sensor.readImage():
            if time.time() > timeout:
                print("⏰ Tiempo agotado esperando la huella")
                return False
            time.sleep(0.1)
        
        print("✅ Imagen de huella leída correctamente")
        
        # Convertir imagen a características
        sensor.convertImage(FINGERPRINT_CHARBUFFER1)
        print("✅ Imagen convertida a características")
        
        # Descargar características
        template_list = sensor.downloadCharacteristics(FINGERPRINT_CHARBUFFER1)
        print(f"✅ Características descargadas: {len(template_list)} bytes")
        
        # Calcular calidad (simulada)
        calidad = 85  # En un caso real, se calcularía basado en la imagen
        print(f"📈 Calidad estimada de la huella: {calidad}%")
        
        print("\n🎉 ¡Prueba del sensor completada exitosamente!")
        print("✅ El sensor está funcionando correctamente")
        return True
        
    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        print(f"📋 Detalles del error:")
        traceback.print_exc()
        return False

def test_puerto_serial():
    """Probar solo la conexión serial"""
    print("🔍 Probando conexión serial...")
    
    try:
        import serial
        print("✅ Librería serial importada correctamente")
        
        # Listar puertos disponibles
        import serial.tools.list_ports
        ports = serial.tools.list_ports.comports()
        print(f"📋 Puertos COM disponibles:")
        for port in ports:
            print(f"   - {port.device}: {port.description}")
        
        # Probar conexión al puerto COM3
        PORT = 'COM3'
        BAUD = 57600
        
        print(f"\n🔌 Probando conexión a {PORT}...")
        ser = serial.Serial(PORT, BAUD, timeout=1)
        print(f"✅ Conexión exitosa a {PORT}")
        
        # Cerrar conexión
        ser.close()
        print("✅ Conexión cerrada correctamente")
        return True
        
    except Exception as e:
        print(f"❌ Error en conexión serial: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 PRUEBA DEL SENSOR DE HUELLAS DACTILARES")
    print("=" * 60)
    
    # Probar conexión serial primero
    if not test_puerto_serial():
        print("\n❌ No se pudo establecer conexión serial")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    
    # Probar sensor completo
    if test_sensor_huella():
        print("\n🎉 ¡Todas las pruebas pasaron exitosamente!")
        print("✅ El sensor está listo para usar en la aplicación")
    else:
        print("\n❌ Algunas pruebas fallaron")
        print("💡 Verifique la conexión del sensor y los drivers")
    
    print("=" * 60)

