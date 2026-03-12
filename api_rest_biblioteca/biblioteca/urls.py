# ✅ urls.py CORRECTO
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from biblioteca import views

router = DefaultRouter()
router.register(r'autores',   views.AutorViewSet,   basename='autor')
router.register(r'libros',    views.LibroViewSet,    basename='libro')
router.register(r'prestamos', views.PrestamoViewSet, basename='prestamo')

urlpatterns = [
    path('api/', include(router.urls)),
]