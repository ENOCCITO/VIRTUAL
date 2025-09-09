#!/usr/bin/env python
"""
Script para verificar el estado actual de las llaves en la base de datos
antes de proceder con la recreación del sistema.
"""

import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proyecto_llaves.settings_v2')
django.setup()

from aplicacion_llaves.models_v2 import Llaves, Ambientes, AsignacionesLlaves
from django.db.models import Count

def verificar_estado_actual():
    """
    Verifica el estado actual del sistema de llaves
    """
    print("🔍 VERIFICACIÓN DEL ESTADO ACTUAL DEL SISTEMA DE LLAVES")
    print("=" * 70)
    
    try:
        # 1. Verificar llaves existentes
        total_llaves = Llaves.objects.count()
        llaves_activas = Llaves.objects.filter(activo=True).count()
        llaves_inactivas = Llaves.objects.filter(activo=False).count()
        
        print(f"📊 ESTADO DE LLAVES:")
        print(f"   • Total de llaves: {total_llaves}")
        print(f"   • Llaves activas: {llaves_activas}")
        print(f"   • Llaves inactivas: {llaves_inactivas}")
        
        if total_llaves > 0:
            # 2. Verificar distribución por módulos
            print(f"\n🏗️  DISTRIBUCIÓN POR MÓDULOS:")
            distribucion_modulos = Llaves.objects.filter(activo=True).values('modulo').annotate(
                total=Count('id')
            ).order_by('modulo')
            
            for item in distribucion_modulos:
                modulo = item['modulo']
                total = item['total']
                print(f"   • Módulo {modulo}: {total} posiciones")
            
            # 3. Verificar asignaciones activas
            asignaciones_activas = AsignacionesLlaves.objects.filter(estado='ACTIVA').count()
            print(f"\n🔐 ASIGNACIONES ACTIVAS:")
            print(f"   • Total: {asignaciones_activas}")
            
            # 4. Verificar ambientes con llaves
            ambientes_con_llaves = Ambientes.objects.filter(
                llaves__isnull=False,
                activo=True
            ).distinct().count()
            
            ambientes_sin_llaves = Ambientes.objects.filter(
                llaves__isnull=True,
                activo=True
            ).count()
            
            print(f"\n🏢 AMBIENTES:")
            print(f"   • Con llaves asignadas: {ambientes_con_llaves}")
            print(f"   • Sin llaves asignadas: {ambientes_sin_llaves}")
            
            # 5. Mostrar ejemplo de llaves existentes
            print(f"\n🔑 EJEMPLO DE LLAVES EXISTENTES:")
            llaves_ejemplo = Llaves.objects.filter(activo=True).order_by('modulo', 'posicion_circular')[:10]
            
            for llave in llaves_ejemplo:
                modulo = llave.modulo or 'N/A'
                posicion = llave.posicion_circular or 'N/A'
                angulo = llave.angulo_grados or 'N/A'
                estado = llave.estado
                ambiente = llave.ambiente.nombre if llave.ambiente else 'Sin asignar'
                
                print(f"   • {llave.codigo_llave} | Módulo: {modulo} | Pos: {posicion} | Ángulo: {angulo}° | Estado: {estado} | Ambiente: {ambiente}")
            
            # 6. Verificar integridad del sistema
            print(f"\n⚠️  VERIFICACIÓN DE INTEGRIDAD:")
            
            # Verificar si hay módulos con más de 26 posiciones
            for item in distribucion_modulos:
                modulo = item['modulo']
                total = item['total']
                if total > 26:
                    print(f"   ❌ Módulo {modulo}: {total} posiciones (EXCEDE LÍMITE DE 26)")
                elif total == 26:
                    print(f"   ✅ Módulo {modulo}: {total} posiciones (COMPLETO)")
                else:
                    print(f"   ⚠️  Módulo {modulo}: {total} posiciones (INCOMPLETO)")
            
            # Verificar si hay posiciones duplicadas
            posiciones_duplicadas = Llaves.objects.filter(activo=True).values('modulo', 'posicion_circular').annotate(
                total=Count('id')
            ).filter(total__gt=1)
            
            if posiciones_duplicadas:
                print(f"   ❌ Posiciones duplicadas detectadas:")
                for item in posiciones_duplicadas:
                    print(f"      - Módulo {item['modulo']}, Posición {item['posicion_circular']}: {item['total']} llaves")
            else:
                print(f"   ✅ No hay posiciones duplicadas")
            
            # Verificar códigos duplicados
            codigos_duplicados = Llaves.objects.values('codigo_llave').annotate(
                total=Count('id')
            ).filter(total__gt=1)
            
            if codigos_duplicados:
                print(f"   ❌ Códigos duplicados detectados:")
                for item in codigos_duplicados:
                    print(f"      - {item['codigo_llave']}: {item['total']} llaves")
            else:
                print(f"   ✅ No hay códigos duplicados")
        
        else:
            print(f"\n✅ No hay llaves en el sistema. Listo para crear nuevo sistema.")
        
        print(f"\n" + "=" * 70)
        print(f"📋 RESUMEN:")
        print(f"   • El sistema actual tiene {total_llaves} llaves")
        print(f"   • Hay {asignaciones_activas} asignaciones activas")
        print(f"   • Se recomienda hacer backup antes de proceder")
        
        return True
        
    except Exception as e:
        print(f"❌ Error verificando estado: {str(e)}")
        return False

def mostrar_recomendaciones():
    """
    Muestra recomendaciones basadas en el estado actual
    """
    print(f"\n💡 RECOMENDACIONES:")
    
    try:
        total_llaves = Llaves.objects.count()
        asignaciones_activas = AsignacionesLlaves.objects.filter(estado='ACTIVA').count()
        
        if total_llaves == 0:
            print(f"   • El sistema está limpio, puedes proceder directamente")
        elif asignaciones_activas > 0:
            print(f"   • ⚠️  Hay {asignaciones_activas} asignaciones activas")
            print(f"   • Considera desasignar todas las llaves antes de proceder")
            print(f"   • O haz backup de las asignaciones activas")
        else:
            print(f"   • No hay asignaciones activas, es seguro proceder")
            print(f"   • Se eliminarán {total_llaves} llaves existentes")
        
        print(f"   • Haz backup de la base de datos antes de proceder")
        print(f"   • Ejecuta el script recrear_sistema_llaves.py para continuar")
        
    except Exception as e:
        print(f"   • Error obteniendo recomendaciones: {str(e)}")

if __name__ == "__main__":
    if verificar_estado_actual():
        mostrar_recomendaciones()
        print(f"\n✅ Verificación completada exitosamente!")
    else:
        print(f"\n❌ Error en la verificación!")
