from django.contrib import admin
from .models import Pedido, DetallePedido, Carrito

class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    readonly_fields = ['subtotal']

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario', 'fecha', 'estado', 'metodo_pago', 'total', 'es_pedido_revendedora']
    list_filter = ['estado', 'metodo_pago', 'es_pedido_revendedora', 'ciudad']
    search_fields = ['usuario__username', 'numero_referencia', 'direccion_entrega']
    inlines = [DetallePedidoInline]
    readonly_fields = ['total']

@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'producto', 'cantidad', 'agregado']