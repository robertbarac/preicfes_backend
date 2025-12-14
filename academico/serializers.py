from rest_framework import serializers
from .models import Alumno, Grupo, Clase, Materia, Asistencia, Nota, Inasistencia

class AlumnoSerializer(serializers.ModelSerializer):
    municipio_nombre = serializers.CharField(source='municipio.nombre', read_only=True)
    grupo_nombre = serializers.CharField(source='grupo_actual.codigo', read_only=True)

    class Meta:
        model = Alumno
        fields = '__all__'
    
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
