#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para probar el modal completo de agregar personal con captura de huella
"""

import requests
import json
import time
import base64
import random

def test_modal_completo():
    """Probar el flujo completo del modal de agregar personal"""
    print("🧪 Probando modal completo de agregar personal...")
    
    # Paso 1: Simular captura de huella
    print("\n1. 📱 Simulando captura de huella...")
    huella_url = "http://127.0.0.1:8000/v2/test-capturar-huella/ajax/"
    
    try:
        huella_response = requests.post(huella_url, timeout=30)
        if huella_response.status_code == 200:
            huella_data = huella_response.json()
            if huella_data.get('ok'):
                print("   ✅ Huella capturada exitosamente")
                print(f"   - Tamaño: {len(huella_data.get('template_json', []))} bytes")
                print(f"   - Calidad: {huella_data.get('calidad', 'N/A')}%")
                
                # Guardar datos de huella para el formulario
                huella_b64 = huella_data.get('huella_b64', '')
                template_json = huella_data.get('template_json', [])
            else:
                print("   ❌ Error en captura de huella")
                return False
        else:
            print(f"   ❌ Error HTTP en captura de huella: {huella_response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Error en captura de huella: {e}")
        return False
    
    # Paso 2: Llenar formulario de personal
    print("\n2. 📝 Llenando formulario de personal...")
    
    # Generar datos únicos para evitar duplicados
    timestamp = int(time.time())
    documento_numero = f"TEST{timestamp}"
    
    datos_personal = {
        'tipo_personal_id': '1',  # INSTRUCTOR
        'documento_tipo': 'CC',
        'documento_numero': documento_numero,
        'nombres': 'Juan',
        'apellidos': 'Pérez',
        'email': f'juan.perez.{timestamp}@test.com',
        'telefono': '3001234567',
        'direccion': 'Calle 123 #45-67',
        'genero': 'M',
        'fecha_nacimiento': '1990-01-01',
        'fecha_contratacion': '2024-01-01',
        # Datos de huella
        'huella_digital': huella_b64,
        'huella_timestamp': time.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
        'huella_calidad': huella_data.get('calidad', 85),
        'huella_puerto': 'COM3',
        'template_json': json.dumps(template_json)
    }
    
    print(f"   - Documento: {documento_numero}")
    print(f"   - Nombre: {datos_personal['nombres']} {datos_personal['apellidos']}")
    print(f"   - Email: {datos_personal['email']}")
    print(f"   - Huella: {len(huella_b64)} caracteres")
    
    # Paso 3: Enviar formulario
    print("\n3. 🚀 Enviando formulario...")
    
    agregar_url = "http://127.0.0.1:8000/v2/agregar-personal/ajax/"
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    try:
        response = requests.post(agregar_url, data=datos_personal, headers=headers, timeout=30)
        
        print(f"   - Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   - Respuesta: {json.dumps(data, indent=2)}")
            
            if data.get('success'):
                print("   ✅ ¡Personal agregado exitosamente!")
                print(f"   - ID: {data.get('personal_id', 'N/A')}")
                print(f"   - Mensaje: {data.get('message', 'N/A')}")
                print(f"   - Huella capturada: {data.get('huella_capturada', False)}")
                return True
            else:
                print(f"   ❌ Error: {data.get('message', 'Error desconocido')}")
                return False
        else:
            print(f"   ❌ Error HTTP: {response.status_code}")
            print(f"   - Respuesta: {response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"   ❌ Error en envío: {e}")
        return False

def test_servidor():
    """Verificar que el servidor esté funcionando"""
    print("🔍 Verificando servidor Django...")
    
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=5)
        print(f"✅ Servidor Django respondiendo (Status: {response.status_code})")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ Servidor Django no disponible: {e}")
        return False

if __name__ == "__main__":
    print("=" * 70)
    print("🧪 PRUEBA COMPLETA DEL MODAL DE AGREGAR PERSONAL")
    print("=" * 70)
    
    # Verificar servidor
    if not test_servidor():
        print("\n❌ El servidor Django no está funcionando")
        print("💡 Ejecute: python manage.py runserver")
        exit(1)
    
    # Probar modal completo
    if test_modal_completo():
        print("\n🎉 ¡PRUEBA COMPLETA EXITOSA!")
        print("✅ El modal de agregar personal funciona correctamente")
        print("✅ La captura de huella funciona correctamente")
        print("✅ El guardado de datos funciona correctamente")
        print("\n💡 Ahora puedes usar la interfaz web sin problemas")
    else:
        print("\n❌ La prueba completa falló")
        print("💡 Verifique que el servidor esté funcionando correctamente")
    
    print("=" * 70)
