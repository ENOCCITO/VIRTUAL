# -*- coding: utf-8 -*-
"""
Modelos para el Sistema de Gestión de Llaves V2
Base de datos: sistema_llaves_v2
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import json


class TiposPersonal(models.Model):
    """Tipos de personal con diferentes permisos y límites"""
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField(blank=True, null=True)
    max_llaves_por_dia = models.IntegerField(default=1, validators=[MinValueValidator(0)])
    permisos_especiales = models.BooleanField(default=False)
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'tipos_personal'
        verbose_name = 'Tipo de Personal'
        verbose_name_plural = 'Tipos de Personal'

    def __str__(self):
        return self.nombre


class Personal(models.Model):
    """Personal del sistema con información completa"""
    GENERO_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Femenino'),
        ('O', 'Otro'),
    ]
    
    tipo_personal = models.ForeignKey(TiposPersonal, on_delete=models.PROTECT)
    documento_tipo = models.CharField(max_length=10)
    documento_numero = models.CharField(max_length=20, unique=True)
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    direccion = models.TextField(blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    genero = models.CharField(max_length=1, choices=GENERO_CHOICES, blank=True, null=True)
    huella_digital = models.BinaryField(blank=True, null=True)  # LONGBLOB
    fecha_registro_huella = models.DateTimeField(blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_contratacion = models.DateField(blank=True, null=True)
    fecha_terminacion = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'personal'
        verbose_name = 'Personal'
        verbose_name_plural = 'Personal'
        indexes = [
            models.Index(fields=['documento_tipo', 'documento_numero']),
            models.Index(fields=['activo']),
            models.Index(fields=['tipo_personal']),
            models.Index(fields=['nombres', 'apellidos']),
        ]

    def __str__(self):
        return f"{self.nombres} {self.apellidos} - {self.documento_numero}"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

    @property
    def tiene_huella(self):
        return self.huella_digital is not None

    @property
    def llaves_activas(self):
        return self.asignaciones_llaves.filter(estado='ACTIVA').count()

    def puede_recibir_llave(self):
        """Verifica si el personal puede recibir más llaves según su tipo"""
        if self.tipo_personal.permisos_especiales:
            return True  # Personal con permisos especiales no tiene límite
        return self.llaves_activas < self.tipo_personal.max_llaves_por_dia


class Ambientes(models.Model):
    """Ambientes o espacios físicos del sistema"""
    ESTADO_CHOICES = [
        ('DISPONIBLE', 'Disponible'),
        ('INACTIVO', 'Inactivo'),
        ('MANTENIMIENTO', 'En Mantenimiento'),
        ('OCUPADO', 'Ocupado'),
    ]
    
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField(blank=True, null=True)
    tipo_ambiente = models.CharField(max_length=100, blank=True, null=True)
    capacidad = models.IntegerField(blank=True, null=True)
    ubicacion = models.CharField(max_length=255, blank=True, null=True)
    piso = models.CharField(max_length=10, blank=True, null=True)
    edificio = models.CharField(max_length=100, blank=True, null=True)
    area = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    equipamiento = models.TextField(blank=True, null=True)
    observaciones = models.TextField(blank=True, null=True)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='DISPONIBLE')
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'ambientes'
        verbose_name = 'Ambiente'
        verbose_name_plural = 'Ambientes'
        indexes = [
            models.Index(fields=['estado']),
            models.Index(fields=['activo']),
            models.Index(fields=['tipo_ambiente']),
            models.Index(fields=['nombre']),
        ]

    def __str__(self):
        return self.nombre

    @property
    def llaves_disponibles(self):
        return self.llaves.filter(estado='DISPONIBLE', activo=True).count()

    @property
    def llaves_asignadas(self):
        return self.llaves.filter(estado='ASIGNADA', activo=True).count()


class Llaves(models.Model):
    """Llaves físicas asociadas a ambientes"""
    TIPO_LLAVE_CHOICES = [
        ('MAESTRA', 'Llave Maestra'),
        ('NORMAL', 'Llave Normal'),
        ('EMERGENCIA', 'Llave de Emergencia'),
    ]
    
    ESTADO_CHOICES = [
        ('DISPONIBLE', 'Disponible'),
        ('ASIGNADA', 'Asignada'),
        ('PERDIDA', 'Perdida'),
        ('MANTENIMIENTO', 'En Mantenimiento'),
    ]
    
    ambiente = models.ForeignKey(Ambientes, on_delete=models.PROTECT, related_name='llaves', null=True, blank=True)
    codigo_llave = models.CharField(max_length=50, unique=True)
    tipo_llave = models.CharField(max_length=15, choices=TIPO_LLAVE_CHOICES, default='NORMAL')
    numero_tambor = models.IntegerField(blank=True, null=True)
    numero_slot = models.IntegerField(blank=True, null=True)
    # Campos para distribución circular
    modulo = models.IntegerField(choices=[(1, 'Módulo 1'), (2, 'Módulo 2'), (3, 'Módulo 3'), (4, 'Módulo 4')], blank=True, null=True)
    posicion_circular = models.IntegerField(blank=True, null=True, help_text='Posición en el círculo (0-25, donde 0 es el punto cero)')
    angulo_grados = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text='Ángulo en grados (0-360)')
    descripcion = models.TextField(blank=True, null=True)
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='DISPONIBLE')
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'llaves'
        verbose_name = 'Llave'
        verbose_name_plural = 'Llaves'
        indexes = [
            models.Index(fields=['codigo_llave']),
            models.Index(fields=['estado']),
            models.Index(fields=['ambiente']),
        ]

    def __str__(self):
        if self.ambiente:
            return f"{self.codigo_llave} - {self.ambiente.nombre}"
        else:
            return f"{self.codigo_llave} - Sin asignar"

    @property
    def asignacion_activa(self):
        return self.asignaciones_llaves.filter(estado='ACTIVA').first()


class Programaciones(models.Model):
    """Programaciones de uso de ambientes"""
    TIPO_PROGRAMACION_CHOICES = [
        ('DIA_COMPLETO', 'Día Completo'),
        ('MEDIO_DIA', 'Medio Día'),
        ('HORARIO_ESPECIFICO', 'Horario Específico'),
    ]
    
    DIA_SEMANA_CHOICES = [
        ('LUNES', 'Lunes'),
        ('MARTES', 'Martes'),
        ('MIERCOLES', 'Miércoles'),
        ('JUEVES', 'Jueves'),
        ('VIERNES', 'Viernes'),
        ('SABADO', 'Sábado'),
        ('DOMINGO', 'Domingo'),
    ]
    
    ambiente = models.ForeignKey(Ambientes, on_delete=models.PROTECT)
    personal = models.ForeignKey(Personal, on_delete=models.PROTECT, related_name='programaciones_principal')
    personal_secundario = models.ForeignKey(Personal, on_delete=models.SET_NULL, blank=True, null=True, related_name='programaciones_secundario')
    tipo_programacion = models.CharField(max_length=20, choices=TIPO_PROGRAMACION_CHOICES, default='HORARIO_ESPECIFICO')
    dia_semana = models.CharField(max_length=10, choices=DIA_SEMANA_CHOICES, blank=True, null=True)
    hora_inicio = models.TimeField(blank=True, null=True)
    hora_fin = models.TimeField(blank=True, null=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField(blank=True, null=True)
    activo = models.BooleanField(default=True)
    notas = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'programaciones'
        verbose_name = 'Programación'
        verbose_name_plural = 'Programaciones'
        indexes = [
            models.Index(fields=['ambiente']),
            models.Index(fields=['personal']),
            models.Index(fields=['fecha_inicio']),
            models.Index(fields=['activo']),
        ]

    def __str__(self):
        return f"{self.ambiente.nombre} - {self.personal.nombre_completo} - {self.fecha_inicio}"

    @property
    def esta_activa(self):
        """Verifica si la programación está activa en la fecha actual"""
        hoy = timezone.now().date()
        if self.fecha_fin and hoy > self.fecha_fin:
            return False
        return self.activo and hoy >= self.fecha_inicio


class AsignacionesLlaves(models.Model):
    """Asignaciones de llaves a personal"""
    ESTADO_CHOICES = [
        ('ACTIVA', 'Activa'),
        ('DEVUELTA', 'Devuelta'),
        ('VENCIDA', 'Vencida'),
        ('PERDIDA', 'Perdida'),
    ]
    
    llave = models.ForeignKey(Llaves, on_delete=models.PROTECT, related_name='asignaciones_llaves')
    personal = models.ForeignKey(Personal, on_delete=models.PROTECT, related_name='asignaciones_llaves')
    programacion = models.ForeignKey(Programaciones, on_delete=models.SET_NULL, blank=True, null=True)
    fecha_asignacion = models.DateTimeField(auto_now_add=True)
    fecha_devolucion = models.DateTimeField(blank=True, null=True)
    fecha_limite = models.DateTimeField(blank=True, null=True)
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='ACTIVA')
    motivo = models.TextField(blank=True, null=True)
    notas = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'asignaciones_llaves'
        verbose_name = 'Asignación de Llave'
        verbose_name_plural = 'Asignaciones de Llaves'
        indexes = [
            models.Index(fields=['llave']),
            models.Index(fields=['personal']),
            models.Index(fields=['estado']),
            models.Index(fields=['fecha_asignacion', 'fecha_devolucion']),
        ]

    def __str__(self):
        return f"{self.llave.codigo_llave} - {self.personal.nombre_completo} - {self.estado}"

    @property
    def esta_vencida(self):
        """Verifica si la asignación está vencida"""
        if self.fecha_limite and timezone.now() > self.fecha_limite:
            return True
        return False

    def devolver(self, notas=""):
        """Marca la asignación como devuelta"""
        self.estado = 'DEVUELTA'
        self.fecha_devolucion = timezone.now()
        self.notas = notas
        self.save()
        
        # Liberar la llave
        self.llave.estado = 'DISPONIBLE'
        self.llave.save()


class LogsAcceso(models.Model):
    """Logs de todas las acciones del sistema"""
    TIPO_ACCION_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'),
        ('ASIGNACION', 'Asignación'),
        ('DEVOLUCION', 'Devolución'),
        ('VERIFICACION', 'Verificación'),
    ]
    
    personal = models.ForeignKey(Personal, on_delete=models.PROTECT)
    ambiente = models.ForeignKey(Ambientes, on_delete=models.SET_NULL, blank=True, null=True)
    llave = models.ForeignKey(Llaves, on_delete=models.SET_NULL, blank=True, null=True)
    tipo_accion = models.CharField(max_length=15, choices=TIPO_ACCION_CHOICES)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    exitoso = models.BooleanField(default=True)
    calidad_huella = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(100)])
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    notas = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'logs_acceso'
        verbose_name = 'Log de Acceso'
        verbose_name_plural = 'Logs de Acceso'
        indexes = [
            models.Index(fields=['personal']),
            models.Index(fields=['fecha_hora']),
            models.Index(fields=['tipo_accion']),
            models.Index(fields=['exitoso']),
        ]

    def __str__(self):
        return f"{self.personal.nombre_completo} - {self.tipo_accion} - {self.fecha_hora}"


class Administradores(models.Model):
    """Administradores del sistema"""
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    huella_digital = models.BinaryField(blank=True, null=True)  # LONGBLOB
    ultima_actualizacion_huella = models.DateTimeField(blank=True, null=True)
    intentos_fallidos = models.IntegerField(default=0)
    cuenta_bloqueada_hasta = models.DateTimeField(blank=True, null=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    last_login = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'administradores'
        verbose_name = 'Administrador'
        verbose_name_plural = 'Administradores'
        indexes = [
            models.Index(fields=['username']),
            models.Index(fields=['email']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.nombres} {self.apellidos} ({self.username})"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

    @property
    def cuenta_bloqueada(self):
        """Verifica si la cuenta está bloqueada"""
        if self.cuenta_bloqueada_hasta and timezone.now() < self.cuenta_bloqueada_hasta:
            return True
        return False


class ConfiguracionesSistema(models.Model):
    """Configuraciones del sistema"""
    TIPO_CHOICES = [
        ('STRING', 'Texto'),
        ('INTEGER', 'Número Entero'),
        ('BOOLEAN', 'Booleano'),
        ('JSON', 'JSON'),
    ]
    
    clave = models.CharField(max_length=100, unique=True)
    valor = models.TextField()
    descripcion = models.TextField(blank=True, null=True)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, default='STRING')
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'configuraciones_sistema'
        verbose_name = 'Configuración del Sistema'
        verbose_name_plural = 'Configuraciones del Sistema'

    def __str__(self):
        return self.clave

    def get_valor(self):
        """Retorna el valor convertido según el tipo"""
        if self.tipo == 'INTEGER':
            return int(self.valor)
        elif self.tipo == 'BOOLEAN':
            return self.valor.lower() in ('true', '1', 'yes', 'on')
        elif self.tipo == 'JSON':
            return json.loads(self.valor)
        return self.valor


class Reportes(models.Model):
    """Reportes generados por el sistema"""
    TIPO_REPORTE_CHOICES = [
        ('ASIGNACIONES', 'Asignaciones'),
        ('ACCESOS', 'Accesos'),
        ('PERSONAL', 'Personal'),
        ('AMBIENTES', 'Ambientes'),
        ('LLAVES', 'Llaves'),
    ]
    
    FORMATO_CHOICES = [
        ('PDF', 'PDF'),
        ('EXCEL', 'Excel'),
        ('CSV', 'CSV'),
    ]
    
    nombre = models.CharField(max_length=200)
    tipo_reporte = models.CharField(max_length=15, choices=TIPO_REPORTE_CHOICES)
    formato = models.CharField(max_length=10, choices=FORMATO_CHOICES, default='PDF')
    fecha_desde = models.DateField(blank=True, null=True)
    fecha_hasta = models.DateField(blank=True, null=True)
    filtros = models.JSONField(blank=True, null=True)
    ruta_archivo = models.CharField(max_length=500, blank=True, null=True)
    tamaño_archivo = models.IntegerField(blank=True, null=True)
    generado_por = models.ForeignKey(Administradores, on_delete=models.PROTECT)
    generado_en = models.DateTimeField(auto_now_add=True)
    descargas = models.IntegerField(default=0)

    class Meta:
        db_table = 'reportes'
        verbose_name = 'Reporte'
        verbose_name_plural = 'Reportes'
        indexes = [
            models.Index(fields=['tipo_reporte']),
            models.Index(fields=['generado_en']),
            models.Index(fields=['generado_por']),
        ]

    def __str__(self):
        return f"{self.nombre} - {self.tipo_reporte}"


# =====================================================
# MÉTODOS DE UTILIDAD
# =====================================================

def crear_asignacion_llave(llave_id, personal_id, programacion_id=None, motivo="", horas_limite=24):
    """
    Crea una asignación de llave con validaciones
    """
    from django.db import transaction
    
    with transaction.atomic():
        # Verificar que la llave esté disponible
        llave = Llaves.objects.select_for_update().get(id=llave_id)
        if llave.estado != 'DISPONIBLE' or not llave.activo:
            raise ValueError('La llave no está disponible')
        
        # Verificar que el personal esté activo
        personal = Personal.objects.get(id=personal_id)
        if not personal.activo or personal.deleted_at:
            raise ValueError('El personal no está activo')
        
        # Verificar límite de llaves según tipo de personal
        if not personal.puede_recibir_llave():
            raise ValueError('El personal ha alcanzado el límite de llaves asignadas')
        
        # Crear la asignación
        asignacion = AsignacionesLlaves.objects.create(
            llave=llave,
            personal=personal,
            programacion_id=programacion_id,
            fecha_limite=timezone.now() + timezone.timedelta(hours=horas_limite),
            motivo=motivo
        )
        
        # Actualizar estado de la llave
        llave.estado = 'ASIGNADA'
        llave.save()
        
        # Registrar log
        LogsAcceso.objects.create(
            personal=personal,
            llave=llave,
            tipo_accion='ASIGNACION',
            exitoso=True,
            notas=motivo
        )
        
        return asignacion


def devolver_llave(asignacion_id, notas=""):
    """
    Marca una asignación como devuelta
    """
    from django.db import transaction
    
    with transaction.atomic():
        asignacion = AsignacionesLlaves.objects.select_for_update().get(id=asignacion_id)
        
        if asignacion.estado != 'ACTIVA':
            raise ValueError('La asignación no está activa')
        
        # Marcar como devuelta
        asignacion.devolver(notas)
        
        # Registrar log
        LogsAcceso.objects.create(
            personal=asignacion.personal,
            llave=asignacion.llave,
            tipo_accion='DEVOLUCION',
            exitoso=True,
            notas=notas
        )
        
        return asignacion
