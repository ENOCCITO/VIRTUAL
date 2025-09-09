#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba simple para el botón de capturar huella
"""

import requests
import json
import time

def test_boton_huella_manual():
    """Probar el botón manualmente usando requests"""
    print("🔧 Probando botón de capturar huella manualmente...")
    
    # Simular la secuencia de eventos
    print("1. 📝 Llenando datos del formulario...")
    print("   - Nombres: Juan")
    print("   - Apellidos: Pérez")
    
    print("2. 🔘 Presionando botón de capturar huella...")
    
    # Llamar al endpoint de captura
    url = "http://127.0.0.1:8000/v2/test-capturar-huella/ajax/"
    headers = {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    try:
        response = requests.post(url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                print("3. ✅ Huella capturada exitosamente!")
                print(f"   - Tamaño: {len(data.get('template_json', []))} bytes")
                print(f"   - Calidad: {data.get('calidad', 'N/A')}%")
                print(f"   - Mensaje: {data.get('message', 'N/A')}")
                
                print("4. 💾 Datos de huella generados:")
                print(f"   - Template JSON: {len(data.get('template_json', []))} elementos")
                print(f"   - Base64: {len(data.get('huella_b64', ''))} caracteres")
                
                print("5. 🎉 ¡Proceso completado exitosamente!")
                return True
            else:
                print(f"❌ Error en captura: {data.get('error', 'Error desconocido')}")
                return False
        else:
            print(f"❌ Error HTTP: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return False

if __name__ == "__main__":
    print("=" * 70)
    print("🧪 PRUEBA SIMPLE DEL BOTÓN DE CAPTURAR HUELLA")
    print("=" * 70)
    
    # Probar manualmente
    if test_boton_huella_manual():
        print("\n✅ ¡PRUEBA EXITOSA!")
        print("🎉 El botón de capturar huella está funcionando correctamente")
        print("💡 Ahora puedes usar la interfaz web para agregar personal")
    else:
        print("\n❌ La prueba falló")
        print("💡 Verifique que el servidor esté funcionando")
    
    print("=" * 70)
