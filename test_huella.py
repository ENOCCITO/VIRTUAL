#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba para el sensor de huella digital
Prueba la comunicación con el puerto COM3
"""

import sys
import os
import time

# Agregar el directorio del proyecto al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from aplicacion_llaves.huella_utils import SensorHuella, capturar_huella_simulada

def test_sensor_huella():
    """
    Probar la comunicación con el sensor de huella
    """
    print("🔍 Probando sensor de huella digital...")
    print("=" * 50)
    
    # Probar conexión al sensor real
    print("1. Intentando conectar al sensor real en COM3...")
    sensor = SensorHuella(puerto='COM3')
    
    if sensor.conectar():
        print("✅ Conexión exitosa al sensor en COM3")
        
        # Probar inicialización
        print("2. Inicializando sensor...")
        if sensor.inicializar_sensor():
            print("✅ Sensor inicializado correctamente")
            
            # Probar captura de huella
            print("3. Capturando huella...")
            print("   Coloque su dedo en el sensor...")
            
            huella = sensor.capturar_huella()
            if huella:
                print("✅ Huella capturada exitosamente")
                print(f"   - Tamaño: {huella['tamaño']} bytes")
                print(f"   - Calidad: {huella['calidad']}%")
                print(f"   - Puerto: {huella['puerto']}")
                print(f"   - Timestamp: {time.ctime(huella['timestamp'])}")
            else:
                print("❌ No se pudo capturar la huella")
        else:
            print("❌ No se pudo inicializar el sensor")
        
        sensor.desconectar()
        print("✅ Sensor desconectado")
        
    else:
        print("❌ No se pudo conectar al sensor real")
        print("   Verificando puerto COM3...")
        
        # Listar puertos disponibles
        try:
            import serial.tools.list_ports
            puertos = list(serial.tools.list_ports.comports())
            
            if puertos:
                print("   Puertos disponibles:")
                for puerto in puertos:
                    print(f"   - {puerto.device}: {puerto.description}")
            else:
                print("   No se encontraron puertos COM")
        except ImportError:
            print("   No se pudo listar puertos (pyserial no disponible)")
    
    print("\n" + "=" * 50)
    
    # Probar simulación
    print("4. Probando captura simulada...")
    huella_simulada = capturar_huella_simulada()
    
    if huella_simulada:
        print("✅ Simulación exitosa")
        print(f"   - Tamaño: {huella_simulada['tamaño']} bytes")
        print(f"   - Calidad: {huella_simulada['calidad']}%")
        print(f"   - Puerto: {huella_simulada['puerto']}")
        print(f"   - Simulado: {huella_simulada['simulado']}")
    
    print("\n" + "=" * 50)
    print("🎯 Prueba completada")

def test_almacenamiento():
    """
    Probar el almacenamiento de huellas
    """
    print("\n🔍 Probando almacenamiento de huellas...")
    print("=" * 50)
    
    from aplicacion_llaves.huella_utils import procesar_huella_para_almacenamiento, decodificar_huella_desde_almacenamiento
    
    # Generar huella de prueba
    huella_original = capturar_huella_simulada()
    datos_originales = huella_original['datos']
    
    print(f"1. Huella original: {len(datos_originales)} bytes")
    
    # Codificar para almacenamiento
    huella_codificada = procesar_huella_para_almacenamiento(datos_originales)
    print(f"2. Huella codificada: {len(huella_codificada)} caracteres")
    
    # Decodificar desde almacenamiento
    datos_decodificados = decodificar_huella_desde_almacenamiento(huella_codificada)
    
    if datos_decodificados:
        print(f"3. Huella decodificada: {len(datos_decodificados)} bytes")
        
        # Verificar integridad
        if datos_originales == datos_decodificados:
            print("✅ Integridad de datos verificada")
        else:
            print("❌ Error en la integridad de datos")
    else:
        print("❌ Error al decodificar huella")
    
    print("🎯 Prueba de almacenamiento completada")

if __name__ == "__main__":
    print("🚀 Iniciando pruebas del sistema de huellas digitales")
    print("=" * 60)
    
    try:
        test_sensor_huella()
        test_almacenamiento()
        
        print("\n" + "=" * 60)
        print("🎉 Todas las pruebas completadas")
        
    except Exception as e:
        print(f"\n❌ Error durante las pruebas: {str(e)}")
        import traceback
        traceback.print_exc()
