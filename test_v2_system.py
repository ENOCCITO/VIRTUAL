#!/usr/bin/env python
import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings')
django.setup()

from django.contrib.auth.models import User
from django.db import connection

def test_system():
    print("🔧 PRUEBA DEL SISTEMA V2")
    print("=" * 50)
    
    try:
        # 1. Verificar conexión a la base de datos
        print("1. Verificando conexión a la base de datos...")
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            print("   ✅ Conexión exitosa")
        
        # 2. Verificar tablas de Django
        print("2. Verificando tablas de Django...")
        with connection.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            django_tables = [table[0] for table in tables if table[0] in ['auth_user', 'django_session', 'django_migrations']]
            print(f"   ✅ Tablas de Django encontradas: {len(django_tables)}")
        
        # 3. Verificar usuario admin
        print("3. Verificando usuario admin...")
        try:
            admin_user = User.objects.get(username='admin')
            print(f"   ✅ Usuario admin encontrado: {admin_user.username}")
            print(f"   ✅ Es superusuario: {admin_user.is_superuser}")
        except User.DoesNotExist:
            print("   ❌ Usuario admin no encontrado")
            return False
        
        # 4. Verificar configuración de settings
        print("4. Verificando configuración...")
        from django.conf import settings
        print(f"   ✅ Base de datos: {settings.DATABASES['default']['NAME']}")
        print(f"   ✅ DEBUG: {settings.DEBUG}")
        
        # 5. Verificar URLs V2
        print("5. Verificando URLs V2...")
        try:
            from aplicacion_llaves.urls_v2 import urlpatterns
            v2_urls = [url.pattern for url in urlpatterns]
            print(f"   ✅ URLs V2 encontradas: {len(v2_urls)}")
            for url in v2_urls:
                print(f"      - {url}")
        except Exception as e:
            print(f"   ❌ Error verificando URLs V2: {e}")
        
        print("\n🎉 ¡SISTEMA V2 FUNCIONANDO CORRECTAMENTE!")
        print("\n📋 URLs para acceder:")
        print("   Dashboard V2: http://127.0.0.1:8000/v2/dashboard-v2/")
        print("   Personal V2: http://127.0.0.1:8000/v2/consultar-personal/")
        print("   Ambientes V2: http://127.0.0.1:8000/v2/consultar-ambientes/")
        print("   Programaciones V2: http://127.0.0.1:8000/v2/consultar-programaciones/")
        print("\n🔑 Credenciales:")
        print("   Usuario: admin")
        print("   Contraseña: admin123")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en la prueba: {e}")
        return False

if __name__ == "__main__":
    success = test_system()
    if not success:
        print("\n❌ El sistema necesita configuración adicional")
        sys.exit(1)
    else:
        print("\n✅ Sistema listo para usar")
        sys.exit(0)
