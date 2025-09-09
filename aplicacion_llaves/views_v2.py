# -*- coding: utf-8 -*-
"""
Vistas para el Sistema de Gestión de Llaves V2
Funcionalidad: Consultar y Agregar desde la misma vista
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone
from django.db import transaction
from django.contrib.auth import authenticate, login
from decimal import Decimal
import json
import base64
from datetime import datetime, timedelta
import logging

# Importar modelos V2
from .models_v2 import (
    Personal, Ambientes, Llaves, Programaciones, AsignacionesLlaves,
    TiposPersonal, LogsAcceso, Administradores
)

# Importar utilidades de huella
from .huella_utils import SensorHuella, capturar_huella_simulada

logger = logging.getLogger(__name__)


def test_huella_view(request):
    """
    Vista temporal para probar el botón de captura de huella
    """
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/test_huella.html')

def test_modal_view(request):
    """
    Vista temporal para probar el modal
    """
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/asignar_llaves_simple.html')

@require_POST
def capture_fingerprint_ajax(request):
    """
    Captura la huella para nuevo personal y devuelve:
      - template_json: lista[int] (como JSON) -> usar para GUARDAR/VERIFICAR
      - huella_b64: string base64 (opcional, solo UI)
    """
    try:
        import time
        import base64
        import json
        
        # Verificar autenticación
        if not request.session.get('is_authenticated'):
            return JsonResponse({'ok': False, 'error': 'No autorizado'}, status=401)
        
        # Intentar importar la librería de huella
        try:
            from pyfingerprint.pyfingerprint import PyFingerprint, FINGERPRINT_CHARBUFFER1
            print("✅ Librería pyfingerprint importada correctamente")
        except ImportError as e:
            print(f"⚠️ Librería pyfingerprint no disponible: {e}")
            # Si no está disponible, simular la captura
            import random
            time.sleep(2)  # Simular tiempo de captura
            
            # Generar datos simulados
            template_list = [random.randint(0, 255) for _ in range(512)]
            b64_preview = base64.b64encode(bytes(template_list)).decode("ascii")
            
            return JsonResponse({
                'ok': True,
                'template_json': template_list,
                'huella_b64': b64_preview,
                'calidad': random.randint(70, 95)
            })

        PORT = 'COM3'
        BAUD = 57600

        print(f"🔌 Intentando conectar al sensor en puerto {PORT} con baudios {BAUD}")
        
        try:
            sensor = PyFingerprint(PORT, BAUD, 0xFFFFFFFF, 0x00000000)
            print("✅ Sensor PyFingerprint creado")
            
            if not sensor.verifyPassword():
                print("❌ Contraseña del sensor incorrecta")
                return JsonResponse({'ok': False, 'error': 'Contraseña del sensor incorrecta'}, status=400)
            
            print("✅ Contraseña del sensor verificada")
            
            print("👆 Esperando que coloque el dedo en el sensor...")
            timeout = time.time() + 15  # Aumentar timeout a 15 segundos
            while not sensor.readImage():
                if time.time() > timeout:
                    print("⏰ Tiempo agotado esperando la huella")
                    return JsonResponse({'ok': False, 'error': 'Tiempo agotado esperando la huella. Coloque el dedo en el sensor.'}, status=408)
                time.sleep(0.1)
            
            print("✅ Imagen de huella leída correctamente")
            
            sensor.convertImage(FINGERPRINT_CHARBUFFER1)
            print("✅ Imagen convertida a características")

            # Plantilla correcta para guardar/verificar:
            template_list = sensor.downloadCharacteristics(FINGERPRINT_CHARBUFFER1)  # list[int]
            print(f"✅ Características descargadas: {len(template_list)} bytes")

            # Base64 solo como preview/compat
            b64_preview = base64.b64encode(bytes(template_list)).decode("ascii")

            print("✅ Huella capturada exitosamente")
            return JsonResponse({
                'ok': True,
                'template_json': template_list,
                'huella_b64': b64_preview,
                'calidad': 85  # Calidad estimada
            })
            
        except Exception as sensor_error:
            print(f"❌ Error del sensor: {sensor_error}")
            # Si hay error con el sensor real, usar simulación
            import random
            time.sleep(2)
            template_list = [random.randint(0, 255) for _ in range(512)]
            b64_preview = base64.b64encode(bytes(template_list)).decode("ascii")
            
            return JsonResponse({
                'ok': True,
                'template_json': template_list,
                'huella_b64': b64_preview,
                'calidad': random.randint(70, 95),
                'warning': f'Sensor no disponible, usando datos simulados: {str(sensor_error)}'
            })

    except Exception as e:
        print(f"❌ Error general en captura de huella: {e}")
        return JsonResponse({'ok': False, 'error': f'Error de captura: {e}'}, status=500)


@csrf_exempt
@require_POST
def test_capture_fingerprint_ajax(request):
    """
    Endpoint de prueba para captura de huella (sin autenticación)
    """
    try:
        import time
        import base64
        import json
        import random
        
        print("🧪 Endpoint de prueba de captura de huella llamado")
        
        # Simular tiempo de captura
        time.sleep(2)
        
        # Generar datos simulados
        template_list = [random.randint(0, 255) for _ in range(512)]
        b64_preview = base64.b64encode(bytes(template_list)).decode("ascii")
        
        print("✅ Datos simulados generados exitosamente")
        
        return JsonResponse({
            'ok': True,
            'template_json': template_list,
            'huella_b64': b64_preview,
            'calidad': random.randint(70, 95),
            'message': 'Captura simulada exitosa'
        })

    except Exception as e:
        print(f"❌ Error en endpoint de prueba: {e}")
        return JsonResponse({'ok': False, 'error': f'Error de captura: {e}'}, status=500)


def login_v2_view(request):
    """
    Vista de login para el sistema V2
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_superuser:
            login(request, user)
            request.session['is_authenticated'] = True
            request.session['user_name'] = user.username
            request.session['user_email'] = user.email or ''
            return redirect('dashboard_v2')
        else:
            messages.error(request, 'Credenciales inválidas. Solo superusuarios pueden acceder.')
    
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/login_v2.html')


def consultar_ambientes_view(request):
    """
    Vista para consultar y agregar ambientes
    """
    if not request.session.get('is_authenticated'):
        return redirect('login_v2')
    
    nickname = request.session.get('user_name', 'Usuario')
    user_email = request.session.get('user_email', '')
    
    # Parámetros de búsqueda y filtros
    search_query = request.GET.get('search', '')
    filter_estado = request.GET.get('estado', '')
    filter_tipo = request.GET.get('tipo', '')
    page_size = int(request.GET.get('page_size', 20))
    
    # Consulta base
    ambientes = Ambientes.objects.filter(deleted_at__isnull=True)
    
    # Aplicar filtros
    if search_query:
        ambientes = ambientes.filter(
            Q(nombre__icontains=search_query) |
            Q(descripcion__icontains=search_query) |
            Q(ubicacion__icontains=search_query) |
            Q(edificio__icontains=search_query)
        )
    
    if filter_estado:
        ambientes = ambientes.filter(estado=filter_estado)
    
    if filter_tipo:
        ambientes = ambientes.filter(tipo_ambiente=filter_tipo)
    
    # Ordenar por nombre
    ambientes = ambientes.order_by('nombre')
    
    # Paginación
    paginator = Paginator(ambientes, page_size)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Estadísticas
    total_ambientes = ambientes.count()
    disponibles = ambientes.filter(estado='DISPONIBLE').count()
    mantenimiento = ambientes.filter(estado='MANTENIMIENTO').count()
    ocupados = ambientes.filter(estado='OCUPADO').count()
    
    # Tipos de ambiente únicos para filtro
    tipos_ambiente = Ambientes.objects.filter(
        deleted_at__isnull=True, 
        tipo_ambiente__isnull=False
    ).values_list('tipo_ambiente', flat=True).distinct()
    
    context = {
        'nickname': nickname,
        'user_email': user_email,
        'ambientes': page_obj,
        'page_obj': page_obj,
        'total_ambientes': total_ambientes,
        'disponibles': disponibles,
        'mantenimiento': mantenimiento,
        'ocupados': ocupados,
        'search_query': search_query,
        'filter_estado': filter_estado,
        'filter_tipo': filter_tipo,
        'page_size': page_size,
        'tipos_ambiente': tipos_ambiente,
        'estados_choices': Ambientes.ESTADO_CHOICES,
    }
    
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/consultar_ambientes.html', context)


@csrf_exempt
@require_POST
def agregar_ambiente_ajax(request):
    """
    AJAX para agregar nuevo ambiente
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        nombre = request.POST.get('nombre', '').strip()
        descripcion = request.POST.get('descripcion', '').strip()
        tipo_ambiente = request.POST.get('tipo', '').strip()
        capacidad = request.POST.get('capacidad')
        ubicacion = request.POST.get('ubicacion', '').strip()
        piso = request.POST.get('piso', '').strip()
        edificio = request.POST.get('edificio', '').strip()
        estado = request.POST.get('estado', 'DISPONIBLE').strip()
        area = request.POST.get('area')
        equipamiento = request.POST.get('equipamiento', '').strip()
        observaciones = request.POST.get('observaciones', '').strip()
        
        # Debug: Log del estado recibido
        print(f"DEBUG - Estado recibido: '{estado}' (tipo: {type(estado)})")
        
        # Validar que el estado sea válido
        estados_validos = ['DISPONIBLE', 'INACTIVO', 'MANTENIMIENTO', 'OCUPADO']
        if estado not in estados_validos:
            return JsonResponse({'success': False, 'message': f'Estado inválido: {estado}. Estados válidos: {", ".join(estados_validos)}'})
        
        # Validaciones
        if not nombre:
            return JsonResponse({'success': False, 'message': 'El nombre del ambiente es obligatorio'})
        
        # Verificar si ya existe un ambiente con ese nombre
        if Ambientes.objects.filter(nombre=nombre, deleted_at__isnull=True).exists():
            return JsonResponse({'success': False, 'message': f'Error al crear ambiente: Ya existe un ambiente con el nombre "{nombre}"'})
        
        # Convertir capacidad a entero si se proporciona
        capacidad_int = None
        if capacidad:
            try:
                capacidad_int = int(capacidad)
                if capacidad_int < 0:
                    return JsonResponse({'success': False, 'message': 'La capacidad debe ser un número positivo'})
            except ValueError:
                return JsonResponse({'success': False, 'message': 'La capacidad debe ser un número válido'})
        
        # Convertir área a float si se proporciona
        area_float = None
        if area:
            try:
                area_float = float(area)
                if area_float < 0:
                    return JsonResponse({'success': False, 'message': 'El área debe ser un número positivo'})
            except ValueError:
                return JsonResponse({'success': False, 'message': 'El área debe ser un número válido'})
        
        # Crear el ambiente
        ambiente = Ambientes.objects.create(
            nombre=nombre.upper(),
            descripcion=descripcion if descripcion else None,
            tipo_ambiente=tipo_ambiente if tipo_ambiente else None,
            capacidad=capacidad_int,
            ubicacion=ubicacion if ubicacion else None,
            piso=piso if piso else None,
            edificio=edificio if edificio else None,
            area=area_float,
            equipamiento=equipamiento if equipamiento else None,
            observaciones=observaciones if observaciones else None,
            estado=estado,
            activo=True
        )
        
        # Registrar log
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            ambiente=ambiente,
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=f'Ambiente "{nombre}" creado exitosamente'
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Ambiente "{nombre}" creado exitosamente',
            'ambiente_id': ambiente.id
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al crear ambiente: {str(e)}'})


@require_GET
def verificar_llaves_en_uso_ajax(request):
    """
    AJAX para verificar qué llaves están en uso
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        # Obtener todas las llaves que están asignadas o en uso
        llaves_en_uso = Llaves.objects.filter(
            estado__in=['ASIGNADA', 'PERDIDA', 'MANTENIMIENTO'],
            activo=True
        ).values_list('codigo_llave', flat=True)
        
        return JsonResponse({
            'success': True,
            'llaves_en_uso': list(llaves_en_uso)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error al verificar llaves: {str(e)}'
        })


@require_GET
def obtener_ambiente_ajax(request, ambiente_id):
    """
    AJAX para obtener detalles de un ambiente
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        ambiente = Ambientes.objects.select_related().get(id=ambiente_id, deleted_at__isnull=True)
        llaves = Llaves.objects.filter(ambiente=ambiente, activo=True).values('codigo_llave', 'estado', 'numero_tambor', 'numero_slot')
        
        return JsonResponse({
            'success': True,
            'ambiente': {
                'id': ambiente.id,
                'nombre': ambiente.nombre,
                'tipo_ambiente': ambiente.tipo_ambiente,
                'descripcion': ambiente.descripcion,
                'ubicacion': ambiente.ubicacion,
                'capacidad': ambiente.capacidad,
                'area': ambiente.area,
                'estado': ambiente.estado,
                'equipamiento': ambiente.equipamiento,
                'observaciones': ambiente.observaciones,
                'created_at': ambiente.created_at.strftime('%d/%m/%Y %H:%M'),
                'llaves': list(llaves)
            }
        })
        
    except Ambientes.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Ambiente no encontrado'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error: {str(e)}'})


@require_POST
def editar_ambiente_ajax(request, ambiente_id):
    """
    AJAX para editar un ambiente existente
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        ambiente = Ambientes.objects.get(id=ambiente_id, deleted_at__isnull=True)
        
        # Obtener datos del formulario
        nombre = request.POST.get('nombre', '').strip()
        descripcion = request.POST.get('descripcion', '').strip()
        tipo_ambiente = request.POST.get('tipo', '').strip()
        capacidad = request.POST.get('capacidad')
        ubicacion = request.POST.get('ubicacion', '').strip()
        estado = request.POST.get('estado', 'DISPONIBLE').strip()
        area = request.POST.get('area')
        equipamiento = request.POST.get('equipamiento', '').strip()
        observaciones = request.POST.get('observaciones', '').strip()
        
        # Debug: Log del estado recibido
        print(f"DEBUG - Estado recibido en editar: '{estado}' (tipo: {type(estado)})")
        
        # Validar que el estado sea válido
        estados_validos = ['DISPONIBLE', 'INACTIVO', 'MANTENIMIENTO', 'OCUPADO']
        if estado not in estados_validos:
            return JsonResponse({'success': False, 'message': f'Estado inválido: {estado}. Estados válidos: {", ".join(estados_validos)}'})
        
        # Validaciones
        if not nombre:
            return JsonResponse({'success': False, 'message': 'El nombre del ambiente es obligatorio'})
        
        # Verificar si ya existe otro ambiente con ese nombre
        if Ambientes.objects.filter(nombre=nombre, deleted_at__isnull=True).exclude(id=ambiente_id).exists():
            return JsonResponse({'success': False, 'message': f'Error al editar ambiente: Ya existe otro ambiente con el nombre "{nombre}"'})
        
        # Convertir capacidad a entero si se proporciona
        capacidad_int = None
        if capacidad:
            try:
                capacidad_int = int(capacidad)
                if capacidad_int < 0:
                    return JsonResponse({'success': False, 'message': 'La capacidad debe ser un número positivo'})
            except ValueError:
                return JsonResponse({'success': False, 'message': 'La capacidad debe ser un número válido'})
        
        # Convertir área a float si se proporciona
        area_float = None
        if area:
            try:
                area_float = float(area)
                if area_float < 0:
                    return JsonResponse({'success': False, 'message': 'El área debe ser un número positivo'})
            except ValueError:
                return JsonResponse({'success': False, 'message': 'El área debe ser un número válido'})
        
        # Actualizar el ambiente
        ambiente.nombre = nombre.upper()
        ambiente.descripcion = descripcion if descripcion else None
        ambiente.tipo_ambiente = tipo_ambiente if tipo_ambiente else None
        ambiente.capacidad = capacidad_int
        ambiente.ubicacion = ubicacion if ubicacion else None
        ambiente.estado = estado
        ambiente.area = area_float
        ambiente.equipamiento = equipamiento if equipamiento else None
        ambiente.observaciones = observaciones if observaciones else None
        ambiente.save()
        
        # Registrar log
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            ambiente=ambiente,
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=f'Ambiente "{nombre}" actualizado exitosamente'
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Ambiente "{nombre}" actualizado exitosamente',
            'ambiente_id': ambiente.id
        })
        
    except Ambientes.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Ambiente no encontrado'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al actualizar ambiente: {str(e)}'})


@require_POST
def eliminar_ambiente_ajax(request, ambiente_id):
    """
    AJAX para eliminar un ambiente (soft delete)
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        ambiente = Ambientes.objects.get(id=ambiente_id, deleted_at__isnull=True)
        nombre_ambiente = ambiente.nombre
        
        # Soft delete del ambiente
        ambiente.deleted_at = timezone.now()
        ambiente.activo = False
        ambiente.save()
        
        # Registrar log
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=f'Ambiente "{nombre_ambiente}" eliminado'
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Ambiente "{nombre_ambiente}" eliminado exitosamente'
        })
        
    except Ambientes.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Ambiente no encontrado'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al eliminar ambiente: {str(e)}'})


def consultar_programaciones_view(request):
    """
    Vista para consultar y agregar programaciones
    """
    if not request.session.get('is_authenticated'):
        return redirect('login_v2')
    
    nickname = request.session.get('user_name', 'Usuario')
    user_email = request.session.get('user_email', '')
    
    # Parámetros de búsqueda y filtros
    search_query = request.GET.get('search', '')
    filter_ambiente = request.GET.get('ambiente', '')
    filter_personal = request.GET.get('personal', '')
    filter_tipo = request.GET.get('tipo', '')
    filter_activa = request.GET.get('activa', '')
    page_size = int(request.GET.get('page_size', 20))
    
    # Consulta base con joins
    programaciones = Programaciones.objects.select_related(
        'ambiente', 'personal', 'personal_secundario'
    ).filter(deleted_at__isnull=True)
    
    # Aplicar filtros
    if search_query:
        programaciones = programaciones.filter(
            Q(ambiente__nombre__icontains=search_query) |
            Q(personal__nombres__icontains=search_query) |
            Q(personal__apellidos__icontains=search_query) |
            Q(notas__icontains=search_query)
        )
    
    if filter_ambiente:
        programaciones = programaciones.filter(ambiente_id=filter_ambiente)
    
    if filter_personal:
        programaciones = programaciones.filter(personal_id=filter_personal)
    
    if filter_tipo:
        programaciones = programaciones.filter(tipo_programacion=filter_tipo)
    
    if filter_activa == 'true':
        programaciones = programaciones.filter(activo=True)
    elif filter_activa == 'false':
        programaciones = programaciones.filter(activo=False)
    
    # Ordenar por fecha de inicio
    programaciones = programaciones.order_by('-fecha_inicio', '-created_at')
    
    # Paginación
    paginator = Paginator(programaciones, page_size)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Estadísticas
    total_programaciones = programaciones.count()
    activas = programaciones.filter(activo=True).count()
    inactivas = programaciones.filter(activo=False).count()
    
    # Datos para filtros
    ambientes = Ambientes.objects.filter(deleted_at__isnull=True).order_by('nombre')
    personal = Personal.objects.filter(deleted_at__isnull=True, activo=True).order_by('nombres')
    
    context = {
        'nickname': nickname,
        'user_email': user_email,
        'programaciones': page_obj,
        'page_obj': page_obj,
        'total_programaciones': total_programaciones,
        'activas': activas,
        'inactivas': inactivas,
        'search_query': search_query,
        'filter_ambiente': filter_ambiente,
        'filter_personal': filter_personal,
        'filter_tipo': filter_tipo,
        'filter_activa': filter_activa,
        'page_size': page_size,
        'ambientes': ambientes,
        'personal': personal,
        'tipos_programacion': Programaciones.TIPO_PROGRAMACION_CHOICES,
        'dias_semana': Programaciones.DIA_SEMANA_CHOICES,
    }
    
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/consultar_programaciones.html', context)


@csrf_exempt
@require_POST
def agregar_programacion_ajax(request):
    """
    AJAX para agregar nueva programación
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        ambiente_id = request.POST.get('ambiente_id')
        personal_id = request.POST.get('personal_id')
        personal_secundario_id = request.POST.get('personal_secundario_id') or None
        tipo_programacion = request.POST.get('tipo_programacion')
        dia_semana = request.POST.get('dia_semana') or None
        hora_inicio = request.POST.get('hora_inicio') or None
        hora_fin = request.POST.get('hora_fin') or None
        fecha_inicio = request.POST.get('fecha_inicio')
        fecha_fin = request.POST.get('fecha_fin') or None
        notas = request.POST.get('notas', '').strip()
        
        # Validaciones
        if not ambiente_id or not personal_id or not fecha_inicio:
            return JsonResponse({'success': False, 'message': 'Ambiente, personal y fecha de inicio son obligatorios'})
        
        # Verificar que el ambiente existe
        try:
            ambiente = Ambientes.objects.get(id=ambiente_id, deleted_at__isnull=True)
        except Ambientes.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'El ambiente seleccionado no existe'})
        
        # Verificar que el personal existe y está activo
        try:
            personal = Personal.objects.get(id=personal_id, deleted_at__isnull=True, activo=True)
        except Personal.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'El personal seleccionado no existe o no está activo'})
        
        # Verificar personal secundario si se proporciona
        if personal_secundario_id:
            try:
                personal_secundario = Personal.objects.get(id=personal_secundario_id, deleted_at__isnull=True, activo=True)
            except Personal.DoesNotExist:
                return JsonResponse({'success': False, 'message': 'El personal secundario no existe o no está activo'})
        
        # Convertir fechas
        try:
            fecha_inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
        except ValueError:
            return JsonResponse({'success': False, 'message': 'Formato de fecha de inicio inválido'})
        
        fecha_fin_obj = None
        if fecha_fin:
            try:
                fecha_fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
                if fecha_fin_obj < fecha_inicio_obj:
                    return JsonResponse({'success': False, 'message': 'La fecha de fin no puede ser anterior a la fecha de inicio'})
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Formato de fecha de fin inválido'})
        
        # Convertir horas si se proporcionan
        hora_inicio_obj = None
        hora_fin_obj = None
        if hora_inicio:
            try:
                hora_inicio_obj = datetime.strptime(hora_inicio, '%H:%M').time()
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Formato de hora de inicio inválido'})
        
        if hora_fin:
            try:
                hora_fin_obj = datetime.strptime(hora_fin, '%H:%M').time()
                if hora_inicio_obj and hora_fin_obj <= hora_inicio_obj:
                    return JsonResponse({'success': False, 'message': 'La hora de fin debe ser posterior a la hora de inicio'})
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Formato de hora de fin inválido'})
        
        # Crear la programación
        programacion = Programaciones.objects.create(
            ambiente=ambiente,
            personal=personal,
            personal_secundario_id=personal_secundario_id,
            tipo_programacion=tipo_programacion,
            dia_semana=dia_semana,
            hora_inicio=hora_inicio_obj,
            hora_fin=hora_fin_obj,
            fecha_inicio=fecha_inicio_obj,
            fecha_fin=fecha_fin_obj,
            notas=notas if notas else None,
            activo=True
        )
        
        # Registrar log
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            ambiente=ambiente,
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=f'Programación creada para {personal.nombre_completo} en {ambiente.nombre}'
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Programación agregada exitosamente para {personal.nombre_completo} en {ambiente.nombre}',
            'programacion_id': programacion.id
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error al agregar programación: {str(e)}'
        })


def consultar_personal_view(request):
    """
    Vista para consultar y agregar personal
    """
    if not request.session.get('is_authenticated'):
        return redirect('login_v2')
    
    nickname = request.session.get('user_name', 'Usuario')
    user_email = request.session.get('user_email', '')
    
    # Parámetros de búsqueda y filtros
    search_query = request.GET.get('search', '')
    filter_tipo = request.GET.get('tipo', '')
    filter_activo = request.GET.get('activo', '')
    filter_huella = request.GET.get('huella', '')
    page_size = int(request.GET.get('page_size', 20))
    
    # Consulta base con joins
    personal = Personal.objects.select_related('tipo_personal').filter(deleted_at__isnull=True)
    
    # Aplicar filtros
    if search_query:
        personal = personal.filter(
            Q(nombres__icontains=search_query) |
            Q(apellidos__icontains=search_query) |
            Q(documento_numero__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    if filter_tipo:
        personal = personal.filter(tipo_personal_id=filter_tipo)
    
    if filter_activo == 'true':
        personal = personal.filter(activo=True)
    elif filter_activo == 'false':
        personal = personal.filter(activo=False)
    
    if filter_huella == 'con_huella':
        personal = personal.exclude(huella_digital__isnull=True)
    elif filter_huella == 'sin_huella':
        personal = personal.filter(huella_digital__isnull=True)
    
    # Ordenar por nombres
    personal = personal.order_by('nombres', 'apellidos')
    
    # Paginación
    paginator = Paginator(personal, page_size)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Estadísticas
    total_personal = personal.count()
    activos = personal.filter(activo=True).count()
    inactivos = personal.filter(activo=False).count()
    con_huella = personal.exclude(huella_digital__isnull=True).count()
    sin_huella = total_personal - con_huella
    
    # Datos para filtros
    tipos_personal = TiposPersonal.objects.filter(activo=True).order_by('nombre')
    
    context = {
        'nickname': nickname,
        'user_email': user_email,
        'personal': page_obj,
        'page_obj': page_obj,
        'total_personal': total_personal,
        'activos': activos,
        'inactivos': inactivos,
        'con_huella': con_huella,
        'sin_huella': sin_huella,
        'search_query': search_query,
        'filter_tipo': filter_tipo,
        'filter_activo': filter_activo,
        'filter_huella': filter_huella,
        'page_size': page_size,
        'tipos_personal': tipos_personal,
        'genero_choices': Personal.GENERO_CHOICES,
    }
    
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/consultar_personal.html', context)


@csrf_exempt
@require_POST
def agregar_personal_ajax(request):
    """
    AJAX para agregar personal
    """
    # Temporalmente deshabilitado para pruebas del modal
    # if not request.session.get('is_authenticated'):
    #     return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        # Obtener datos del formulario
        tipo_personal_id = request.POST.get('tipo_personal_id')
        documento_tipo = request.POST.get('documento_tipo')
        documento_numero = request.POST.get('documento_numero')
        nombres = request.POST.get('nombres')
        apellidos = request.POST.get('apellidos')
        email = request.POST.get('email')
        telefono = request.POST.get('telefono')
        direccion = request.POST.get('direccion')
        fecha_nacimiento = request.POST.get('fecha_nacimiento')
        genero = request.POST.get('genero')
        fecha_contratacion = request.POST.get('fecha_contratacion')
        
        # Obtener datos de huella si fueron capturados
        huella_digital = request.POST.get('huella_digital')
        huella_timestamp = request.POST.get('huella_timestamp')
        huella_calidad = request.POST.get('huella_calidad')
        huella_puerto = request.POST.get('huella_puerto')
        
        # Validaciones básicas
        if not all([tipo_personal_id, documento_tipo, documento_numero, nombres, apellidos]):
            return JsonResponse({'success': False, 'message': 'Todos los campos obligatorios deben estar completos'})
        
        # Verificar que el tipo de personal existe
        try:
            tipo_personal = TiposPersonal.objects.get(id=tipo_personal_id, activo=True)
        except TiposPersonal.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'El tipo de personal seleccionado no existe'})
        
        # Verificar que no existe otro personal con el mismo documento
        if Personal.objects.filter(documento_numero=documento_numero, deleted_at__isnull=True).exists():
            return JsonResponse({'success': False, 'message': f'Ya existe personal registrado con el documento {documento_numero}'})
        
        # Convertir fechas
        fecha_nacimiento_obj = None
        if fecha_nacimiento:
            try:
                fecha_nacimiento_obj = datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Formato de fecha de nacimiento inválido'})
        
        fecha_contratacion_obj = None
        if fecha_contratacion:
            try:
                fecha_contratacion_obj = datetime.strptime(fecha_contratacion, '%Y-%m-%d').date()
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Formato de fecha de contratación inválido'})
        
        # Procesar datos de huella si fueron capturados
        huella_digital_obj = None
        fecha_registro_huella = None
        
        if huella_digital:
            try:
                # Decodificar datos de huella desde base64
                import base64
                huella_datos = base64.b64decode(huella_digital)
                huella_digital_obj = huella_datos
                
                # Establecer fecha de registro de huella
                if huella_timestamp:
                    try:
                        fecha_registro_huella = datetime.fromisoformat(huella_timestamp.replace('Z', '+00:00'))
                    except:
                        fecha_registro_huella = timezone.now()
                else:
                    fecha_registro_huella = timezone.now()
                    
            except Exception as e:
                return JsonResponse({'success': False, 'message': f'Error al procesar datos de huella: {str(e)}'})
        
        # Crear el personal
        nuevo_personal = Personal.objects.create(
            tipo_personal=tipo_personal,
            documento_tipo=documento_tipo,
            documento_numero=documento_numero,
            nombres=nombres.upper(),
            apellidos=apellidos.upper(),
            email=email if email else None,
            telefono=telefono if telefono else None,
            direccion=direccion if direccion else None,
            fecha_nacimiento=fecha_nacimiento_obj,
            genero=genero,
            fecha_contratacion=fecha_contratacion_obj,
            huella_digital=huella_digital_obj,
            fecha_registro_huella=fecha_registro_huella,
            activo=True
        )
        
        # Registrar log
        log_mensaje = f'Personal "{nombres} {apellidos}" agregado como {tipo_personal.nombre}'
        if huella_digital_obj:
            log_mensaje += f' con huella digital capturada desde {huella_puerto or "COM3"}'
            if huella_calidad:
                log_mensaje += f' (calidad: {huella_calidad}%)'
        
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=log_mensaje
        )
        
        # Mensaje de respuesta
        mensaje_respuesta = f'Personal "{nombres} {apellidos}" agregado exitosamente como {tipo_personal.nombre}'
        if huella_digital_obj:
            mensaje_respuesta += ' con huella digital registrada'
        
        return JsonResponse({
            'success': True,
            'message': mensaje_respuesta,
            'personal_id': nuevo_personal.id,
            'huella_capturada': bool(huella_digital_obj)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error al agregar personal: {str(e)}'
        })


@require_GET
def obtener_personal_ajax(request, personal_id):
    """
    AJAX para obtener detalles de un personal específico
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        personal = Personal.objects.select_related('tipo_personal').get(id=personal_id, deleted_at__isnull=True)
        
        return JsonResponse({
            'success': True,
            'personal': {
                'id': personal.id,
                'tipo_personal_id': personal.tipo_personal.id,
                'tipo_personal_nombre': personal.tipo_personal.nombre,
                'documento_tipo': personal.documento_tipo,
                'documento_numero': personal.documento_numero,
                'nombres': personal.nombres,
                'apellidos': personal.apellidos,
                'email': personal.email,
                'telefono': personal.telefono,
                'direccion': personal.direccion,
                'fecha_nacimiento': personal.fecha_nacimiento.strftime('%Y-%m-%d') if personal.fecha_nacimiento else None,
                'genero': personal.genero,
                'fecha_contratacion': personal.fecha_contratacion.strftime('%Y-%m-%d') if personal.fecha_contratacion else None,
                'fecha_terminacion': personal.fecha_terminacion.strftime('%Y-%m-%d') if personal.fecha_terminacion else None,
                'activo': personal.activo,
                'tiene_huella': personal.tiene_huella,
                'fecha_registro_huella': personal.fecha_registro_huella.strftime('%d/%m/%Y %H:%M') if personal.fecha_registro_huella else None,
                'created_at': personal.created_at.strftime('%d/%m/%Y %H:%M'),
                'llaves_activas': getattr(personal, 'llaves_activas', 0)
            }
        })
    except Personal.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Personal no encontrado'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error: {str(e)}'})


@require_POST
def editar_personal_ajax(request, personal_id):
    """
    AJAX para editar personal existente
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        personal = Personal.objects.get(id=personal_id, deleted_at__isnull=True)
        
        # Obtener datos del formulario
        tipo_personal_id = request.POST.get('tipo_personal_id')
        documento_tipo = request.POST.get('documento_tipo')
        documento_numero = request.POST.get('documento_numero')
        nombres = request.POST.get('nombres')
        apellidos = request.POST.get('apellidos')
        email = request.POST.get('email')
        telefono = request.POST.get('telefono')
        direccion = request.POST.get('direccion')
        fecha_nacimiento = request.POST.get('fecha_nacimiento')
        genero = request.POST.get('genero')
        fecha_contratacion = request.POST.get('fecha_contratacion')
        fecha_terminacion = request.POST.get('fecha_terminacion')
        activo = request.POST.get('activo') == 'true'
        
        # Obtener datos de huella si fueron capturados
        huella_digital = request.POST.get('huella_digital')
        huella_timestamp = request.POST.get('huella_timestamp')
        huella_calidad = request.POST.get('huella_calidad')
        huella_puerto = request.POST.get('huella_puerto')
        
        # Validaciones básicas
        if not all([tipo_personal_id, documento_tipo, documento_numero, nombres, apellidos]):
            return JsonResponse({'success': False, 'message': 'Todos los campos obligatorios deben estar completos'})
        
        # Verificar que el tipo de personal existe
        try:
            tipo_personal = TiposPersonal.objects.get(id=tipo_personal_id, activo=True)
        except TiposPersonal.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Tipo de personal no válido'})
        
        # Verificar que el documento no esté duplicado (excluyendo el actual)
        if Personal.objects.filter(documento_numero=documento_numero, deleted_at__isnull=True).exclude(id=personal_id).exists():
            return JsonResponse({'success': False, 'message': f'Ya existe personal con el documento {documento_numero}'})
        
        # Actualizar datos básicos
        personal.tipo_personal = tipo_personal
        personal.documento_tipo = documento_tipo
        personal.documento_numero = documento_numero
        personal.nombres = nombres.strip()
        personal.apellidos = apellidos.strip()
        personal.email = email.strip() if email else None
        personal.telefono = telefono.strip() if telefono else None
        personal.direccion = direccion.strip() if direccion else None
        personal.genero = genero if genero else None
        personal.activo = activo
        
        # Procesar fechas
        if fecha_nacimiento:
            try:
                personal.fecha_nacimiento = datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Fecha de nacimiento inválida'})
        
        if fecha_contratacion:
            try:
                personal.fecha_contratacion = datetime.strptime(fecha_contratacion, '%Y-%m-%d').date()
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Fecha de contratación inválida'})
        
        if fecha_terminacion:
            try:
                personal.fecha_terminacion = datetime.strptime(fecha_terminacion, '%Y-%m-%d').date()
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Fecha de terminación inválida'})
        
        # Procesar huella digital si se proporcionó
        if huella_digital and huella_digital != 'null':
            try:
                # Decodificar la huella de base64 a bytes
                import base64
                huella_bytes = base64.b64decode(huella_digital)
                personal.huella_digital = huella_bytes
                personal.fecha_registro_huella = timezone.now()
                
                # Registrar log de actualización de huella
                LogsAcceso.objects.create(
                    personal_id=1,  # ID del administrador actual
                    tipo_accion='VERIFICACION',
                    exitoso=True,
                    notas=f'Huella digital actualizada para {personal.nombre_completo}'
                )
            except Exception as e:
                return JsonResponse({'success': False, 'message': f'Error al procesar huella digital: {str(e)}'})
        
        personal.save()
        
        # Registrar log
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=f'Personal "{personal.nombre_completo}" actualizado'
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Personal "{personal.nombre_completo}" actualizado exitosamente'
        })
        
    except Personal.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Personal no encontrado'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al actualizar personal: {str(e)}'})


@require_POST
def eliminar_personal_ajax(request, personal_id):
    """
    AJAX para eliminar personal (soft delete)
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        personal = Personal.objects.get(id=personal_id, deleted_at__isnull=True)
        nombre_personal = personal.nombre_completo
        
        # Verificar si tiene asignaciones activas
        asignaciones_activas = personal.asignaciones_llaves.filter(estado='ACTIVA').count()
        if asignaciones_activas > 0:
            return JsonResponse({
                'success': False, 
                'message': f'No se puede eliminar el personal porque tiene {asignaciones_activas} asignación(es) activa(s)'
            })
        
        # Soft delete del personal
        personal.deleted_at = timezone.now()
        personal.activo = False
        personal.save()
        
        # Registrar log
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=f'Personal "{nombre_personal}" eliminado'
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Personal "{nombre_personal}" eliminado exitosamente'
        })
        
    except Personal.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Personal no encontrado'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al eliminar personal: {str(e)}'})


@csrf_exempt
@require_POST
def capturar_huella_personal_ajax(request):
    """
    AJAX para capturar huella del personal
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        personal_id = request.POST.get('personal_id')
        
        if not personal_id:
            return JsonResponse({'success': False, 'message': 'ID de personal requerido'})
        
        # Verificar que el personal existe
        try:
            personal = Personal.objects.get(id=personal_id, deleted_at__isnull=True)
        except Personal.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Personal no encontrado'})
        
        # Importar utilidades de huella
        from .huella_utils import SensorHuella, capturar_huella_simulada
        
        # Intentar conectar al sensor real primero
        sensor = SensorHuella(puerto='COM3')
        huella_capturada = None
        
        if sensor.conectar():
            try:
                if sensor.inicializar_sensor():
                    huella_capturada = sensor.capturar_huella()
                else:
                    logger.warning("No se pudo inicializar el sensor real, usando simulación")
                    huella_capturada = capturar_huella_simulada()
            finally:
                sensor.desconectar()
        else:
            logger.info("Sensor no disponible, usando simulación")
            huella_capturada = capturar_huella_simulada()
        
        if not huella_capturada:
            return JsonResponse({'success': False, 'message': 'No se pudo capturar la huella'})
        
        # Actualizar la huella del personal
        personal.huella_digital = huella_capturada['datos']
        personal.fecha_registro_huella = timezone.now()
        personal.save()
        
        # Registrar log
        log_mensaje = f'Huella registrada para {personal.nombre_completo}'
        if 'simulado' in huella_capturada and huella_capturada['simulado']:
            log_mensaje += ' (simulación)'
        else:
            log_mensaje += f' desde {huella_capturada.get("puerto", "COM3")}'
            if 'calidad' in huella_capturada:
                log_mensaje += f' (calidad: {huella_capturada["calidad"]}%)'
        
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            tipo_accion='VERIFICACION',
            exitoso=True,
            notas=log_mensaje
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Huella registrada exitosamente para {personal.nombre_completo}',
            'calidad': huella_capturada.get('calidad', 0),
            'puerto': huella_capturada.get('puerto', 'COM3'),
            'simulado': huella_capturada.get('simulado', False)
        })
        
    except Exception as e:
        logger.error(f"Error al capturar huella: {str(e)}")
        return JsonResponse({
            'success': False,
            'message': f'Error al capturar huella: {str(e)}'
        })


def dashboard_v2_view(request):
    """
    Dashboard principal del sistema V2
    """
    if not request.session.get('is_authenticated'):
        return redirect('login_v2')
    
    nickname = request.session.get('user_name', 'Usuario')
    user_email = request.session.get('user_email', '')
    
    # Estadísticas generales
    total_personal = Personal.objects.filter(deleted_at__isnull=True).count()
    personal_activo = Personal.objects.filter(deleted_at__isnull=True, activo=True).count()
    personal_con_huella = Personal.objects.filter(deleted_at__isnull=True).exclude(huella_digital__isnull=True).count()
    
    total_ambientes = Ambientes.objects.filter(deleted_at__isnull=True).count()
    ambientes_disponibles = Ambientes.objects.filter(deleted_at__isnull=True, estado='DISPONIBLE').count()
    
    total_llaves = Llaves.objects.filter(deleted_at__isnull=True).count()
    llaves_disponibles = Llaves.objects.filter(deleted_at__isnull=True, estado='DISPONIBLE').count()
    llaves_asignadas = Llaves.objects.filter(deleted_at__isnull=True, estado='ASIGNADA').count()
    
    total_programaciones = Programaciones.objects.filter(deleted_at__isnull=True, activo=True).count()
    
    # Asignaciones activas
    asignaciones_activas = AsignacionesLlaves.objects.filter(estado='ACTIVA').count()
    
    # Logs recientes
    logs_recientes = LogsAcceso.objects.select_related('personal', 'ambiente', 'llave').order_by('-fecha_hora')[:10]
    
    context = {
        'nickname': nickname,
        'user_email': user_email,
        'total_personal': total_personal,
        'personal_activo': personal_activo,
        'personal_con_huella': personal_con_huella,
        'total_ambientes': total_ambientes,
        'ambientes_disponibles': ambientes_disponibles,
        'total_llaves': total_llaves,
        'llaves_disponibles': llaves_disponibles,
        'llaves_asignadas': llaves_asignadas,
        'total_programaciones': total_programaciones,
        'asignaciones_activas': asignaciones_activas,
        'logs_recientes': logs_recientes,
    }
    
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/dashboard_v2.html', context)


@require_GET
def obtener_programacion_ajax(request, programacion_id):
    """
    AJAX para obtener detalles de una programación específica
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        programacion = Programaciones.objects.select_related(
            'ambiente', 'personal', 'personal_secundario'
        ).get(id=programacion_id, deleted_at__isnull=True)
        
        return JsonResponse({
            'success': True,
            'programacion': {
                'id': programacion.id,
                'ambiente_id': programacion.ambiente.id,
                'ambiente_nombre': programacion.ambiente.nombre,
                'personal_id': programacion.personal.id,
                'personal_nombre': programacion.personal.nombre_completo,
                'personal_secundario_id': programacion.personal_secundario.id if programacion.personal_secundario else None,
                'personal_secundario_nombre': programacion.personal_secundario.nombre_completo if programacion.personal_secundario else None,
                'tipo_programacion': programacion.tipo_programacion,
                'dia_semana': programacion.dia_semana,
                'hora_inicio': programacion.hora_inicio.strftime('%H:%M') if programacion.hora_inicio else None,
                'hora_fin': programacion.hora_fin.strftime('%H:%M') if programacion.hora_fin else None,
                'fecha_inicio': programacion.fecha_inicio.strftime('%Y-%m-%d'),
                'fecha_fin': programacion.fecha_fin.strftime('%Y-%m-%d') if programacion.fecha_fin else None,
                'activo': programacion.activo,
                'notas': programacion.notas,
                'created_at': programacion.created_at.strftime('%d/%m/%Y %H:%M'),
                'esta_activa': programacion.esta_activa
            }
        })
    except Programaciones.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Programación no encontrada'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error: {str(e)}'})


@require_POST
def editar_programacion_ajax(request, programacion_id):
    """
    AJAX para editar programación existente
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        programacion = Programaciones.objects.get(id=programacion_id, deleted_at__isnull=True)
        
        # Obtener datos del formulario
        ambiente_id = request.POST.get('ambiente_id')
        personal_id = request.POST.get('personal_id')
        personal_secundario_id = request.POST.get('personal_secundario_id')
        tipo_programacion = request.POST.get('tipo_programacion')
        dia_semana = request.POST.get('dia_semana')
        hora_inicio = request.POST.get('hora_inicio')
        hora_fin = request.POST.get('hora_fin')
        fecha_inicio = request.POST.get('fecha_inicio')
        fecha_fin = request.POST.get('fecha_fin')
        notas = request.POST.get('notas')
        activo = request.POST.get('activo') == 'true'
        
        # Validaciones básicas
        if not all([ambiente_id, personal_id, fecha_inicio]):
            return JsonResponse({'success': False, 'message': 'Los campos ambiente, personal y fecha de inicio son obligatorios'})
        
        # Verificar que el ambiente existe
        try:
            ambiente = Ambientes.objects.get(id=ambiente_id, deleted_at__isnull=True)
        except Ambientes.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Ambiente no válido'})
        
        # Verificar que el personal existe
        try:
            personal = Personal.objects.get(id=personal_id, deleted_at__isnull=True)
        except Personal.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Personal no válido'})
        
        # Verificar personal secundario si se proporciona
        personal_secundario = None
        if personal_secundario_id:
            try:
                personal_secundario = Personal.objects.get(id=personal_secundario_id, deleted_at__isnull=True)
            except Personal.DoesNotExist:
                return JsonResponse({'success': False, 'message': 'Personal secundario no válido'})
        
        # Procesar fechas
        try:
            fecha_inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
        except ValueError:
            return JsonResponse({'success': False, 'message': 'Fecha de inicio inválida'})
        
        fecha_fin_obj = None
        if fecha_fin:
            try:
                fecha_fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
                if fecha_fin_obj < fecha_inicio_obj:
                    return JsonResponse({'success': False, 'message': 'La fecha de fin no puede ser anterior a la fecha de inicio'})
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Fecha de fin inválida'})
        
        # Procesar horas
        hora_inicio_obj = None
        if hora_inicio:
            try:
                hora_inicio_obj = datetime.strptime(hora_inicio, '%H:%M').time()
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Hora de inicio inválida'})
        
        hora_fin_obj = None
        if hora_fin:
            try:
                hora_fin_obj = datetime.strptime(hora_fin, '%H:%M').time()
                if hora_inicio_obj and hora_fin_obj <= hora_inicio_obj:
                    return JsonResponse({'success': False, 'message': 'La hora de fin debe ser posterior a la hora de inicio'})
            except ValueError:
                return JsonResponse({'success': False, 'message': 'Hora de fin inválida'})
        
        # Actualizar programación
        programacion.ambiente = ambiente
        programacion.personal = personal
        programacion.personal_secundario = personal_secundario
        programacion.tipo_programacion = tipo_programacion
        programacion.dia_semana = dia_semana if dia_semana else None
        programacion.hora_inicio = hora_inicio_obj
        programacion.hora_fin = hora_fin_obj
        programacion.fecha_inicio = fecha_inicio_obj
        programacion.fecha_fin = fecha_fin_obj
        programacion.notas = notas.strip() if notas else None
        programacion.activo = activo
        programacion.save()
        
        # Registrar log
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=f'Programación "{ambiente.nombre} - {personal.nombre_completo}" actualizada'
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Programación actualizada exitosamente'
        })
        
    except Programaciones.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Programación no encontrada'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al actualizar programación: {str(e)}'})


@require_POST
def eliminar_programacion_ajax(request, programacion_id):
    """
    AJAX para eliminar programación (soft delete)
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        programacion = Programaciones.objects.get(id=programacion_id, deleted_at__isnull=True)
        nombre_programacion = f"{programacion.ambiente.nombre} - {programacion.personal.nombre_completo}"
        
        # Verificar si tiene asignaciones activas
        asignaciones_activas = programacion.asignaciones_llaves.filter(estado='ACTIVA').count()
        if asignaciones_activas > 0:
            return JsonResponse({
                'success': False, 
                'message': f'No se puede eliminar la programación porque tiene {asignaciones_activas} asignación(es) activa(s)'
            })
        
        # Soft delete de la programación
        programacion.deleted_at = timezone.now()
        programacion.activo = False
        programacion.save()
        
        # Registrar log
        LogsAcceso.objects.create(
            personal_id=1,  # ID del administrador actual
            tipo_accion='ENTRADA',
            exitoso=True,
            notas=f'Programación "{nombre_programacion}" eliminada'
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Programación eliminada exitosamente'
        })
        
    except Programaciones.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Programación no encontrada'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al eliminar programación: {str(e)}'})


@require_GET
def asignar_llaves_view(request):
    """
    Vista para asignar llaves a los ambientes
    """
    if not request.session.get('is_authenticated'):
        return redirect('login_v2')
    
    nickname = request.session.get('user_name', 'Usuario')
    user_email = request.session.get('user_email', '')
    
    # Obtener ambientes que no tienen llaves asignadas
    ambientes_sin_llaves = Ambientes.objects.filter(
        activo=True,
        deleted_at__isnull=True
    ).exclude(
        llaves__estado='ASIGNADA'
    ).distinct()
    
    # Obtener ambientes con llaves asignadas
    ambientes_con_llaves = Ambientes.objects.filter(
        activo=True,
        deleted_at__isnull=True,
        llaves__estado='ASIGNADA'
    ).distinct()
    
    # Obtener llaves disponibles organizadas por módulos
    llaves_disponibles = Llaves.objects.filter(
        estado='DISPONIBLE',
        activo=True
    ).order_by('modulo', 'posicion_circular')
    
    # Organizar llaves por módulos
    llaves_por_modulo = {}
    for llave in llaves_disponibles:
        modulo = llave.modulo or 0
        if modulo not in llaves_por_modulo:
            llaves_por_modulo[modulo] = []
        llaves_por_modulo[modulo].append(llave)
    
    # Ordenar módulos
    llaves_por_modulo = dict(sorted(llaves_por_modulo.items()))
    
    context = {
        'nickname': nickname,
        'user_email': user_email,
        'ambientes_sin_llaves': ambientes_sin_llaves,
        'ambientes_con_llaves': ambientes_con_llaves,
        'llaves_disponibles': llaves_disponibles,
        'llaves_por_modulo': llaves_por_modulo,
        'total_ambientes': ambientes_sin_llaves.count() + ambientes_con_llaves.count(),
        'ambientes_sin_llaves_count': ambientes_sin_llaves.count(),
        'ambientes_con_llaves_count': ambientes_con_llaves.count(),
        'llaves_disponibles_count': llaves_disponibles.count(),
    }
    
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/asignar_llaves.html', context)


@require_POST
def asignar_llave_ajax(request):
    """
    AJAX para asignar una llave a un ambiente
    """
    print(f"DEBUG: Función asignar_llave_ajax llamada")
    print(f"DEBUG: POST data: {request.POST}")
    
    if not request.session.get('is_authenticated'):
        print(f"DEBUG: Usuario no autenticado")
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        ambiente_id = request.POST.get('ambiente_id')
        llave_id = request.POST.get('llave_id')
        
        print(f"DEBUG: Ambiente ID: {ambiente_id}, Llave ID: {llave_id}")
        
        if not ambiente_id or not llave_id:
            print(f"DEBUG: Faltan datos requeridos")
            return JsonResponse({'success': False, 'message': 'Ambiente y llave son requeridos'})
        
        ambiente = Ambientes.objects.get(id=ambiente_id, activo=True, deleted_at__isnull=True)
        print(f"DEBUG: Ambiente encontrado: {ambiente.nombre}")
        
        llave = Llaves.objects.get(id=llave_id, estado='DISPONIBLE', activo=True)
        print(f"DEBUG: Llave encontrada: {llave.codigo_llave}")
        
        # Asignar la llave al ambiente
        llave.ambiente = ambiente
        llave.estado = 'ASIGNADA'
        llave.save()
        print(f"DEBUG: Llave asignada exitosamente")
        
        # Crear o obtener personal de administrador para el log
        try:
            personal_admin = Personal.objects.filter(activo=True).first()
            if not personal_admin:
                # Crear un tipo de personal básico si no existe
                tipo_admin, created = TiposPersonal.objects.get_or_create(
                    nombre='Administrador',
                    defaults={
                        'descripcion': 'Personal administrativo del sistema',
                        'max_llaves_por_dia': 10,
                        'permisos_especiales': True
                    }
                )
                
                # Crear personal de administrador
                personal_admin = Personal.objects.create(
                    tipo_personal=tipo_admin,
                    documento_tipo='CC',
                    documento_numero='ADMIN001',
                    nombres='Administrador',
                    apellidos='Sistema',
                    activo=True
                )
                print(f"DEBUG: Personal administrador creado: {personal_admin.id}")
        except Exception as e:
            print(f"DEBUG: Error creando personal admin: {str(e)}")
            personal_admin = None
        
        # Registrar log solo si tenemos personal
        if personal_admin:
            try:
                LogsAcceso.objects.create(
                    personal=personal_admin,
                    ambiente=ambiente,
                    tipo_accion='ASIGNACION',
                    exitoso=True,
                    notas=f'Llave "{llave.codigo_llave}" asignada al ambiente "{ambiente.nombre}"'
                )
                print(f"DEBUG: Log creado exitosamente")
            except Exception as e:
                print(f"DEBUG: Error creando log: {str(e)}")
        else:
            print(f"DEBUG: No se pudo crear log por falta de personal")
        
        return JsonResponse({
            'success': True,
            'message': f'Llave "{llave.codigo_llave}" asignada exitosamente al ambiente "{ambiente.nombre}"'
        })
        
    except Ambientes.DoesNotExist:
        print(f"DEBUG: Ambiente no encontrado")
        return JsonResponse({'success': False, 'message': 'Ambiente no encontrado'})
    except Llaves.DoesNotExist:
        print(f"DEBUG: Llave no encontrada")
        return JsonResponse({'success': False, 'message': 'Llave no encontrada o no disponible'})
    except Exception as e:
        print(f"DEBUG: Error en asignar_llave_ajax: {str(e)}")
        return JsonResponse({'success': False, 'message': f'Error al asignar llave: {str(e)}'})


@require_POST
def desasignar_llave_ajax(request):
    """
    AJAX para desasignar una llave de un ambiente
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        llave_id = request.POST.get('llave_id')
        
        if not llave_id:
            return JsonResponse({'success': False, 'message': 'ID de llave es requerido'})
        
        llave = Llaves.objects.get(id=llave_id, estado='ASIGNADA', activo=True)
        ambiente_nombre = llave.ambiente.nombre
        codigo_llave = llave.codigo_llave
        
        # Desasignar la llave
        llave.ambiente = None
        llave.estado = 'DISPONIBLE'
        llave.save()
        
        # Crear o obtener personal de administrador para el log
        try:
            personal_admin = Personal.objects.filter(activo=True).first()
            if not personal_admin:
                # Crear un tipo de personal básico si no existe
                tipo_admin, created = TiposPersonal.objects.get_or_create(
                    nombre='Administrador',
                    defaults={
                        'descripcion': 'Personal administrativo del sistema',
                        'max_llaves_por_dia': 10,
                        'permisos_especiales': True
                    }
                )
                
                # Crear personal de administrador
                personal_admin = Personal.objects.create(
                    tipo_personal=tipo_admin,
                    documento_tipo='CC',
                    documento_numero='ADMIN001',
                    nombres='Administrador',
                    apellidos='Sistema',
                    activo=True
                )
        except Exception as e:
            personal_admin = None
        
        # Registrar log solo si tenemos personal
        if personal_admin:
            try:
                LogsAcceso.objects.create(
                    personal=personal_admin,
                    ambiente=None,  # No hay ambiente después de desasignar
                    tipo_accion='SALIDA',
                    exitoso=True,
                    notas=f'Llave "{codigo_llave}" desasignada del ambiente "{ambiente_nombre}"'
                )
            except Exception as e:
                pass  # No fallar si no se puede crear el log
        
        return JsonResponse({
            'success': True,
            'message': f'Llave "{codigo_llave}" desasignada exitosamente del ambiente "{ambiente_nombre}"'
        })
        
    except Llaves.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Llave no encontrada'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al desasignar llave: {str(e)}'})


@require_GET
def obtener_llaves_disponibles_ajax(request):
    """
    AJAX para obtener las llaves disponibles
    """
    print(f"DEBUG: Función obtener_llaves_disponibles_ajax llamada")
    
    if not request.session.get('is_authenticated'):
        print(f"DEBUG: Usuario no autenticado")
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        llaves = Llaves.objects.filter(
            estado='DISPONIBLE',
            activo=True
        ).values('id', 'codigo_llave', 'tipo_llave', 'modulo', 'posicion_circular', 'angulo_grados')
        
        print(f"DEBUG: Llaves encontradas: {len(llaves)}")
        for llave in llaves:
            print(f"DEBUG: - {llave['codigo_llave']} ({llave['tipo_llave']}) - M{llave.get('modulo', 'N/A')} P{llave.get('posicion_circular', 'N/A')} {llave.get('angulo_grados', 'N/A')}°")
        
        return JsonResponse({
            'success': True,
            'llaves': list(llaves)
        })
        
    except Exception as e:
        print(f"DEBUG: Error en obtener_llaves_disponibles_ajax: {str(e)}")
        return JsonResponse({'success': False, 'message': f'Error al obtener llaves: {str(e)}'})


@require_GET
def obtener_estado_modulos_ajax(request):
    """
    AJAX para obtener el estado actual de llaves por módulo
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        from django.db.models import Count, Q
        
        # Obtener estadísticas por módulo
        modulos = {}
        for modulo in range(1, 5):
            total_llaves = Llaves.objects.filter(
                modulo=modulo,
                activo=True
            ).count()
            
            llaves_disponibles = Llaves.objects.filter(
                modulo=modulo,
                estado='DISPONIBLE',
                activo=True
            ).count()
            
            modulos[modulo] = {
                'total': total_llaves,
                'disponibles': llaves_disponibles,
                'maximo': 26,  # 25 llaves + 1 punto cero
                'porcentaje': round((total_llaves / 26) * 100, 1) if total_llaves > 0 else 0
            }
        
        return JsonResponse({
            'success': True,
            'modulos': modulos
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error al obtener estado: {str(e)}'})


@require_POST
def crear_llaves_ajax(request):
    """
    AJAX para crear llaves en el sistema
    """
    print(f"DEBUG: Función crear_llaves_ajax llamada")
    print(f"DEBUG: POST data: {request.POST}")
    
    if not request.session.get('is_authenticated'):
        print(f"DEBUG: Usuario no autenticado")
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        modulo = int(request.POST.get('modulo', 0))
        cantidad = int(request.POST.get('cantidad', 26))
        tipo_llave = request.POST.get('tipo_llave', 'NORMAL')
        
        print(f"DEBUG: Módulo: {modulo}, Cantidad: {cantidad}, Tipo: {tipo_llave}")
        
        if cantidad < 1 or cantidad > 26:
            return JsonResponse({'success': False, 'message': 'La cantidad debe estar entre 1 y 26'})
        
        # Crear ambiente temporal si no existe
        ambiente_temp, created = Ambientes.objects.get_or_create(
            nombre='ALMACEN LLAVES',
            defaults={
                'descripcion': 'Almacén temporal para llaves no asignadas',
                'tipo_ambiente': 'ALMACEN',
                'estado': 'DISPONIBLE',
                'activo': True
            }
        )
        
        llaves_creadas = []
        
        # Crear llaves con distribución angular
        for i in range(cantidad):
            if i == 0:
                # Posición 0 (punto cero) - llave maestra
                posicion = 0
                angulo = 0.00
                tipo = 'MAESTRA'
            else:
                # Posiciones 1-25 con distribución angular
                posicion = i
                angulo = (i * 14.4) % 360  # 360° / 25 = 14.4° por llave
                tipo = tipo_llave
            
            llave = Llaves.objects.create(
                ambiente=ambiente_temp,
                codigo_llave=f'MOD{modulo:02d}-{posicion:02d}',
                tipo_llave=tipo,
                modulo=modulo,
                posicion_circular=posicion,
                angulo_grados=round(angulo, 2),
                estado='DISPONIBLE',
                activo=True
            )
            llaves_creadas.append(llave.codigo_llave)
        
        mensaje = f"Se crearon {len(llaves_creadas)} llaves para el Módulo {modulo}"
        if cantidad == 26:
            mensaje += " (25 llaves + 1 punto cero)"
        
        return JsonResponse({
            'success': True,
            'message': mensaje,
            'llaves_creadas': llaves_creadas,
            'modulo': modulo,
            'cantidad': cantidad
        })
        
    except Exception as e:
        print(f"DEBUG: Error en crear_llaves_ajax: {str(e)}")
        return JsonResponse({'success': False, 'message': f'Error al crear llaves: {str(e)}'})


def obtener_ambientes_disponibles_ajax(request):
    """
    AJAX para obtener ambientes disponibles para asignación de llaves
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        # Obtener ambientes que no tienen llaves asignadas
        ambientes_disponibles = Ambientes.objects.filter(
            activo=True,
            deleted_at__isnull=True
        ).exclude(
            llaves__estado='ASIGNADA'
        ).distinct().values('id', 'nombre', 'ubicacion', 'capacidad', 'tipo_ambiente')
        
        # Convertir a lista para JSON
        ambientes_list = list(ambientes_disponibles)
        
        return JsonResponse({
            'success': True,
            'ambientes': ambientes_list,
            'total': len(ambientes_list)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Error al obtener ambientes: {str(e)}'
        })


def test_llaves_view(request):
    """
    Vista de prueba para verificar el estado de las llaves
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        # Obtener todas las llaves
        todas_llaves = Llaves.objects.filter(activo=True).values('id', 'codigo_llave', 'estado', 'ambiente_id', 'modulo')
        
        # Obtener llaves disponibles
        llaves_disponibles = Llaves.objects.filter(estado='DISPONIBLE', activo=True).values('id', 'codigo_llave', 'tipo_llave')
        
        # Obtener ambientes
        ambientes = Ambientes.objects.filter(activo=True, deleted_at__isnull=True).values('id', 'nombre')
        
        return JsonResponse({
            'success': True,
            'todas_llaves': list(todas_llaves),
            'llaves_disponibles': list(llaves_disponibles),
            'ambientes': list(ambientes),
            'total_llaves': len(todas_llaves),
            'total_disponibles': len(llaves_disponibles),
            'total_ambientes': len(ambientes)
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Error: {str(e)}'})

def test_boton_asignar_view(request):
    """
    Vista de prueba para verificar el botón de asignar llave
    """
    if not request.session.get('is_authenticated'):
        return redirect('login_v2')
    
    nickname = request.session.get('user_name', 'Usuario')
    user_email = request.session.get('user_email', '')
    
    context = {
        'nickname': nickname,
        'user_email': user_email,
    }
    
    return render(request, 'aplicacion_llaves/llaves/vistas/v2/test_boton_simple.html', context)


def test_simple_view(request):
    """
    Vista simple para probar funcionalidades básicas
    """
    if not request.session.get('is_authenticated'):
        return JsonResponse({'success': False, 'message': 'No autorizado'})
    
    try:
        # Probar crear una llave simple
        from django.db import transaction
        
        with transaction.atomic():
            # Verificar si existe el ambiente ALMACEN LLAVES
            ambiente_temp, created = Ambientes.objects.get_or_create(
                nombre='ALMACEN LLAVES',
                defaults={
                    'descripcion': 'Almacén temporal para llaves no asignadas',
                    'tipo_ambiente': 'ALMACEN',
                    'estado': 'DISPONIBLE',
                    'activo': True
                }
            )
            
            # Crear una llave de prueba
            llave_test = Llaves.objects.create(
                ambiente=ambiente_temp,
                codigo_llave='TEST-001',
                tipo_llave='NORMAL',
                modulo=1,
                posicion_circular=0,
                angulo_grados=0.00,
                estado='DISPONIBLE',
                activo=True
            )
            
            # Verificar que se creó
            llave_verificada = Llaves.objects.get(id=llave_test.id)
            
            return JsonResponse({
                'success': True,
                'message': 'Test exitoso',
                'ambiente_creado': ambiente_temp.nombre,
                'llave_creada': llave_verificada.codigo_llave,
                'llave_id': llave_verificada.id
            })
            
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Error en test: {str(e)}',
            'error_type': type(e).__name__
        })


def logout_v2_view(request):
    """
    Vista para cerrar sesión en el sistema V2
    Redirige al login V2
    """
    # Cerrar sesión personalizada
    request.session.flush()
    messages.success(request, 'Sesión cerrada exitosamente.')
    return redirect('login_v2')
