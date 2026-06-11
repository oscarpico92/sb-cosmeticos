from django.contrib import admin
from .models import Categoria, Subcategoria, Producto

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'orden']
    ordering = ['orden']

@admin.register(Subcategoria)
class SubcategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'categoria', 'orden']
    list_filter = ['categoria']
    ordering = ['categoria', 'orden']

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'categoria', 'subcategoria', 'precio_reales', 'precio_guaranies', 'cotizacion_real', 'stock', 'activo']
    list_filter = ['categoria', 'subcategoria', 'activo', 'destacado']
    search_fields = ['nombre', 'codigo']
    
    def precio_guaranies(self, obj):
        return f"Gs. {obj.precio_guaranies():,}"
    precio_guaranies.short_description = "Precio en Guaraníes"