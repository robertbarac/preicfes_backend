from rest_framework.routers import DefaultRouter
from .api_views import (
    AlumnoViewSet, GrupoViewSet, ClaseViewSet, MateriaViewSet,
    AsistenciaViewSet, NotaViewSet, InasistenciaViewSet
)

router = DefaultRouter()
router.register(r'alumnos', AlumnoViewSet, basename='api_alumno')
router.register(r'grupos', GrupoViewSet, basename='api_grupo')
router.register(r'clases', ClaseViewSet, basename='api_clase')
router.register(r'materias', MateriaViewSet, basename='api_materia')
router.register(r'asistencias', AsistenciaViewSet, basename='api_asistencia')
router.register(r'notas', NotaViewSet, basename='api_nota')
router.register(r'inasistencias', InasistenciaViewSet, basename='api_inasistencia')

urlpatterns = router.urls