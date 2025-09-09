#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de configuración inicial para el Sistema de Gestión de Llaves V2
"""

import os
import sys
import subprocess
import django
from pathlib import Path

def main():
    print("🔧 CONFIGURACIÓN DEL SISTEMA DE GESTIÓN DE LLAVES V2")
    print("=" * 60)
    
    # Configurar Django
    BASE_DIR = Path(__file__).resolve().parent
    sys.path.append(str(BASE_DIR))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings')
    
    try:
        django.setup()
        print("✅ Django configurado correctamente")
    except Exception as e:
        print(f"❌ Error configurando Django: {e}")
        return False
    
    # Verificar conexión a la base de datos
    print("\n📊 Verificando conexión a la base de datos...")
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            print("✅ Conexión a la base de datos exitosa")
    except Exception as e:
        print(f"❌ Error de conexión a la base de datos: {e}")
        print("\n🔧 Pasos para solucionar:")
        print("1. Asegúrate de que MySQL esté ejecutándose en Laragon")
        print("2. Ejecuta el script SQL: nueva_base_datos_sistema_llaves.sql")
        print("3. Verifica las credenciales en settings.py")
        return False
    
    # Verificar que la base de datos existe
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            if not tables:
                print("⚠️  La base de datos está vacía. Ejecutando migraciones...")
                run_migrations()
            else:
                print(f"✅ Base de datos encontrada con {len(tables)} tablas")
    except Exception as e:
        print(f"❌ Error verificando tablas: {e}")
        return False
    
    # Ejecutar migraciones si es necesario
    print("\n🔄 Ejecutando migraciones de Django...")
    if not run_migrations():
        return False
    
    # Crear superusuario si no existe
    print("\n👤 Verificando superusuario...")
    if not create_superuser():
        return False
    
    # Verificar archivos estáticos
    print("\n📁 Verificando archivos estáticos...")
    if not check_static_files():
        return False
    
    print("\n🎉 ¡CONFIGURACIÓN COMPLETADA EXITOSAMENTE!")
    print("\n📋 Próximos pasos:")
    print("1. Ejecuta: python manage.py runserver")
    print("2. Accede a: http://127.0.0.1:8000/v2/dashboard-v2/")
    print("3. Inicia sesión con el superusuario creado")
    print("4. Comienza a usar el sistema V2")
    
    return True

def run_migrations():
    """Ejecutar migraciones de Django"""
    try:
        # Crear migraciones
        result = subprocess.run([
            sys.executable, 'manage.py', 'makemigrations', 'aplicacion_llaves'
        ], capture_output=True, text=True, cwd=Path(__file__).parent)
        
        if result.returncode != 0:
            print(f"⚠️  No se pudieron crear migraciones: {result.stderr}")
        
        # Aplicar migraciones
        result = subprocess.run([
            sys.executable, 'manage.py', 'migrate'
        ], capture_output=True, text=True, cwd=Path(__file__).parent)
        
        if result.returncode == 0:
            print("✅ Migraciones aplicadas correctamente")
            return True
        else:
            print(f"❌ Error aplicando migraciones: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error ejecutando migraciones: {e}")
        return False

def create_superuser():
    """Crear superusuario si no existe"""
    try:
        from django.contrib.auth.models import User
        if User.objects.filter(is_superuser=True).exists():
            print("✅ Superusuario ya existe")
            return True
        
        print("👤 Creando superusuario...")
        print("Por favor, ingresa los datos del superusuario:")
        
        username = input("Usuario (admin): ").strip() or "admin"
        email = input("Email: ").strip() or "admin@sistema.com"
        password = input("Contraseña: ").strip()
        
        if not password:
            password = "admin123"
            print("⚠️  Usando contraseña por defecto: admin123")
        
        user = User.objects.create_superuser(username, email, password)
        print(f"✅ Superusuario '{username}' creado exitosamente")
        return True
        
    except Exception as e:
        print(f"❌ Error creando superusuario: {e}")
        return False

def check_static_files():
    """Verificar archivos estáticos"""
    try:
        static_dir = Path(__file__).parent / 'aplicacion_llaves' / 'static'
        if static_dir.exists():
            print("✅ Directorio de archivos estáticos encontrado")
            return True
        else:
            print("⚠️  Directorio de archivos estáticos no encontrado")
            return True  # No es crítico
    except Exception as e:
        print(f"❌ Error verificando archivos estáticos: {e}")
        return True  # No es crítico

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ La configuración no se completó correctamente")
        print("Revisa los errores anteriores y vuelve a intentar")
        sys.exit(1)
    else:
        print("\n✅ Configuración completada exitosamente")
        sys.exit(0)
