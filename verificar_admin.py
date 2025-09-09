#!/usr/bin/env python
import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings')
django.setup()

from django.contrib.auth.models import User

try:
    # Verificar si existe el usuario admin
    admin_user = User.objects.get(username='admin')
    
    print("✅ Usuario admin encontrado:")
    print(f"   Usuario: {admin_user.username}")
    print(f"   Email: {admin_user.email}")
    print(f"   Es superusuario: {admin_user.is_superuser}")
    print(f"   Es staff: {admin_user.is_staff}")
    print(f"   Está activo: {admin_user.is_active}")
    
    # Probar la contraseña
    if admin_user.check_password('admin123'):
        print("✅ Contraseña 'admin123' es correcta")
    else:
        print("❌ Contraseña 'admin123' NO es correcta")
        
        # Establecer la contraseña correctamente
        admin_user.set_password('admin123')
        admin_user.save()
        print("✅ Contraseña actualizada a 'admin123'")
    
except User.DoesNotExist:
    print("❌ El usuario 'admin' no existe")
    print("🔧 Creando usuario admin...")
    
    # Crear el usuario admin
    admin_user = User.objects.create_superuser(
        username='admin',
        email='admin@sistema.com',
        password='admin123'
    )
    
    print("✅ Usuario admin creado exitosamente:")
    print(f"   Usuario: {admin_user.username}")
    print(f"   Contraseña: admin123")
    print(f"   Es superusuario: {admin_user.is_superuser}")

except Exception as e:
    print(f"❌ Error: {e}")
