from rest_framework.routers import DefaultRouter
from .api_views import (
    DeudaViewSet, CuotaViewSet, AcuerdoPagoViewSet, 
    EgresoViewSet
)

app_name = 'cartera'

router = DefaultRouter()
router.register(r'deudas', DeudaViewSet, basename='api_deuda')
router.register(r'cuotas', CuotaViewSet, basename='api_cuota')
router.register(r'acuerdos-pago', AcuerdoPagoViewSet, basename='api_acuerdo_pago')
router.register(r'egresos', EgresoViewSet, basename='api_egreso')

urlpatterns = router.urls