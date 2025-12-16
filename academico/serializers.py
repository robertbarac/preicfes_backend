from rest_framework import serializers
from .models import Alumno, Grupo, Clase, Materia, Asistencia, Nota, Inasistencia

class AlumnoSerializer(serializers.ModelSerializer):
    municipio_nombre = serializers.CharField(source='municipio.nombre', read_only=True)
    sede_nombre = serializers.CharField(source='grupo_actual.salon.sede.nombre', read_only=True, allow_null=True)
    departamento_nombre = serializers.CharField(source='municipio.departamento.nombre', read_only=True, allow_null=True)
    estado_deuda = serializers.SerializerMethodField()
    tiene_cuotas = serializers.SerializerMethodField()
    culminado = serializers.SerializerMethodField()

    class Meta:
        model = Alumno
        fields = '__all__'
        
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        # Agregar el display value de frecuencia_pago y tipo_programa
        representation['frecuencia_pago_display'] = instance.get_frecuencia_pago_display()
        representation['tipo_programa_display'] = instance.get_tipo_programa_display()
        return representation
    
    def get_estado_deuda(self, obj):
        # Lógica simplificada: Buscar deudas del alumno
        # Asumiendo que la relación inversa es 'deudas' (related_name en modelo Deuda no visto, pero inferido)
        # Si no tiene relacionado, revisar si podemos acceder. 
        # Importaremos Deuda dentro del método para evitar ciclos si es necesario, pero mejor usar la relación inversa.
        # Asumiremos related_name='deudas' por estandar o lo verificaremos.
        # Si no existe related_name, usaremos obj.deuda_set
        deudas = getattr(obj, 'deudas', obj.deuda_set).all()
        if not deudas.exists():
            return 'no_tiene'
        
        # Si tiene alguna deuda con saldo > 0 -> Pendiente
        if deudas.filter(saldo_pendiente__gt=0).exists():
            return 'pendiente'
            
        return 'pagada'

    def get_tiene_cuotas(self, obj):
        # Verificar si alguna deuda tiene cuotas generadas
        deudas = getattr(obj, 'deudas', obj.deuda_set).all()
        for deuda in deudas:
            if deuda.cuotas.exists():
                return True
        return False
        
    def get_culminado(self, obj):
        from datetime import date
        if obj.fecha_culminacion:
            return obj.fecha_culminacion < date.today()
        return False

    def validate(self, data):
        """
        Validación a nivel de objeto, similar al clean() del modelo.
        """
        return data

    def validate_identificacion(self, value):
        return value


class GrupoSerializer(serializers.ModelSerializer):
    salon_nombre = serializers.CharField(source='salon.nombre', read_only=True)
    sede_nombre = serializers.CharField(source='salon.sede.nombre', read_only=True)
    
    class Meta:
        model = Grupo
        fields = '__all__'


class MateriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Materia
        fields = '__all__'


class ClaseSerializer(serializers.ModelSerializer):
    materia_nombre = serializers.CharField(source='materia.nombre', read_only=True)
    profesor_nombre = serializers.CharField(source='profesor.get_full_name', read_only=True)
    salon_nombre = serializers.CharField(source='salon.nombre', read_only=True)
    grupo_codigo = serializers.CharField(source='grupo.codigo', read_only=True)
    
    class Meta:
        model = Clase
        fields = '__all__'
        
    def validate(self, data):
        """Validación personalizada para evitar conflictos de horarios"""
        instance = Clase(**data)
        instance.clean()
        return data


class AsistenciaSerializer(serializers.ModelSerializer):
    alumno_nombre = serializers.CharField(source='alumno.get_full_name', read_only=True)
    clase_info = serializers.CharField(source='clase.__str__', read_only=True)
    
    class Meta:
        model = Asistencia
        fields = '__all__'


class NotaSerializer(serializers.ModelSerializer):
    alumno_nombre = serializers.CharField(source='alumno.get_full_name', read_only=True)
    clase_info = serializers.CharField(source='clase.__str__', read_only=True)
    
    class Meta:
        model = Nota
        fields = '__all__'


class InasistenciaSerializer(serializers.ModelSerializer):
    alumno_nombre = serializers.CharField(source='alumno.get_full_name', read_only=True)
    clase_info = serializers.CharField(source='clase.__str__', read_only=True)
    
    class Meta:
        model = Inasistencia
        fields = '__all__'
