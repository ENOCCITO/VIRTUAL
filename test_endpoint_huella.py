#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para probar el endpoint de captura de huella
"""

import requests
import json
import time

def test_endpoint_huella():
    """Probar el endpoint de captura de huella"""
    print("🧪 Probando endpoint de captura de huella...")
    
    # URL del endpoint de prueba
    url = "http://127.0.0.1:8000/v2/test-capturar-huella/ajax/"
    
    # Headers
    headers = {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    try:
        print(f"📡 Enviando petición POST a {url}")
        
        # Hacer la petición
        response = requests.post(url, headers=headers, timeout=30)
        
        print(f"📊 Respuesta recibida:")
        print(f"   - Status Code: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"   - Datos JSON: {json.dumps(data, indent=2)}")
                
                if data.get('ok'):
                    print("✅ ¡Captura de huella exitosa!")
                    print(f"   - Tamaño del template: {len(data.get('template_json', []))} bytes")
                    print(f"   - Calidad: {data.get('calidad', 'N/A')}%")
                    print(f"   - Mensaje: {data.get('message', 'N/A')}")
                    return True
                else:
                    print(f"❌ Error en captura: {data.get('error', 'Error desconocido')}")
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
    print("🧪 PRUEBA DEL ENDPOINT DE CAPTURA DE HUELLA")
    print("=" * 60)
    
    # Verificar servidor
    if not test_servidor():
        print("\n❌ El servidor Django no está funcionando")
        print("💡 Ejecute: python manage.py runserver")
        exit(1)
    
    print()
    
    # Probar endpoint
    if test_endpoint_huella():
        print("\n🎉 ¡Prueba del endpoint exitosa!")
        print("✅ El botón de capturar huella debería funcionar correctamente")
    else:
        print("\n❌ La prueba del endpoint falló")
        print("💡 Verifique que el servidor esté funcionando correctamente")
    
    print("=" * 60)
