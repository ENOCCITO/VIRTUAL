#!/usr/bin/env python
"""
Script para hacer backup de las llaves existentes antes de recrear el sistema.
Guarda toda la información en archivos JSON para poder restaurar si es necesario.
"""

import os
import django
import json
from datetime import datetime

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings_v2')
django.setup()

from aplicacion_llaves.models_v2 import Llaves, Ambientes, AsignacionesLlaves
from django.core.serializers import serialize
from django.db.models import Q

def crear_directorio_backup():
    """
    Crea el directorio de backup si no existe
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    directorio_backup = f"backup_llaves_{timestamp}"
    
    if not os.path.exists(directorio_backup):
        os.makedirs(directorio_backup)
        print(f"📁 Directorio de backup creado: {directorio_backup}")
    
    return directorio_backup

def backup_llaves(directorio_backup):
    """
    Hace backup de todas las llaves
    """
    print("🔑 Haciendo backup de llaves...")
    
    try:
        # Obtener todas las llaves
        llaves = Llaves.objects.all()
        total_llaves = llaves.count()
        
        if total_llaves == 0:
            print("   ⚠️  No hay llaves para hacer backup")
            return True
        
        # Serializar llaves
        llaves_data = serialize('json', llaves)
        
        # Guardar en archivo
        archivo_llaves = os.path.join(directorio_backup, "llaves_backup.json")
        with open(archivo_llaves, 'w', encoding='utf-8') as f:
            f.write(llaves_data)
        
        print(f"   ✓ Backup de {total_llaves} llaves guardado en: {archivo_llaves}")
        
        # Crear resumen en formato legible
        resumen_llaves = []
        for llave in llaves:
            resumen_llaves.append({
                'id': llave.id,
                'codigo_llave': llave.codigo_llave,
                'tipo_llave': llave.tipo_llave,
                'modulo': llave.modulo,
                'posicion_circular': llave.posicion_circular,
                'angulo_grados': str(llave.angulo_grados) if llave.angulo_grados else None,
                'estado': llave.estado,
                'ambiente_id': llave.ambiente.id if llave.ambiente else None,
                'ambiente_nombre': llave.ambiente.nombre if llave.ambiente else None,
                'activo': llave.activo,
                'created_at': llave.created_at.isoformat() if llave.created_at else None,
                'updated_at': llave.updated_at.isoformat() if llave.updated_at else None
            })
        
        archivo_resumen = os.path.join(directorio_backup, "llaves_resumen.json")
        with open(archivo_resumen, 'w', encoding='utf-8') as f:
            json.dump(resumen_llaves, f, indent=2, ensure_ascii=False)
        
        print(f"   ✓ Resumen de llaves guardado en: {archivo_resumen}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error haciendo backup de llaves: {str(e)}")
        return False

def backup_asignaciones(directorio_backup):
    """
    Hace backup de todas las asignaciones de llaves
    """
    print("🔐 Haciendo backup de asignaciones...")
    
    try:
        # Obtener todas las asignaciones
        asignaciones = AsignacionesLlaves.objects.all()
        total_asignaciones = asignaciones.count()
        
        if total_asignaciones == 0:
            print("   ⚠️  No hay asignaciones para hacer backup")
            return True
        
        # Serializar asignaciones
        asignaciones_data = serialize('json', asignaciones)
        
        # Guardar en archivo
        archivo_asignaciones = os.path.join(directorio_backup, "asignaciones_backup.json")
        with open(archivo_asignaciones, 'w', encoding='utf-8') as f:
            f.write(asignaciones_data)
        
        print(f"   ✓ Backup de {total_asignaciones} asignaciones guardado en: {archivo_asignaciones}")
        
        # Crear resumen en formato legible
        resumen_asignaciones = []
        for asignacion in asignaciones:
            resumen_asignaciones.append({
                'id': asignacion.id,
                'llave_id': asignacion.llave.id if asignacion.llave else None,
                'llave_codigo': asignacion.llave.codigo_llave if asignacion.llave else None,
                'personal_id': asignacion.personal.id if asignacion.personal else None,
                'personal_nombre': asignacion.personal.nombre_completo if asignacion.personal else None,
                'programacion_id': asignacion.programacion.id if asignacion.programacion else None,
                'estado': asignacion.estado,
                'asignada_en': asignacion.asignada_en.isoformat() if asignacion.asignada_en else None,
                'devuelta_en': asignacion.devuelta_en.isoformat() if asignacion.devuelta_en else None,
                'notas': asignacion.notas,
                'created_at': asignacion.created_at.isoformat() if asignacion.created_at else None,
                'updated_at': asignacion.updated_at.isoformat() if asignacion.updated_at else None
            })
        
        archivo_resumen = os.path.join(directorio_backup, "asignaciones_resumen.json")
        with open(archivo_resumen, 'w', encoding='utf-8') as f:
            json.dump(resumen_asignaciones, f, indent=2, ensure_ascii=False)
        
        print(f"   ✓ Resumen de asignaciones guardado en: {archivo_resumen}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error haciendo backup de asignaciones: {str(e)}")
        return False

def backup_ambientes(directorio_backup):
    """
    Hace backup de ambientes que tienen llaves asignadas
    """
    print("🏢 Haciendo backup de ambientes con llaves...")
    
    try:
        # Obtener ambientes que tienen llaves
        ambientes_con_llaves = Ambientes.objects.filter(
            llaves__isnull=False
        ).distinct()
        
        total_ambientes = ambientes_con_llaves.count()
        
        if total_ambientes == 0:
            print("   ⚠️  No hay ambientes con llaves para hacer backup")
            return True
        
        # Crear resumen en formato legible
        resumen_ambientes = []
        for ambiente in ambientes_con_llaves:
            llaves_ambiente = ambiente.llaves.all()
            resumen_ambientes.append({
                'id': ambiente.id,
                'nombre': ambiente.nombre,
                'descripcion': ambiente.descripcion,
                'tipo_ambiente': ambiente.tipo_ambiente,
                'estado': ambiente.estado,
                'activo': ambiente.activo,
                'llaves_asignadas': [
                    {
                        'id': llave.id,
                        'codigo_llave': llave.codigo_llave,
                        'tipo_llave': llave.tipo_llave,
                        'estado': llave.estado
                    }
                    for llave in llaves_ambiente
                ],
                'total_llaves': llaves_ambiente.count(),
                'created_at': ambiente.created_at.isoformat() if ambiente.created_at else None,
                'updated_at': ambiente.updated_at.isoformat() if ambiente.updated_at else None
            })
        
        archivo_resumen = os.path.join(directorio_backup, "ambientes_con_llaves_resumen.json")
        with open(archivo_resumen, 'w', encoding='utf-8') as f:
            json.dump(resumen_ambientes, f, indent=2, ensure_ascii=False)
        
        print(f"   ✓ Resumen de {total_ambientes} ambientes guardado en: {archivo_resumen}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error haciendo backup de ambientes: {str(e)}")
        return False

def crear_archivo_info(directorio_backup):
    """
    Crea un archivo de información del backup
    """
    print("📋 Creando archivo de información...")
    
    try:
        info_backup = {
            'fecha_backup': datetime.now().isoformat(),
            'descripcion': 'Backup del sistema de llaves antes de recreación',
            'total_llaves': Llaves.objects.count(),
            'total_asignaciones': AsignacionesLlaves.objects.count(),
            'ambientes_con_llaves': Ambientes.objects.filter(llaves__isnull=False).distinct().count(),
            'notas': [
                'Este backup se creó antes de recrear el sistema de llaves',
                'Contiene todas las llaves, asignaciones y ambientes relacionados',
                'Para restaurar, usa los archivos JSON correspondientes',
                'Se recomienda hacer backup de la base de datos completa también'
            ]
        }
        
        archivo_info = os.path.join(directorio_backup, "info_backup.json")
        with open(archivo_info, 'w', encoding='utf-8') as f:
            json.dump(info_backup, f, indent=2, ensure_ascii=False)
        
        print(f"   ✓ Archivo de información guardado en: {archivo_info}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error creando archivo de información: {str(e)}")
        return False

def hacer_backup_completo():
    """
    Hace backup completo del sistema de llaves
    """
    print("💾 INICIANDO BACKUP COMPLETO DEL SISTEMA DE LLAVES")
    print("=" * 60)
    
    try:
        # 1. Crear directorio de backup
        directorio_backup = crear_directorio_backup()
        
        # 2. Backup de llaves
        if not backup_llaves(directorio_backup):
            raise Exception("Error en backup de llaves")
        
        # 3. Backup de asignaciones
        if not backup_asignaciones(directorio_backup):
            raise Exception("Error en backup de asignaciones")
        
        # 4. Backup de ambientes
        if not backup_ambientes(directorio_backup):
            raise Exception("Error en backup de ambientes")
        
        # 5. Crear archivo de información
        if not crear_archivo_info(directorio_backup):
            raise Exception("Error creando archivo de información")
        
        print("\n" + "=" * 60)
        print("✅ BACKUP COMPLETADO EXITOSAMENTE!")
        print(f"📁 Directorio de backup: {directorio_backup}")
        print(f"📊 Archivos creados:")
        print(f"   • llaves_backup.json - Backup completo de llaves")
        print(f"   • llaves_resumen.json - Resumen legible de llaves")
        print(f"   • asignaciones_backup.json - Backup de asignaciones")
        print(f"   • asignaciones_resumen.json - Resumen de asignaciones")
        print(f"   • ambientes_con_llaves_resumen.json - Resumen de ambientes")
        print(f"   • info_backup.json - Información del backup")
        
        print(f"\n💡 Ahora puedes proceder con la recreación del sistema de llaves.")
        print(f"   Ejecuta: python recrear_sistema_llaves.py")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error en el backup: {str(e)}")
        return False

if __name__ == "__main__":
    print("🔒 SISTEMA DE BACKUP DE LLAVES")
    print("=" * 60)
    print("Este script hará backup de todas las llaves existentes antes de recrear el sistema.")
    print("¿Quieres proceder con el backup? (s/N): ", end="")
    
    respuesta = input().strip().lower()
    if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
        print("❌ Backup cancelado por el usuario.")
        exit(0)
    
    # Hacer backup
    if hacer_backup_completo():
        print("\n✅ Backup completado exitosamente!")
    else:
        print("\n❌ Error en el backup!")
        exit(1)
