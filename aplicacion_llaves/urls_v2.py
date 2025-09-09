# -*- coding: utf-8 -*-
"""
URLs para el Sistema de Gestión de Llaves V2
"""

from django.urls import path
from . import views_v2

urlpatterns = [
    # Login V2
    path('login/', views_v2.login_v2_view, name='login_v2'),
    
    # Logout V2
    path('logout/', views_v2.logout_v2_view, name='logout_v2'),
    
    # Dashboard V2
    path('dashboard-v2/', views_v2.dashboard_v2_view, name='dashboard_v2'),
    
    # Gestión de Ambientes
    path('consultar-ambientes/', views_v2.consultar_ambientes_view, name='consultar_ambientes'),
    path('agregar-ambiente/ajax/', views_v2.agregar_ambiente_ajax, name='agregar_ambiente_ajax'),
    path('verificar-llaves-en-uso/ajax/', views_v2.verificar_llaves_en_uso_ajax, name='verificar_llaves_en_uso_ajax'),
    path('obtener-ambiente/<int:ambiente_id>/ajax/', views_v2.obtener_ambiente_ajax, name='obtener_ambiente_ajax'),
    path('editar-ambiente/<int:ambiente_id>/ajax/', views_v2.editar_ambiente_ajax, name='editar_ambiente_ajax'),
    path('eliminar-ambiente/<int:ambiente_id>/ajax/', views_v2.eliminar_ambiente_ajax, name='eliminar_ambiente_ajax'),
    
    # Gestión de Programaciones
    path('consultar-programaciones/', views_v2.consultar_programaciones_view, name='consultar_programaciones'),
    path('agregar-programacion/ajax/', views_v2.agregar_programacion_ajax, name='agregar_programacion_ajax'),
    path('obtener-programacion/<int:programacion_id>/ajax/', views_v2.obtener_programacion_ajax, name='obtener_programacion_ajax'),
    path('editar-programacion/<int:programacion_id>/ajax/', views_v2.editar_programacion_ajax, name='editar_programacion_ajax'),
    path('eliminar-programacion/<int:programacion_id>/ajax/', views_v2.eliminar_programacion_ajax, name='eliminar_programacion_ajax'),
    
    # Gestión de Personal
    path('consultar-personal/', views_v2.consultar_personal_view, name='consultar_personal'),
    path('agregar-personal/ajax/', views_v2.agregar_personal_ajax, name='agregar_personal_ajax'),
    path('capturar-huella-personal/ajax/', views_v2.capture_fingerprint_ajax, name='capture_fingerprint_ajax'),
    path('test-capturar-huella/ajax/', views_v2.test_capture_fingerprint_ajax, name='test_capture_fingerprint_ajax'),
    path('obtener-personal/<int:personal_id>/ajax/', views_v2.obtener_personal_ajax, name='obtener_personal_ajax'),
    path('editar-personal/<int:personal_id>/ajax/', views_v2.editar_personal_ajax, name='editar_personal_ajax'),
    path('eliminar-personal/<int:personal_id>/ajax/', views_v2.eliminar_personal_ajax, name='eliminar_personal_ajax'),
    
    # Gestión de Programaciones
    path('obtener-programacion/<int:programacion_id>/ajax/', views_v2.obtener_programacion_ajax, name='obtener_programacion_ajax'),
    path('editar-programacion/<int:programacion_id>/ajax/', views_v2.editar_programacion_ajax, name='editar_programacion_ajax'),
    path('eliminar-programacion/<int:programacion_id>/ajax/', views_v2.eliminar_programacion_ajax, name='eliminar_programacion_ajax'),
    
    # Gestión de Llaves
    path('asignar-llaves/', views_v2.asignar_llaves_view, name='asignar_llaves'),
    path('asignar-llave/ajax/', views_v2.asignar_llave_ajax, name='asignar_llave_ajax'),
    path('desasignar-llave/ajax/', views_v2.desasignar_llave_ajax, name='desasignar_llave_ajax'),
    path('obtener-llaves-disponibles/ajax/', views_v2.obtener_llaves_disponibles_ajax, name='obtener_llaves_disponibles_ajax'),
    path('obtener-ambientes-disponibles/ajax/', views_v2.obtener_ambientes_disponibles_ajax, name='obtener_ambientes_disponibles_ajax'),
    path('crear-llaves/ajax/', views_v2.crear_llaves_ajax, name='crear_llaves_ajax'),
    path('obtener-estado-modulos/ajax/', views_v2.obtener_estado_modulos_ajax, name='obtener_estado_modulos_ajax'),
    
    # Página de prueba para el botón de huella
    path('test-huella/', views_v2.test_huella_view, name='test_huella'),
    
    # Página de prueba para el modal
    path('test-modal/', views_v2.test_modal_view, name='test_modal'),
    
    # Vista de prueba para llaves
    path('test-llaves/', views_v2.test_llaves_view, name='test_llaves'),
    
    # Vista de prueba simple
    path('test-simple/', views_v2.test_simple_view, name='test_simple'),
    
    # Vista de prueba para el botón de asignar llave
    path('test-boton-asignar/', views_v2.test_boton_asignar_view, name='test_boton_asignar'),
]
