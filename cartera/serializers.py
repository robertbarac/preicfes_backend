from rest_framework import serializers
from .models import Deuda, Cuota, AcuerdoPago, Egreso

class CuotaSerializer(serializers.ModelSerializer):
    deuda_alumno = serializers.CharField(source='deuda.alumno.get_full_name', read_only=True)
    
    class Meta:
        model = Cuota
        fields = '__all__'
        read_only_fields = ['monto_abonado']

class DeudaSerializer(serializers.ModelSerializer):
    cuotas = CuotaSerializer(many=True, read_only=True)
    saldo_pendiente = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    alumno_nombre = serializers.CharField(source='alumno.get_full_name', read_only=True)
    
    class Meta:
        model = Deuda
        fields = ['id', 'alumno', 'alumno_nombre', 'valor_total', 'saldo_pendiente', 
                  'fecha_creacion', 'estado', 'edicion_habilitada', 'cuotas']
        read_only_fields = ['saldo_pendiente', 'fecha_creacion', 'cuotas']

class GenerarCuotasSerializer(serializers.Serializer):
    monto_cuota_inicial = serializers.DecimalField(max_digits=10, decimal_places=2, required=True)
    fecha_pago_inicial = serializers.DateField(required=True)
    metodo_pago_inicial = serializers.ChoiceField(choices=Cuota.METODO_PAGO, required=True)
    # frecuencia ya no viene del form, se toma del alumno.frecuencia_pago

class DeudaUpdateSerializer(serializers.Serializer):
    """Serializer para actualizar deudas con descuentos o ampliaciones"""
    valor_total = serializers.DecimalField(max_digits=10, decimal_places=2, required=True)
    tipo_operacion = serializers.ChoiceField(
        choices=[('descuento', 'Descuento'), ('ampliacion', 'Ampliación')],
        required=True
    )
    nueva_fecha_culminacion = serializers.DateField(required=False, allow_null=True)

class AcuerdoPagoSerializer(serializers.ModelSerializer):
    cuota_info = serializers.CharField(source='cuota.__str__', read_only=True)
    
    class Meta:
        model = AcuerdoPago
        fields = '__all__'

class EgresoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Egreso
        fields = '__all__'
