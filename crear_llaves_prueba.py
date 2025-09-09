#!/usr/bin/env python
"""
Script para crear llaves de prueba en la base de datos
"""
import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings')
django.setup()

from aplicacion_llaves.models_v2 import Llaves, Ambientes

def crear_llaves_prueba():
    """Crear llaves de prueba en la base de datos"""
    
    # Verificar si ya existen llaves
    if Llaves.objects.exists():
        print("Ya existen llaves en la base de datos.")
        return
    
    # Crear un ambiente temporal para las llaves no asignadas
    ambiente_temp, created = Ambientes.objects.get_or_create(
        nombre='ALMACEN_LLAVES',
        defaults={
            'descripcion': 'Almacén temporal para llaves no asignadas',
            'tipo_ambiente': 'ALMACEN',
            'estado': 'ACTIVO',
            'activo': True
        }
    )
    
    if created:
        print(f"✅ Ambiente temporal creado: {ambiente_temp.nombre}")
    
    # Crear llaves de prueba
    llaves_creadas = 0
    
    # Módulo 1 - 25 llaves
    for i in range(1, 26):
        codigo = f"LLAVE-M1-L{i:02d}"
        Llaves.objects.create(
            ambiente=ambiente_temp,
            codigo_llave=codigo,
            tipo_llave='NORMAL',
            numero_tambor=1,
            numero_slot=i,
            estado='DISPONIBLE',
            activo=True
        )
        llaves_creadas += 1
    
    # Módulo 2 - 25 llaves
    for i in range(1, 26):
        codigo = f"LLAVE-M2-L{i:02d}"
        Llaves.objects.create(
            ambiente=ambiente_temp,
            codigo_llave=codigo,
            tipo_llave='NORMAL',
            numero_tambor=2,
            numero_slot=i,
            estado='DISPONIBLE',
            activo=True
        )
        llaves_creadas += 1
    
    # Módulo 3 - 25 llaves
    for i in range(1, 26):
        codigo = f"LLAVE-M3-L{i:02d}"
        Llaves.objects.create(
            ambiente=ambiente_temp,
            codigo_llave=codigo,
            tipo_llave='NORMAL',
            numero_tambor=3,
            numero_slot=i,
            estado='DISPONIBLE',
            activo=True
        )
        llaves_creadas += 1
    
    # Módulo 4 - 25 llaves
    for i in range(1, 26):
        codigo = f"LLAVE-M4-L{i:02d}"
        Llaves.objects.create(
            ambiente=ambiente_temp,
            codigo_llave=codigo,
            tipo_llave='NORMAL',
            numero_tambor=4,
            numero_slot=i,
            estado='DISPONIBLE',
            activo=True
        )
        llaves_creadas += 1
    
    print(f"✅ Se crearon {llaves_creadas} llaves de prueba exitosamente.")
    print("📋 Distribución:")
    print("   - Módulo 1: 25 llaves (LLAVE-M1-L01 a LLAVE-M1-L25)")
    print("   - Módulo 2: 25 llaves (LLAVE-M2-L01 a LLAVE-M2-L25)")
    print("   - Módulo 3: 25 llaves (LLAVE-M3-L01 a LLAVE-M3-L25)")
    print("   - Módulo 4: 25 llaves (LLAVE-M4-L01 a LLAVE-M4-L25)")
    print(f"🏢 Ambiente temporal: {ambiente_temp.nombre}")

if __name__ == '__main__':
    crear_llaves_prueba()
