from django.urls import path
from django.contrib.auth.views import LogoutView, PasswordChangeView
from .views import (
    CustomLoginView, ProfesorListView, ProfesorDetailView, 
    GenerarCertificadoTrabajoView, cambiar_contraseña
)
from .views.certificado_trabajo_form import CertificadoTrabajoFormView
from .api_views import UsuarioViewSet
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

router = DefaultRouter()
router.register(r'api/usuarios', UsuarioViewSet, basename='api_usuario')


urlpatterns = [
    path(
        'login/', 
        CustomLoginView.as_view(template_name="usuarios/login.html"),
        name="login"
    ),
    path(
        'logout/',
        LogoutView.as_view(),
        # template_name="users/login.html"
        name='logout'
    ),
    path(
        'profesores/',
        ProfesorListView.as_view(),
        name='profesor_list'
    ),
    path(
        'profesores/<int:pk>/',
        ProfesorDetailView.as_view(),
        name='profesor_detail'
    ),
    path(
        'cambiar-contrasena/',
        cambiar_contraseña,
        name='cambiar_contraseña'
    ),
    path(
        'profesores/<int:profesor_id>/certificado-trabajo/form/',
        CertificadoTrabajoFormView.as_view(),
        name='certificado_trabajo_form'
    ),
    path(
        'profesores/<int:profesor_id>/certificado-trabajo/',
        GenerarCertificadoTrabajoView.as_view(),
        name='generar_certificado_trabajo'
    ),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
] + router.urls
