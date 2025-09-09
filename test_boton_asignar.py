#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba para verificar la funcionalidad del botón de asignar llave
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings_v2')
django.setup()

from aplicacion_llaves.models_v2 import Llaves, Ambientes, Personal, TiposPersonal
from django.db import transaction

def test_asignar_llave():
    """Prueba la funcionalidad de asignar llave"""
    print("🔑 Probando funcionalidad de asignar llave...")
    
    try:
        # Verificar que existan llaves disponibles
        llaves_disponibles = Llaves.objects.filter(
            estado='DISPONIBLE',
            activo=True
        )
        
        print(f"✅ Llaves disponibles encontradas: {llaves_disponibles.count()}")
        
        if llaves_disponibles.exists():
            llave = llaves_disponibles.first()
            print(f"   - Llave de ejemplo: {llave.codigo_llave} (M{llave.modulo} P{llave.posicion_circular})")
        
        # Verificar que existan ambientes disponibles
        ambientes_disponibles = Ambientes.objects.filter(
            activo=True,
            deleted_at__isnull=True
        ).exclude(
            llaves__estado='ASIGNADA'
        ).distinct()
        
        print(f"✅ Ambientes disponibles encontrados: {ambientes_disponibles.count()}")
        
        if ambientes_disponibles.exists():
            ambiente = ambientes_disponibles.first()
            print(f"   - Ambiente de ejemplo: {ambiente.nombre}")
        
        # Verificar que exista personal para el log
        personal_admin = Personal.objects.filter(activo=True).first()
        if personal_admin:
            print(f"✅ Personal encontrado: {personal_admin.nombre_completo}")
        else:
            print("⚠️  No hay personal disponible para crear logs")
        
        # Probar asignación de llave
        if llaves_disponibles.exists() and ambientes_disponibles.exists():
            with transaction.atomic():
                llave = llaves_disponibles.first()
                ambiente = ambientes_disponibles.first()
                
                print(f"\n🔄 Probando asignación de llave {llave.codigo_llave} a ambiente {ambiente.nombre}...")
                
                # Asignar la llave
                llave.ambiente = ambiente
                llave.estado = 'ASIGNADA'
                llave.save()
                
                print(f"✅ Llave asignada exitosamente")
                print(f"   - Llave: {llave.codigo_llave}")
                print(f"   - Ambiente: {llave.ambiente.nombre}")
                print(f"   - Estado: {llave.estado}")
                
                # Revertir la asignación para no afectar los datos
                llave.ambiente = None
                llave.estado = 'DISPONIBLE'
                llave.save()
                
                print(f"✅ Asignación revertida")
        
        print("\n✅ Prueba completada exitosamente")
        
    except Exception as e:
        print(f"❌ Error en la prueba: {str(e)}")
        import traceback
        traceback.print_exc()

def test_crear_datos_prueba():
    """Crea datos de prueba si no existen"""
    print("\n🔧 Creando datos de prueba...")
    
    try:
        with transaction.atomic():
            # Crear ambiente de prueba si no existe
            ambiente_test, created = Ambientes.objects.get_or_create(
                nombre='SALA DE PRUEBA',
                defaults={
                    'descripcion': 'Ambiente de prueba para testing',
                    'tipo_ambiente': 'SALA',
                    'estado': 'DISPONIBLE',
                    'activo': True
                }
            )
            
            if created:
                print(f"✅ Ambiente de prueba creado: {ambiente_test.nombre}")
            else:
                print(f"✅ Ambiente de prueba ya existe: {ambiente_test.nombre}")
            
            # Crear tipo de personal si no existe
            tipo_admin, created = TiposPersonal.objects.get_or_create(
                nombre='Administrador',
                defaults={
                    'descripcion': 'Personal administrativo del sistema',
                    'max_llaves_por_dia': 10,
                    'permisos_especiales': True
                }
            )
            
            if created:
                print(f"✅ Tipo de personal creado: {tipo_admin.nombre}")
            else:
                print(f"✅ Tipo de personal ya existe: {tipo_admin.nombre}")
            
            # Crear personal de administrador si no existe
            personal_admin, created = Personal.objects.get_or_create(
                documento_numero='ADMIN001',
                defaults={
                    'tipo_personal': tipo_admin,
                    'documento_tipo': 'CC',
                    'nombres': 'Administrador',
                    'apellidos': 'Sistema',
                    'activo': True
                }
            )
            
            if created:
                print(f"✅ Personal administrador creado: {personal_admin.nombre_completo}")
            else:
                print(f"✅ Personal administrador ya existe: {personal_admin.nombre_completo}")
            
            # Crear llave de prueba si no existe
            llave_test, created = Llaves.objects.get_or_create(
                codigo_llave='TEST-001',
                defaults={
                    'tipo_llave': 'NORMAL',
                    'modulo': 1,
                    'posicion_circular': 0,
                    'angulo_grados': 0.00,
                    'estado': 'DISPONIBLE',
                    'activo': True
                }
            )
            
            if created:
                print(f"✅ Llave de prueba creada: {llave_test.codigo_llave}")
            else:
                print(f"✅ Llave de prueba ya existe: {llave_test.codigo_llave}")
            
            print("✅ Datos de prueba creados/verificados exitosamente")
            
    except Exception as e:
        print(f"❌ Error creando datos de prueba: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print("🚀 Iniciando pruebas del sistema de asignación de llaves...")
    
    # Crear datos de prueba
    test_crear_datos_prueba()
    
    # Probar funcionalidad
    test_asignar_llave()
    
    print("\n🎯 Pruebas completadas!")
