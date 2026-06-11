from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ['username', 'email', 'es_revendedora', 'descuento', 'saldo_pendiente']
    list_filter = ['es_revendedora']
    fieldsets = UserAdmin.fieldsets + (
        ('Datos de Revendedora', {
            'fields': ('es_revendedora', 'descuento', 'saldo_pendiente', 'telefono', 'direccion')
        }),
    )