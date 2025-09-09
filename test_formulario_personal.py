#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para probar el formulario de agregar personal
"""

import requests
import json
import time

def test_agregar_personal():
    """Probar el endpoint de agregar personal"""
    print("🧪 Probando agregar personal...")
    
    # URL del endpoint
    url = "http://127.0.0.1:8000/v2/agregar-personal/ajax/"
    
    # Datos de prueba
    datos_prueba = {
        'tipo_personal_id': '1',  # Asumiendo que existe un tipo con ID 1
        'documento_tipo': 'CC',
        'documento_numero': '12345678',
        'nombres': 'Juan',
        'apellidos': 'Pérez',
        'email': 'juan.perez@test.com',
        'telefono': '3001234567',
        'direccion': 'Calle 123 #45-67',
        'genero': 'M',
        'fecha_nacimiento': '1990-01-01',
        'fecha_contratacion': '2024-01-01'
    }
    
    # Headers
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    try:
        print(f"📡 Enviando datos a {url}")
        print(f"📝 Datos: {datos_prueba}")
        
        # Hacer la petición
        response = requests.post(url, data=datos_prueba, headers=headers, timeout=30)
        
        print(f"📊 Respuesta recibida:")
        print(f"   - Status Code: {response.status_code}")
        print(f"   - Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"   - Datos JSON: {json.dumps(data, indent=2)}")
                
                if data.get('success'):
                    print("✅ ¡Personal agregado exitosamente!")
                    print(f"   - ID: {data.get('personal_id', 'N/A')}")
                    print(f"   - Mensaje: {data.get('message', 'N/A')}")
                    return True
                else:
                    print(f"❌ Error en agregar personal: {data.get('message', 'Error desconocido')}")
                    return False
                    
            except json.JSONDecodeError:
                print(f"   - Respuesta no JSON: {response.text[:200]}...")
                return False
        else:
            print(f"❌ Error HTTP: {response.status_code}")
            print(f"   - Respuesta: {response.text[:200]}...")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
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
    print("=" * 60)
    print("🧪 PRUEBA DEL FORMULARIO DE AGREGAR PERSONAL")
    print("=" * 60)
    
    # Verificar servidor
    if not test_servidor():
        print("\n❌ El servidor Django no está funcionando")
        print("💡 Ejecute: python manage.py runserver")
        exit(1)
    
    print()
    
    # Probar agregar personal
    if test_agregar_personal():
        print("\n🎉 ¡Prueba del formulario exitosa!")
        print("✅ El formulario de agregar personal funciona correctamente")
    else:
        print("\n❌ La prueba del formulario falló")
        print("💡 Verifique que el servidor esté funcionando y que existan tipos de personal")
    
    print("=" * 60)
