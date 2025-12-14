from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Alumno, Grupo, Clase, Materia, Asistencia, Nota, Inasistencia
from .serializers import (
    AlumnoSerializer, GrupoSerializer, ClaseSerializer, 
    MateriaSerializer, AsistenciaSerializer, NotaSerializer, InasistenciaSerializer
)

class AlumnoViewSet(viewsets.ModelViewSet):
    queryset = Alumno.objects.all().order_by('primer_apellido', 'nombres')
    serializer_class = AlumnoSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombres', 'primer_apellido', 'segundo_apellido', 'identificacion']
    ordering_fields = ['primer_apellido', 'nombres', 'fecha_nacimiento']

    def perform_create(self, serializer):
        serializer.save()
        
    @action(detail=False, methods=['get'])
    def retirados(self, request):
        """Obtener solo alumnos retirados"""
        retirados = self.queryset.filter(estado_matricula='retirado')
        serializer = self.get_serializer(retirados, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def becados(self, request):
        """Obtener solo alumnos becados"""
        becados = self.queryset.filter(beca=True)
        serializer = self.get_serializer(becados, many=True)
        return Response(serializer.data)


class GrupoViewSet(viewsets.ModelViewSet):
    queryset = Grupo.objects.all().order_by('codigo')
    serializer_class = GrupoSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['codigo', 'salon__nombre', 'salon__sede__nombre']


class MateriaViewSet(viewsets.ModelViewSet):
    queryset = Materia.objects.all().order_by('nombre')
    serializer_class = MateriaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre']


class ClaseViewSet(viewsets.ModelViewSet):
    queryset = Clase.objects.all().order_by('-fecha', 'horario')
    serializer_class = ClaseSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['materia__nombre', 'profesor__first_name', 'profesor__last_name', 'grupo__codigo']
    ordering_fields = ['fecha', 'horario']
    
    @action(detail=False, methods=['get'])
    def proximas(self, request):
        """Obtener clases futuras desde hoy"""
        hoy = timezone.now().date()
        proximas = self.queryset.filter(fecha__gte=hoy, estado='programada')
        serializer = self.get_serializer(proximas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def hoy(self, request):
        """Obtener clases de hoy"""
        hoy = timezone.now().date()
        clases_hoy = self.queryset.filter(fecha=hoy)
        serializer = self.get_serializer(clases_hoy, many=True)
        return Response(serializer.data)
        
    @action(detail=True, methods=['post'])
    def marcar_vista(self, request, pk=None):
        """Marcar una clase como vista"""
        clase = self.get_object()
        clase.estado = 'vista'
        clase.save()
        return Response({'message': 'Clase marcada como vista'})


class AsistenciaViewSet(viewsets.ModelViewSet):
    queryset = Asistencia.objects.all().order_by('-clase__fecha')
    serializer_class = AsistenciaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['alumno__nombres', 'alumno__primer_apellido', 'clase__materia__nombre']
    
    @action(detail=False, methods=['get'])
    def por_clase(self, request):
        """Obtener asistencias de una clase específica"""
        clase_id = request.query_params.get('clase_id', None)
        if clase_id:
            asistencias = self.queryset.filter(clase_id=clase_id)
            serializer = self.get_serializer(asistencias, many=True)
            return Response(serializer.data)
        return Response({'error': 'Debe proporcionar clase_id'}, status=status.HTTP_400_BAD_REQUEST)


class NotaViewSet(viewsets.ModelViewSet):
    queryset = Nota.objects.all().order_by('-clase__fecha')
    serializer_class = NotaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['alumno__nombres', 'alumno__primer_apellido', 'clase__materia__nombre']
    
    @action(detail=False, methods=['get'])
    def por_clase(self, request):
        """Obtener notas de una clase específica"""
        clase_id = request.query_params.get('clase_id', None)
        if clase_id:
            notas = self.queryset.filter(clase_id=clase_id)
            serializer = self.get_serializer(notas, many=True)
            return Response(serializer.data)
        return Response({'error': 'Debe proporcionar clase_id'}, status=status.HTTP_400_BAD_REQUEST)


class InasistenciaViewSet(viewsets.ModelViewSet):
    queryset = Inasistencia.objects.all().order_by('-clase__fecha')
    serializer_class = InasistenciaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['alumno__nombres', 'alumno__primer_apellido', 'clase__materia__nombre']
    
    @action(detail=False, methods=['get'])
    def por_alumno(self, request):
        """Obtener inasistencias de un alumno específico"""
        alumno_id = request.query_params.get('alumno_id', None)
        if alumno_id:
            inasistencias = self.queryset.filter(alumno_id=alumno_id)
            serializer = self.get_serializer(inasistencias, many=True)
            return Response(serializer.data)
        return Response({'error': 'Debe proporcionar alumno_id'}, status=status.HTTP_400_BAD_REQUEST)
