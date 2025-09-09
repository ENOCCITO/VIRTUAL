#!/usr/bin/env python
"""
Script para corregir los tipos de personal en la base de datos
Elimina el tipo 'TÉCNICO' y agrega el tipo 'ADMINISTRADOR'
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings_v2')
django.setup()

from django.db import transaction
from aplicacion_llaves.models_v2 import TiposPersonal
from django.db.models import Q

def corregir_tipos_personal():
    """Corregir los tipos de personal en la base de datos"""
    print("🔄 Corrigiendo tipos de personal...")
    
    try:
        with transaction.atomic():
            # 1. Eliminar el tipo 'TÉCNICO' si existe
            tipo_tecnico = TiposPersonal.objects.filter(nombre='TÉCNICO').first()
            if tipo_tecnico:
                print(f"  🗑️  Eliminando tipo: {tipo_tecnico.nombre}")
                tipo_tecnico.delete()
            else:
                print("  ℹ️  Tipo 'TÉCNICO' no encontrado")
            
            # 2. Crear el tipo 'ADMINISTRADOR' si no existe
            tipo_admin, created = TiposPersonal.objects.get_or_create(
                nombre='ADMINISTRADOR',
                defaults={
                    'descripcion': 'Personal administrador con acceso completo al sistema',
                    'max_llaves_por_dia': 5,
                    'permisos_especiales': True,
                    'activo': True
                }
            )
            
            if created:
                print(f"  ✅ Creado tipo: {tipo_admin.nombre}")
            else:
                print(f"  ⚠️  Tipo ya existe: {tipo_admin.nombre}")
                # Actualizar descripción y permisos si ya existe
                tipo_admin.descripcion = 'Personal administrador con acceso completo al sistema'
                tipo_admin.max_llaves_por_dia = 5
                tipo_admin.permisos_especiales = True
                tipo_admin.save()
                print(f"  🔄 Actualizado tipo: {tipo_admin.nombre}")
            
            # 3. Verificar que todos los tipos estén activos
            tipos_activos = TiposPersonal.objects.filter(activo=True)
            print(f"\n📊 Tipos de personal activos:")
            for tipo in tipos_activos.order_by('nombre'):
                print(f"  • {tipo.nombre} - {tipo.descripcion}")
                print(f"    Máx llaves/día: {tipo.max_llaves_por_dia}, Permisos especiales: {'Sí' if tipo.permisos_especiales else 'No'}")
            
            print(f"\n✅ Corrección completada exitosamente!")
            return True
            
    except Exception as e:
        print(f"❌ Error al corregir tipos de personal: {str(e)}")
        return False

def verificar_tipos_personal():
    """Verificar el estado actual de los tipos de personal"""
    print("\n🔍 Verificando estado actual de tipos de personal...")
    
    tipos = TiposPersonal.objects.all().order_by('nombre')
    
    if not tipos.exists():
        print("  ❌ No hay tipos de personal en la base de datos")
        return
    
    print(f"  📊 Total tipos encontrados: {tipos.count()}")
    
    for tipo in tipos:
        estado = "✅ ACTIVO" if tipo.activo else "❌ INACTIVO"
        print(f"  {estado} - {tipo.nombre}")
        print(f"    Descripción: {tipo.descripcion}")
        print(f"    Máx llaves/día: {tipo.max_llaves_por_dia}")
        print(f"    Permisos especiales: {'Sí' if tipo.permisos_especiales else 'No'}")
        print(f"    Creado: {tipo.created_at}")
        print()

if __name__ == '__main__':
    print("🚀 Iniciando corrección de tipos de personal...")
    print("=" * 50)
    
    # Verificar estado actual
    verificar_tipos_personal()
    
    # Preguntar si continuar
    respuesta = input("\n¿Desea continuar con la corrección? (s/n): ").lower().strip()
    
    if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
        print("\n" + "=" * 50)
        if corregir_tipos_personal():
            print("\n" + "=" * 50)
            verificar_tipos_personal()
        else:
            print("\n❌ La corrección falló. Revise los errores.")
    else:
        print("\n❌ Operación cancelada por el usuario.")
