#!/usr/bin/env python
"""
Script de migración del Sistema de Llaves V1 a V2
Migra datos de la base de datos 'sicefa' a 'sistema_llaves_v2'
"""

import os
import sys
import django
from datetime import datetime

# Configurar Django con la nueva configuración
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings_v2')
django.setup()

from django.db import connections
from aplicacion_llaves.models import People, Environments, EnvironmentKeys, Personnel, Schedules
from aplicacion_llaves.models_v2 import (
    Personal, Ambientes, Llaves, Programaciones, AsignacionesLlaves,
    TiposPersonal, LogsAcceso, Administradores
)


def migrar_tipos_personal():
    """Migrar tipos de personal predefinidos"""
    print("🔄 Migrando tipos de personal...")
    
    tipos_creados = []
    
    # Crear tipos de personal según los requerimientos
    tipos_data = [
        {
            'nombre': 'ADMINISTRADOR',
            'descripcion': 'Personal administrador con acceso completo al sistema',
            'max_llaves_por_dia': 5,
            'permisos_especiales': True
        },
        {
            'nombre': 'INSTRUCTOR',
            'descripcion': 'Personal instructor con acceso limitado a llaves',
            'max_llaves_por_dia': 1,
            'permisos_especiales': False
        },
        {
            'nombre': 'LIMPIEZA',
            'descripcion': 'Personal de aseo con permisos especiales',
            'max_llaves_por_dia': 0,
            'permisos_especiales': True
        },
        {
            'nombre': 'SEGURIDAD',
            'descripcion': 'Personal de seguridad con permisos especiales',
            'max_llaves_por_dia': 0,
            'permisos_especiales': True
        },
        {
            'nombre': 'ADMINISTRATIVO',
            'descripcion': 'Personal administrativo con acceso estándar',
            'max_llaves_por_dia': 2,
            'permisos_especiales': False
        }
    ]
    
    for tipo_data in tipos_data:
        tipo, created = TiposPersonal.objects.get_or_create(
            nombre=tipo_data['nombre'],
            defaults=tipo_data
        )
        if created:
            tipos_creados.append(tipo.nombre)
            print(f"  ✅ Creado tipo: {tipo.nombre}")
        else:
            print(f"  ⚠️  Tipo ya existe: {tipo.nombre}")
    
    print(f"📊 Total tipos creados: {len(tipos_creados)}")
    return tipos_creados


def migrar_personal():
    """Migrar personal de la tabla people a la nueva estructura"""
    print("\n🔄 Migrando personal...")
    
    # Obtener tipo de personal por defecto (INSTRUCTOR)
    tipo_instructor = TiposPersonal.objects.get(nombre='INSTRUCTOR')
    
    # Conectar a la base de datos antigua
    with connections['default'].cursor() as cursor:
        cursor.execute("USE sicefa")
        
        # Obtener personal de la tabla people
        cursor.execute("""
            SELECT id, document_type, document_number, first_name, first_last_name, 
                   second_last_name, personal_email, telephone1, address, 
                   date_of_birth, gender, biometric_code, created_at
            FROM people 
            WHERE deleted_at IS NULL
            ORDER BY id
        """)
        
        people_data = cursor.fetchall()
    
    personal_migrado = 0
    personal_errores = 0
    
    for person_data in people_data:
        try:
            # Mapear datos
            person_id, doc_type, doc_number, first_name, first_last, second_last, \
            email, phone, address, birth_date, gender, biometric, created_at = person_data
            
            # Determinar tipo de personal basado en el email o nombre
            tipo_personal = tipo_instructor  # Por defecto
            if email:
                email_lower = email.lower()
                if 'limpieza' in email_lower or 'aseo' in email_lower:
                    tipo_personal = TiposPersonal.objects.get(nombre='LIMPIEZA')
                elif 'seguridad' in email_lower:
                    tipo_personal = TiposPersonal.objects.get(nombre='SEGURIDAD')
                elif 'admin' in email_lower or 'administrativo' in email_lower:
                    tipo_personal = TiposPersonal.objects.get(nombre='ADMINISTRATIVO')
                elif 'tecnico' in email_lower or 'técnico' in email_lower:
                    tipo_personal = TiposPersonal.objects.get(nombre='TÉCNICO')
            
            # Crear personal en la nueva estructura
            personal, created = Personal.objects.get_or_create(
                documento_numero=str(doc_number),
                defaults={
                    'tipo_personal': tipo_personal,
                    'documento_tipo': doc_type or 'CC',
                    'nombres': first_name or '',
                    'apellidos': f"{first_last or ''} {second_last or ''}".strip(),
                    'email': email,
                    'telefono': str(phone) if phone else None,
                    'direccion': address,
                    'fecha_nacimiento': birth_date,
                    'genero': gender,
                    'huella_digital': biometric.encode('utf-8') if biometric else None,
                    'fecha_registro_huella': created_at if biometric else None,
                    'activo': True,
                    'created_at': created_at or datetime.now(),
                }
            )
            
            if created:
                personal_migrado += 1
                print(f"  ✅ Migrado: {personal.nombres} {personal.apellidos}")
            else:
                print(f"  ⚠️  Ya existe: {personal.nombres} {personal.apellidos}")
                
        except Exception as e:
            personal_errores += 1
            print(f"  ❌ Error migrando personal ID {person_data[0]}: {str(e)}")
    
    print(f"📊 Personal migrado: {personal_migrado}, Errores: {personal_errores}")
    return personal_migrado


def migrar_ambientes():
    """Migrar ambientes de la tabla environments"""
    print("\n🔄 Migrando ambientes...")
    
    # Conectar a la base de datos antigua
    with connections['default'].cursor() as cursor:
        cursor.execute("USE sicefa")
        
        # Obtener ambientes
        cursor.execute("""
            SELECT id, name, description, type_environment, status, 
                   created_at, updated_at
            FROM environments 
            WHERE deleted_at IS NULL
            ORDER BY id
        """)
        
        environments_data = cursor.fetchall()
    
    ambientes_migrados = 0
    ambientes_errores = 0
    
    for env_data in environments_data:
        try:
            env_id, name, description, env_type, status, created_at, updated_at = env_data
            
            # Mapear estado
            estado_mapping = {
                'Disponible': 'DISPONIBLE',
                'Ocupado': 'OCUPADO',
                'Mantenimiento': 'MANTENIMIENTO',
                'Inactivo': 'INACTIVO'
            }
            nuevo_estado = estado_mapping.get(status, 'DISPONIBLE')
            
            # Crear ambiente
            ambiente, created = Ambientes.objects.get_or_create(
                nombre=name,
                defaults={
                    'descripcion': description,
                    'tipo_ambiente': env_type,
                    'estado': nuevo_estado,
                    'activo': True,
                    'created_at': created_at or datetime.now(),
                    'updated_at': updated_at or datetime.now(),
                }
            )
            
            if created:
                ambientes_migrados += 1
                print(f"  ✅ Migrado: {ambiente.nombre}")
            else:
                print(f"  ⚠️  Ya existe: {ambiente.nombre}")
                
        except Exception as e:
            ambientes_errores += 1
            print(f"  ❌ Error migrando ambiente ID {env_data[0]}: {str(e)}")
    
    print(f"📊 Ambientes migrados: {ambientes_migrados}, Errores: {ambientes_errores}")
    return ambientes_migrados


def migrar_llaves():
    """Migrar llaves de la tabla environment_keys"""
    print("\n🔄 Migrando llaves...")
    
    # Conectar a la base de datos antigua
    with connections['default'].cursor() as cursor:
        cursor.execute("USE sicefa")
        
        # Obtener llaves con información del ambiente
        cursor.execute("""
            SELECT ek.id, ek.environment_id, e.name as ambiente_nombre,
                   ek.key_code, ek.key_type, ek.is_available, ek.description,
                   ek.created_at, ek.updated_at
            FROM environment_keys ek
            JOIN environments e ON ek.environment_id = e.id
            WHERE e.deleted_at IS NULL
            ORDER BY ek.id
        """)
        
        keys_data = cursor.fetchall()
    
    llaves_migradas = 0
    llaves_errores = 0
    
    for key_data in keys_data:
        try:
            key_id, env_id, env_name, key_code, key_type, is_available, \
            description, created_at, updated_at = key_data
            
            # Buscar el ambiente correspondiente
            try:
                ambiente = Ambientes.objects.get(nombre=env_name)
            except Ambientes.DoesNotExist:
                print(f"  ⚠️  Ambiente no encontrado: {env_name}, saltando llave {key_code}")
                continue
            
            # Mapear tipo de llave
            tipo_llave_mapping = {
                'MASTER': 'MAESTRA',
                'NORMAL': 'NORMAL',
                'EMERGENCY': 'EMERGENCIA'
            }
            nuevo_tipo = tipo_llave_mapping.get(key_type, 'NORMAL')
            
            # Mapear estado
            estado = 'DISPONIBLE' if is_available else 'ASIGNADA'
            
            # Crear llave
            llave, created = Llaves.objects.get_or_create(
                codigo_llave=key_code,
                defaults={
                    'ambiente': ambiente,
                    'tipo_llave': nuevo_tipo,
                    'descripcion': description,
                    'estado': estado,
                    'activo': True,
                    'created_at': created_at or datetime.now(),
                    'updated_at': updated_at or datetime.now(),
                }
            )
            
            if created:
                llaves_migradas += 1
                print(f"  ✅ Migrada: {llave.codigo_llave} - {ambiente.nombre}")
            else:
                print(f"  ⚠️  Ya existe: {llave.codigo_llave}")
                
        except Exception as e:
            llaves_errores += 1
            print(f"  ❌ Error migrando llave ID {key_data[0]}: {str(e)}")
    
    print(f"📊 Llaves migradas: {llaves_migradas}, Errores: {llaves_errores}")
    return llaves_migradas


def crear_administrador_default():
    """Crear administrador por defecto"""
    print("\n🔄 Creando administrador por defecto...")
    
    try:
        admin, created = Administradores.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@sistema.com',
                'password': 'pbkdf2_sha256$600000$hash_aqui',  # Cambiar en producción
                'nombres': 'Administrador',
                'apellidos': 'Sistema',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
            }
        )
        
        if created:
            print("  ✅ Administrador creado: admin@sistema.com")
        else:
            print("  ⚠️  Administrador ya existe")
            
        return admin
        
    except Exception as e:
        print(f"  ❌ Error creando administrador: {str(e)}")
        return None


def generar_reporte_migracion():
    """Generar reporte de migración"""
    print("\n📋 REPORTE DE MIGRACIÓN")
    print("=" * 50)
    
    # Estadísticas finales
    total_tipos = TiposPersonal.objects.count()
    total_personal = Personal.objects.count()
    total_ambientes = Ambientes.objects.count()
    total_llaves = Llaves.objects.count()
    total_admin = Administradores.objects.count()
    
    print(f"📊 Tipos de Personal: {total_tipos}")
    print(f"📊 Personal Migrado: {total_personal}")
    print(f"📊 Ambientes Migrados: {total_ambientes}")
    print(f"📊 Llaves Migradas: {total_llaves}")
    print(f"📊 Administradores: {total_admin}")
    
    # Verificar integridad
    print("\n🔍 VERIFICACIÓN DE INTEGRIDAD:")
    
    # Personal sin tipo
    personal_sin_tipo = Personal.objects.filter(tipo_personal__isnull=True).count()
    if personal_sin_tipo == 0:
        print("  ✅ Todo el personal tiene tipo asignado")
    else:
        print(f"  ⚠️  {personal_sin_tipo} personal sin tipo asignado")
    
    # Llaves sin ambiente
    llaves_sin_ambiente = Llaves.objects.filter(ambiente__isnull=True).count()
    if llaves_sin_ambiente == 0:
        print("  ✅ Todas las llaves tienen ambiente asignado")
    else:
        print(f"  ⚠️  {llaves_sin_ambiente} llaves sin ambiente asignado")
    
    # Ambientes sin llaves
    ambientes_sin_llaves = Ambientes.objects.filter(llaves__isnull=True).count()
    print(f"  📊 {ambientes_sin_llaves} ambientes sin llaves asignadas")
    
    print("\n✅ Migración completada exitosamente!")


def main():
    """Función principal de migración"""
    print("🚀 INICIANDO MIGRACIÓN DEL SISTEMA DE LLAVES V1 A V2")
    print("=" * 60)
    
    try:
        # 1. Migrar tipos de personal
        migrar_tipos_personal()
        
        # 2. Migrar personal
        migrar_personal()
        
        # 3. Migrar ambientes
        migrar_ambientes()
        
        # 4. Migrar llaves
        migrar_llaves()
        
        # 5. Crear administrador por defecto
        crear_administrador_default()
        
        # 6. Generar reporte
        generar_reporte_migracion()
        
    except Exception as e:
        print(f"\n❌ ERROR EN LA MIGRACIÓN: {str(e)}")
        print("Revise los logs y corrija los errores antes de continuar.")
        return False
    
    return True


if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 ¡Migración completada exitosamente!")
        print("Ahora puede usar el nuevo sistema con la base de datos 'sistema_llaves_v2'")
    else:
        print("\n💥 La migración falló. Revise los errores y intente nuevamente.")
    
    sys.exit(0 if success else 1)
