#!/usr/bin/env python
"""
Script para recrear completamente el sistema de llaves con distribución circular mejorada.
Cada módulo tendrá 25 llaves + 1 punto cero, con posiciones angulares precisas.
"""

import os
import sys
import django
from decimal import Decimal

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings_v2')
django.setup()

from aplicacion_llaves.models_v2 import Llaves, Ambientes, AsignacionesLlaves
from django.db import transaction
from django.utils import timezone

def limpiar_sistema_llaves():
    """
    Elimina todas las llaves existentes y sus asignaciones
    """
    print("🧹 Limpiando sistema de llaves existente...")
    
    try:
        # Eliminar asignaciones de llaves
        asignaciones_eliminadas = AsignacionesLlaves.objects.all().delete()
        print(f"   ✓ Eliminadas {asignaciones_eliminadas[0]} asignaciones de llaves")
        
        # Eliminar todas las llaves
        llaves_eliminadas = Llaves.objects.all().delete()
        print(f"   ✓ Eliminadas {llaves_eliminadas[0]} llaves")
        
        return True
    except Exception as e:
        print(f"   ❌ Error limpiando sistema: {str(e)}")
        return False

def crear_ambiente_almacen():
    """
    Crea o actualiza el ambiente de almacén para llaves no asignadas
    """
    print("🏪 Creando ambiente de almacén...")
    
    try:
        ambiente, created = Ambientes.objects.get_or_create(
            nombre='ALMACEN LLAVES',
            defaults={
                'descripcion': 'Almacén temporal para llaves no asignadas al sistema',
                'tipo_ambiente': 'ALMACEN',
                'estado': 'DISPONIBLE',
                'activo': True,
                'created_at': timezone.now(),
                'updated_at': timezone.now()
            }
        )
        
        if created:
            print(f"   ✓ Ambiente de almacén creado: {ambiente.nombre}")
        else:
            print(f"   ✓ Ambiente de almacén existente: {ambiente.nombre}")
        
        return ambiente
    except Exception as e:
        print(f"   ❌ Error creando ambiente de almacén: {str(e)}")
        return None

def calcular_posiciones_circulares():
    """
    Calcula las posiciones circulares para 25 llaves + 1 punto cero
    Retorna: lista de tuplas (posicion, angulo_grados, es_punto_cero)
    """
    posiciones = []
    
    # Punto cero en posición 0, ángulo 0°
    posiciones.append((0, Decimal('0.00'), True))
    
    # 25 llaves distribuidas en 360°
    # 360° ÷ 25 = 14.4° por llave
    angulo_por_llave = Decimal('14.4')
    
    for i in range(1, 26):  # 1 a 25
        angulo = i * angulo_por_llave
        posiciones.append((i, angulo, False))
    
    return posiciones

def crear_llaves_modulo(modulo_num, ambiente_almacen):
    """
    Crea las 26 posiciones (25 llaves + 1 punto cero) para un módulo específico
    """
    print(f"🔑 Creando llaves para Módulo {modulo_num}...")
    
    posiciones = calcular_posiciones_circulares()
    llaves_creadas = 0
    
    for posicion, angulo, es_punto_cero in posiciones:
        try:
            # Generar código de llave
            if es_punto_cero:
                codigo = f"LLAVE-M{modulo_num}-P0"
                tipo_llave = 'MAESTRA'  # El punto cero es una llave maestra
                descripcion = f'Punto cero del Módulo {modulo_num} (posición {posicion}, ángulo {angulo}°)'
            else:
                codigo = f"LLAVE-M{modulo_num}-L{posicion:02d}"
                tipo_llave = 'NORMAL'
                descripcion = f'Llave del Módulo {modulo_num}, posición {posicion} (ángulo {angulo}°)'
            
            # Crear la llave
            llave = Llaves.objects.create(
                ambiente=ambiente_almacen,
                codigo_llave=codigo,
                tipo_llave=tipo_llave,
                modulo=modulo_num,
                posicion_circular=posicion,
                angulo_grados=angulo,
                numero_tambor=modulo_num,
                numero_slot=posicion + 1,
                descripcion=descripcion,
                estado='DISPONIBLE',
                activo=True,
                created_at=timezone.now(),
                updated_at=timezone.now()
            )
            
            llaves_creadas += 1
            print(f"   ✓ {codigo} - Posición {posicion}, Ángulo {angulo}°")
            
        except Exception as e:
            print(f"   ❌ Error creando {codigo}: {str(e)}")
    
    print(f"   ✓ Módulo {modulo_num}: {llaves_creadas}/26 posiciones creadas")
    return llaves_creadas

def crear_sistema_completo():
    """
    Crea el sistema completo de llaves con 4 módulos
    """
    print("🚀 Iniciando recreación del sistema de llaves...")
    print("=" * 60)
    
    try:
        with transaction.atomic():
            # 1. Limpiar sistema existente
            if not limpiar_sistema_llaves():
                raise Exception("No se pudo limpiar el sistema existente")
            
            # 2. Crear ambiente de almacén
            ambiente_almacen = crear_ambiente_almacen()
            if not ambiente_almacen:
                raise Exception("No se pudo crear el ambiente de almacén")
            
            # 3. Crear llaves para cada módulo
            total_llaves = 0
            for modulo in range(1, 5):  # Módulos 1, 2, 3, 4
                llaves_modulo = crear_llaves_modulo(modulo, ambiente_almacen)
                total_llaves += llaves_modulo
                print()
            
            # 4. Verificar resultado
            llaves_creadas = Llaves.objects.filter(activo=True).count()
            print("=" * 60)
            print(f"🎉 Sistema de llaves recreado exitosamente!")
            print(f"📊 Resumen:")
            print(f"   • Total de llaves creadas: {llaves_creadas}")
            print(f"   • Módulos configurados: 4")
            print(f"   • Posiciones por módulo: 26 (25 llaves + 1 punto cero)")
            print(f"   • Distribución angular: 14.4° entre llaves")
            print(f"   • Punto cero: posición 0, ángulo 0°")
            print(f"   • Primera llave: posición 1, ángulo 14.4°")
            print(f"   • Última llave: posición 25, ángulo 360°")
            
            return True
            
    except Exception as e:
        print(f"❌ Error en la transacción: {str(e)}")
        return False

def verificar_sistema():
    """
    Verifica que el sistema se haya creado correctamente
    """
    print("\n🔍 Verificando sistema creado...")
    
    try:
        # Verificar total de llaves
        total_llaves = Llaves.objects.filter(activo=True).count()
        print(f"   ✓ Total de llaves: {total_llaves}")
        
        # Verificar por módulo
        for modulo in range(1, 5):
            llaves_modulo = Llaves.objects.filter(
                modulo=modulo, 
                activo=True
            ).count()
            print(f"   ✓ Módulo {modulo}: {llaves_modulo} posiciones")
        
        # Verificar punto cero
        puntos_cero = Llaves.objects.filter(
            posicion_circular=0,
            activo=True
        ).count()
        print(f"   ✓ Puntos cero: {puntos_cero}")
        
        # Verificar distribución angular
        llaves_con_angulo = Llaves.objects.filter(
            angulo_grados__isnull=False,
            activo=True
        ).count()
        print(f"   ✓ Llaves con ángulo: {llaves_con_angulo}")
        
        # Mostrar ejemplo de distribución
        print("\n📐 Ejemplo de distribución angular (Módulo 1):")
        llaves_ejemplo = Llaves.objects.filter(
            modulo=1,
            activo=True
        ).order_by('posicion_circular')[:5]
        
        for llave in llaves_ejemplo:
            tipo = "P0" if llave.posicion_circular == 0 else f"L{llave.posicion_circular:02d}"
            print(f"   • {llave.codigo_llave} ({tipo}): Posición {llave.posicion_circular}, Ángulo {llave.angulo_grados}°")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error verificando sistema: {str(e)}")
        return False

if __name__ == "__main__":
    print("🔑 RECREADOR DEL SISTEMA DE LLAVES")
    print("=" * 60)
    print("Este script eliminará TODAS las llaves existentes y creará un nuevo sistema.")
    print("¿Estás seguro de que quieres continuar? (s/N): ", end="")
    
    respuesta = input().strip().lower()
    if respuesta not in ['s', 'si', 'sí', 'y', 'yes']:
        print("❌ Operación cancelada por el usuario.")
        sys.exit(0)
    
    # Crear sistema
    if crear_sistema_completo():
        # Verificar sistema
        verificar_sistema()
        print("\n✅ Sistema de llaves recreado exitosamente!")
    else:
        print("\n❌ Error recreando el sistema de llaves.")
        sys.exit(1)
