#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para probar el botón de capturar huella en la interfaz web
"""

import requests
import json
import time

def test_captura_huella_web():
    """Probar el endpoint de captura de huella vía web"""
    print("🌐 Probando captura de huella vía web...")
    
    # URL del endpoint
    url = "http://127.0.0.1:8000/v2/capturar-huella-personal/ajax/"
    
    # Headers necesarios
    headers = {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'X-CSRFToken': 'test-token'  # Token de prueba
    }
    
    try:
        print(f"📡 Enviando petición POST a {url}")
        
        # Hacer la petición
        response = requests.post(url, headers=headers, timeout=30)
        
        print(f"📊 Respuesta recibida:")
        print(f"   - Status Code: {response.status_code}")
        print(f"   - Headers: {dict(response.headers)}")
        
        # Intentar parsear como JSON
        try:
            data = response.json()
            print(f"   - Datos JSON: {json.dumps(data, indent=2)}")
            
            if data.get('ok'):
                print("✅ Captura de huella exitosa")
                return True
            else:
                print(f"❌ Error en captura: {data.get('error', 'Error desconocido')}")
                return False
                
        except json.JSONDecodeError:
            print(f"   - Respuesta HTML: {response.text[:200]}...")
            print("❌ La respuesta no es JSON válido")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
        return False

def test_servidor_django():
    """Verificar que el servidor Django esté funcionando"""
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
    print("🧪 PRUEBA DEL BOTÓN DE HUELLA VÍA WEB")
    print("=" * 60)
    
    # Verificar servidor
    if not test_servidor_django():
        print("\n❌ El servidor Django no está funcionando")
        print("💡 Ejecute: python manage.py runserver")
        exit(1)
    
    print()
    
    # Probar captura de huella
    if test_captura_huella_web():
        print("\n🎉 ¡Prueba del botón de huella exitosa!")
        print("✅ El botón debería funcionar en la interfaz web")
    else:
        print("\n⚠️ La prueba falló, pero el modo simulado debería funcionar")
        print("💡 El botón mostrará datos simulados si el sensor real no está disponible")
    
    print("=" * 60)

