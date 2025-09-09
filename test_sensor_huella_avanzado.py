#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script avanzado de prueba para el sensor de huellas dactilares
Prueba diferentes configuraciones hasta encontrar la correcta
"""

import time
import sys
import traceback
import serial

def test_diferentes_baudios():
    """Probar diferentes velocidades de baudios"""
    print("🔍 Probando diferentes velocidades de baudios...")
    
    PORT = 'COM3'
    baudios = [9600, 19200, 38400, 57600, 115200]
    
    for baud in baudios:
        print(f"   Probando {baud} baudios...", end=" ")
        try:
            ser = serial.Serial(PORT, baud, timeout=2)
            time.sleep(0.5)  # Esperar a que se estabilice
            
            # Intentar leer algo del puerto
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                print(f"✅ Datos recibidos: {len(data)} bytes")
            else:
                print("✅ Sin datos, pero conexión estable")
            
            ser.close()
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print()

def test_protocolo_manual():
    """Probar comunicación manual con el sensor"""
    print("🔍 Probando comunicación manual con el sensor...")
    
    PORT = 'COM3'
    BAUD = 57600
    
    try:
        ser = serial.Serial(PORT, BAUD, timeout=2)
        print(f"✅ Conectado a {PORT} con {BAUD} baudios")
        
        # Comando de prueba simple (puede variar según el sensor)
        comandos_prueba = [
            b'\x55\xAA\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00',  # Comando genérico
            b'\xEF\x01\xFF\xFF\xFF\xFF\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00',  # Comando AS608
            b'\x02\x00\x00\x00\x02',  # Comando simple
            b'\x55\xAA\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00',  # Otro formato
        ]
        
        for i, comando in enumerate(comandos_prueba):
            print(f"   Enviando comando {i+1}...", end=" ")
            try:
                ser.write(comando)
                time.sleep(0.5)
                
                if ser.in_waiting > 0:
                    respuesta = ser.read(ser.in_waiting)
                    print(f"✅ Respuesta: {respuesta.hex()}")
                else:
                    print("⏳ Sin respuesta")
                    
            except Exception as e:
                print(f"❌ Error: {e}")
        
        ser.close()
        
    except Exception as e:
        print(f"❌ Error de conexión: {e}")

def test_pyfingerprint_diferentes_configs():
    """Probar pyfingerprint con diferentes configuraciones"""
    print("🔍 Probando pyfingerprint con diferentes configuraciones...")
    
    try:
        from pyfingerprint.pyfingerprint import PyFingerprint
        print("✅ Librería pyfingerprint importada")
    except ImportError as e:
        print(f"❌ Error al importar pyfingerprint: {e}")
        return False
    
    configuraciones = [
        {'port': 'COM3', 'baud': 9600, 'address': 0xFFFFFFFF, 'password': 0x00000000},
        {'port': 'COM3', 'baud': 19200, 'address': 0xFFFFFFFF, 'password': 0x00000000},
        {'port': 'COM3', 'baud': 38400, 'address': 0xFFFFFFFF, 'password': 0x00000000},
        {'port': 'COM3', 'baud': 57600, 'address': 0xFFFFFFFF, 'password': 0x00000000},
        {'port': 'COM3', 'baud': 115200, 'address': 0xFFFFFFFF, 'password': 0x00000000},
        {'port': 'COM3', 'baud': 57600, 'address': 0x00000000, 'password': 0x00000000},
        {'port': 'COM3', 'baud': 57600, 'address': 0xFFFFFFFF, 'password': 0xFFFFFFFF},
    ]
    
    for i, config in enumerate(configuraciones):
        print(f"   Configuración {i+1}: {config['baud']} baudios, addr=0x{config['address']:08X}, pwd=0x{config['password']:08X}...", end=" ")
        try:
            sensor = PyFingerprint(
                config['port'], 
                config['baud'], 
                config['address'], 
                config['password']
            )
            
            if sensor.verifyPassword():
                print("✅ ¡Contraseña verificada!")
                print(f"   📊 Capacidad: {sensor.getStorageCapacity()}")
                print(f"   🔒 Seguridad: {sensor.getSecurityLevel()}")
                return True
            else:
                print("❌ Contraseña incorrecta")
                
        except Exception as e:
            print(f"❌ Error: {str(e)[:50]}...")
    
    return False

def test_sensor_simulado():
    """Probar con datos simulados"""
    print("🔍 Probando con datos simulados...")
    
    import random
    import base64
    
    # Simular captura de huella
    template_list = [random.randint(0, 255) for _ in range(512)]
    b64_preview = base64.b64encode(bytes(template_list)).decode("ascii")
    
    print(f"✅ Datos simulados generados:")
    print(f"   - Tamaño del template: {len(template_list)} bytes")
    print(f"   - Tamaño base64: {len(b64_preview)} caracteres")
    print(f"   - Calidad simulada: 85%")
    
    return True

if __name__ == "__main__":
    print("=" * 70)
    print("🧪 PRUEBA AVANZADA DEL SENSOR DE HUELLAS DACTILARES")
    print("=" * 70)
    
    # 1. Probar diferentes baudios
    test_diferentes_baudios()
    
    # 2. Probar comunicación manual
    test_protocolo_manual()
    
    # 3. Probar pyfingerprint con diferentes configuraciones
    if test_pyfingerprint_diferentes_configs():
        print("\n🎉 ¡Sensor encontrado y configurado correctamente!")
    else:
        print("\n⚠️ No se pudo conectar al sensor real")
        print("💡 Usando modo simulado para la aplicación")
        
        # 4. Probar modo simulado
        test_sensor_simulado()
    
    print("\n" + "=" * 70)
    print("✅ Pruebas completadas")
    print("=" * 70)

