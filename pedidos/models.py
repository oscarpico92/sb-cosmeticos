from django.db import models
from usuarios.models import Usuario
from productos.models import Producto

ESTADOS_PEDIDO = [
    ('pendiente', '🟡 Pendiente'),
    ('pagado', '🟢 Pagado'),
    ('preparando', '📦 Preparando'),
    ('entregado', '✅ Entregado'),
    ('cancelado', '❌ Cancelado'),
]

METODOS_PAGO = [
    ('transferencia', '🏦 Transferencia Bancaria'),
    ('tigo_money', '📱 Tigo Money'),
    ('efectivo', '💵 Efectivo contra entrega'),
    ('otro', '💳 Otro'),
]


class Carrito(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField(default=1)
    agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Carrito"
        verbose_name_plural = "Carritos"

    def subtotal(self):
        if self.usuario.es_revendedora:
            precio = self.producto.precio_revendedora()
        else:
            precio = self.producto.precio_guaranies()
        return self.cantidad * precio

    def __str__(self):
        return f"{self.usuario.username} - {self.producto.nombre} x{self.cantidad}"


class Pedido(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='pedidos')
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS_PEDIDO, default='pendiente')
    es_pedido_revendedora = models.BooleanField(default=False)
    total = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    
    # Datos de pago
    metodo_pago = models.CharField(
        max_length=20,
        choices=METODOS_PAGO,
        default='transferencia',
        verbose_name="Método de pago"
    )
    comprobante_pago = models.ImageField(upload_to='comprobantes/', blank=True, null=True)
    numero_referencia = models.CharField(max_length=50, blank=True, verbose_name="N° de referencia o comprobante")
    
    # Datos de envío
    direccion_entrega = models.TextField(blank=True, verbose_name="Dirección de entrega")
    telefono_contacto = models.CharField(max_length=20, blank=True, verbose_name="Teléfono")
    ciudad = models.CharField(max_length=100, blank=True, verbose_name="Ciudad")
    nota = models.TextField(blank=True, verbose_name="Nota adicional")

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ['-fecha']

    def __str__(self):
        tipo = "🌟 Revendedora" if self.es_pedido_revendedora else "👤 Cliente"
        return f"Pedido #{self.id} - {self.usuario.username} ({tipo})"


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=0, default=0)

    def subtotal(self):
        if self.precio_unitario is None:
            return 0
        return self.cantidad * self.precio_unitario