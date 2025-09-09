
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

def redirect_to_v2_login(request):
    """Redirigir la raíz al login del sistema V2"""
    return redirect('/v2/login/')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', redirect_to_v2_login),  # Redirigir raíz al login V2
    path('v2/', include('aplicacion_llaves.urls_v2')),  # Sistema V2
    path('old/', include('aplicacion_llaves.urls')),  # Sistema original (por si acaso)
]

# Configuración para archivos media en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
