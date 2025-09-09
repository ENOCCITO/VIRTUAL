#!/usr/bin/env python
import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings')
django.setup()

from django.contrib.auth.models import User

try:
    # Obtener el usuario admin
    user = User.objects.get(username='admin')
    
    # Establecer la contraseña
    user.set_password('admin123')
    user.save()
    
    print("✅ Contraseña establecida exitosamente:")
    print("   Usuario: admin")
    print("   Contraseña: admin123")
    
except User.DoesNotExist:
    print("❌ El usuario 'admin' no existe")
except Exception as e:
    print(f"❌ Error: {e}")
