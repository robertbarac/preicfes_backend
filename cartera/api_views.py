from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Sum, Q
from .models import Deuda, Cuota, AcuerdoPago, Egreso
from .serializers import (
    DeudaSerializer, CuotaSerializer, GenerarCuotasSerializer,
    AcuerdoPagoSerializer, EgresoSerializer, DeudaUpdateSerializer
)
from .utils import generar_fechas_pago, calcular_fecha_inicio_inteligente
from academico.models import Alumno

class DeudaViewSet(viewsets.ModelViewSet):
    queryset = Deuda.objects.all()
    serializer_class = DeudaSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=['post'], serializer_class=GenerarCuotasSerializer)
    def generar_cuotas(self, request, pk=None):
        deuda = self.get_object()
        serializer = GenerarCuotasSerializer(data=request.data)
        
        if serializer.is_valid():
            # 1. Validaciones previas
            if Cuota.objects.filter(deuda=deuda).exists():
                return Response(
                    {'error': 'Esta deuda ya tiene cuotas generadas.'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 2. Extraer datos
            data = serializer.validated_data
            monto_inicial = data['monto_cuota_inicial']
            fecha_pago_inicial = data['fecha_pago_inicial']
            metodo_pago_inicial = data['metodo_pago_inicial']
            alumno = deuda.alumno
            frecuencia = alumno.frecuencia_pago  # Ahora viene del alumno

            # 3. Crear cuota inicial pagada
            Cuota.objects.create(
                deuda=deuda,
                monto=monto_inicial,
                monto_abonado=monto_inicial,
                fecha_vencimiento=fecha_pago_inicial,
                fecha_pago=fecha_pago_inicial,
                estado='pagada',
                metodo_pago=metodo_pago_inicial
            )
            
            # 4. Preparar cuotas restantes
            deuda.refresh_from_db()
            valor_restante = deuda.saldo_pendiente

            if valor_restante <= 0:
                # Deuda saldada con la inicial
                return Response({
                    'message': 'La deuda ha sido saldada con el pago inicial. No se generaron cuotas adicionales.',
                    'cuotas_generadas': 0
                })

            # 5. Calcular fechas y montos
            fecha_inicio_inteligente = calcular_fecha_inicio_inteligente(fecha_pago_inicial, frecuencia)
            fecha_fin = alumno.fecha_culminacion or (fecha_inicio_inteligente + timezone.timedelta(days=365))
            
            cuotas_a_crear = generar_fechas_pago(fecha_inicio_inteligente, fecha_fin, frecuencia, valor_restante)

            if not cuotas_a_crear:
                return Response({
                    'message': f'Cuota inicial registrada, pero no se pudieron generar cuotas restantes (valor restante: {valor_restante}).',
                    'cuotas_generadas': 0
                }, status=status.HTTP_201_CREATED)

            # 6. Crear cuotas restantes
            nuevas_cuotas = []
            for fecha_vencimiento, monto in cuotas_a_crear:
                nuevas_cuotas.append(Cuota(
                    deuda=deuda,
                    monto=monto,
                    fecha_vencimiento=fecha_vencimiento,
                    estado='emitida'
                ))
            Cuota.objects.bulk_create(nuevas_cuotas)

            return Response({
                'message': f'Se generaron {len(nuevas_cuotas)} cuotas adicionales exitosamente.',
                'cuotas_generadas': len(nuevas_cuotas)
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_alumno(self, request):
        """Obtener deudas de un alumno específico"""
        alumno_id = request.query_params.get('alumno_id', None)
        if alumno_id:
            deudas = self.queryset.filter(alumno_id=alumno_id)
            serializer = self.get_serializer(deudas, many=True)
            return Response(serializer.data)
        return Response({'error': 'Debe proporcionar alumno_id'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['patch'], serializer_class=DeudaUpdateSerializer)
    def update_deuda(self, request, pk=None):
        """Actualizar deuda con descuentos o ampliaciones"""
        
        deuda = self.get_object()
        serializer = DeudaUpdateSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        old_valor = deuda.valor_total
        new_valor = serializer.validated_data['valor_total']
        tipo_operacion = serializer.validated_data['tipo_operacion']
        
        # Actualizar valor total
        deuda.valor_total = new_valor
        deuda.save()
        
        if tipo_operacion == 'descuento' and new_valor < old_valor:
            diff = old_valor - new_valor
            self._aplicar_descuento(deuda, diff)
            mensaje = f'Descuento de ${diff} aplicado exitosamente'
            
        elif tipo_operacion == 'ampliacion' and new_valor > old_valor:
            diff = new_valor - old_valor
            nueva_fecha = serializer.validated_data.get('nueva_fecha_culminacion')
            if not nueva_fecha:
                return Response(
                    {'error': 'nueva_fecha_culminacion es requerida para ampliaciones'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            self._aplicar_ampliacion(deuda, diff, nueva_fecha)
            mensaje = f'Ampliación de ${diff} aplicada exitosamente. Nueva fecha: {nueva_fecha}'
        else:
            mensaje = 'Valor actualizado'
        
        # Actualizar saldo y estado
        deuda.actualizar_saldo_y_estado()
        
        return Response({
            'message': mensaje,
            'deuda': DeudaSerializer(deuda).data
        })
    
    def _aplicar_descuento(self, deuda, diff):
        """Resta la diferencia de las cuotas emitidas"""
        cuotas = deuda.cuotas.filter(estado='emitida').order_by('fecha_vencimiento')
        
        for cuota in cuotas:
            if diff <= 0:
                break
            
            if cuota.monto <= diff:
                diff -= cuota.monto
                cuota.monto = 0
                cuota.estado = 'pagada'
                cuota.save()
            else:
                cuota.monto -= diff
                diff = 0
                cuota.save()
    
    def _aplicar_ampliacion(self, deuda, diff, nueva_fecha_culminacion):
        """Extiende la fecha y genera nuevas cuotas"""
        alumno = deuda.alumno
        frecuencia = alumno.frecuencia_pago
        
        # Última cuota existente
        last_quota = deuda.cuotas.order_by('-fecha_vencimiento').first()
        
        if last_quota:
            fecha_inicio_nuevas = calcular_fecha_inicio_inteligente(
                last_quota.fecha_vencimiento, 
                frecuencia
            )
        else:
            fecha_inicio_nuevas = alumno.fecha_culminacion or timezone.now().date()
        
        # Actualizar fecha del alumno
        alumno.fecha_culminacion = nueva_fecha_culminacion
        alumno.save()
        
        # Generar nuevas cuotas
        cuotas_a_crear = generar_fechas_pago(
            fecha_inicio_nuevas, 
            nueva_fecha_culminacion, 
            frecuencia, 
            diff
        )
        
        for fecha_vencimiento, monto in cuotas_a_crear:
            Cuota.objects.create(
                deuda=deuda,
                monto=monto,
                fecha_vencimiento=fecha_vencimiento,
                estado='emitida'
            )


class CuotaViewSet(viewsets.ModelViewSet):
    queryset = Cuota.objects.all().order_by('-fecha_vencimiento')
    serializer_class = CuotaSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def vencidas(self, request):
        """Obtener cuotas vencidas (no pagadas y fecha pasada)"""
        hoy = timezone.now().date()
        vencidas = self.queryset.filter(
            Q(estado='emitida') | Q(estado='vencida'),
            fecha_vencimiento__lt=hoy
        )
        serializer = self.get_serializer(vencidas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def proximas(self, request):
        """Obtener próximos pagos (próximos 30 días)"""
        hoy = timezone.now().date()
        fecha_limite = hoy + timezone.timedelta(days=30)
        proximas = self.queryset.filter(
            estado='emitida',
            fecha_vencimiento__range=(hoy, fecha_limite)
        )
        serializer = self.get_serializer(proximas, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def registrar_pago(self, request, pk=None):
        """Registrar un pago a una cuota"""
        cuota = self.get_object()
        monto = request.data.get('monto', None)
        metodo_pago = request.data.get('metodo_pago', 'efectivo')
        fecha_pago = request.data.get('fecha_pago', timezone.now().date())
        
        if not monto:
            return Response({'error': 'Debe proporcionar el monto del pago'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            monto = float(monto)
        except ValueError:
            return Response({'error': 'Monto inválido'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Actualizar cuota
        cuota.monto_abonado += monto
        cuota.metodo_pago = metodo_pago
        cuota.fecha_pago = fecha_pago
        
        if cuota.monto_abonado >= cuota.monto:
            cuota.estado = 'pagada'
        else:
            cuota.estado = 'abonada'
        
        cuota.save()
        
        return Response({
            'message': 'Pago registrado exitosamente',
            'cuota': CuotaSerializer(cuota).data
        })


class AcuerdoPagoViewSet(viewsets.ModelViewSet):
    queryset = AcuerdoPago.objects.all().order_by('-fecha_acuerdo')
    serializer_class = AcuerdoPagoSerializer
    permission_classes = [permissions.IsAuthenticated]


class EgresoViewSet(viewsets.ModelViewSet):
    queryset = Egreso.objects.all().order_by('-fecha')
    serializer_class = EgresoSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_periodo(self, request):
        """Obtener egresos por período"""
        fecha_inicio = request.query_params.get('fecha_inicio', None)
        fecha_fin = request.query_params.get('fecha_fin', None)
        
        if fecha_inicio and fecha_fin:
            egresos = self.queryset.filter(fecha__range=(fecha_inicio, fecha_fin))
            total = egresos.aggregate(total=Sum('monto'))['total'] or 0
            serializer = self.get_serializer(egresos, many=True)
            return Response({
                'egresos': serializer.data,
                'total': total
            })
        return Response({'error': 'Debe proporcionar fecha_inicio y fecha_fin'}, status=status.HTTP_400_BAD_REQUEST)
