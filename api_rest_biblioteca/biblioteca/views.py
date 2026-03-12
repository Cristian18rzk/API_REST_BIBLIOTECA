from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Autor, Libro, Prestamo
from .serializers import AutorSerializer, LibroSerializer, PrestamoSerializer


class AutorViewSet(viewsets.ModelViewSet):
    queryset = Autor.objects.all()
    serializer_class = AutorSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['nacionalidad']
    search_fields = ['nombre', 'apellido']
    ordering_fields = ['nombre', 'fecha_nacimiento']
    ordering = ['apellido', 'nombre']


class LibroViewSet(viewsets.ModelViewSet):
    queryset = Libro.objects.select_related('autor')
    serializer_class = LibroSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['genero', 'disponible', 'autor']
    search_fields = ['titulo', 'autor__nombre', 'autor__apellido']
    ordering_fields = ['titulo', 'fecha_publicacion']
    ordering = ['-fecha_publicacion']

    @action(detail=False, methods=['get'])
    def disponibles(self, request):
        libros_disponibles = self.queryset.filter(disponible=True)
        serializer = self.get_serializer(libros_disponibles, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def prestar(self, request, pk=None):
        libro = self.get_object()
        if not libro.disponible:
            return Response(
                {'error': 'Libro no disponible'},
                status=status.HTTP_400_BAD_REQUEST
            )

        usuario_id = request.data.get('usuario')
        if not usuario_id:
            return Response(
                {'error': 'El campo usuario es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )

        fecha_devolucion = request.data.get('fecha_devolucion')

        prestamo = Prestamo.objects.create(
            libro=libro,
            usuario_id=usuario_id,
            fecha_devolucion=fecha_devolucion
        )
        libro.disponible = False
        libro.save()

        return Response({'mensaje': f'Libro "{libro.titulo}" prestado exitosamente'})


class PrestamoViewSet(viewsets.ModelViewSet):
    queryset = Prestamo.objects.all()
    serializer_class = PrestamoSerializer  
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['devuelto', 'usuario']
    ordering = ['-fecha_prestamo']

    def get_queryset(self):  # ✅ indentado correctamente dentro de la clase
        if self.request.user.is_authenticated:
            if self.request.user.is_staff:
                return Prestamo.objects.all()
            return Prestamo.objects.filter(usuario=self.request.user)
        return Prestamo.objects.all()

    @action(detail=True, methods=['post'])
    def devolver(self, request, pk=None):
        prestamo = self.get_object()
        if prestamo.devuelto:
            return Response(
                {'error': 'Este libro ya fue devuelto'},
                status=status.HTTP_400_BAD_REQUEST
            )

        prestamo.devuelto = True
        prestamo.libro.disponible = True
        prestamo.save()
        prestamo.libro.save()

        return Response({'mensaje': 'Libro devuelto exitosamente'})