from django.db import models


class Categoria(models.Model):
    """Categorías principales: Perfumería, Maquillaje, etc."""
    nombre = models.CharField(max_length=100)
    imagen = models.ImageField(upload_to='categorias/', blank=True, null=True)
    orden = models.IntegerField(default=0, verbose_name="Orden")

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Subcategoria(models.Model):
    """Subcategorías: Masculino, Femenino, Infantil, etc."""
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name='subcategorias'
    )
    nombre = models.CharField(max_length=100)
    imagen = models.ImageField(upload_to='subcategorias/', blank=True, null=True)
    orden = models.IntegerField(default=0, verbose_name="Orden")

    class Meta:
        verbose_name = "Subcategoría"
        verbose_name_plural = "Subcategorías"
        ordering = ['orden', 'nombre']

    def __str__(self):
        return f"{self.categoria.nombre} > {self.nombre}"


class Producto(models.Model):
    """Producto del catálogo"""
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        related_name='productos'
    )
    subcategoria = models.ForeignKey(
        Subcategoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='productos',
        verbose_name="Subcategoría"
    )
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    
    # Precio en REALES (R$)
    precio_reales = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Precio en Reales (R$)"
    )
    
    # Cotización del Real
    cotizacion_real = models.DecimalField(
        max_digits=10,
        decimal_places=0,
        default=1250,
        verbose_name="Cotización (1 R$ = Gs.)"
    )
    
    stock = models.IntegerField(default=0)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    codigo = models.CharField(max_length=50, blank=True, verbose_name="Código de producto")
    activo = models.BooleanField(default=True, verbose_name="¿Visible en tienda?")
    destacado = models.BooleanField(default=False, verbose_name="¿Producto destacado?")

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['categoria', 'subcategoria', 'nombre']

    def __str__(self):
        sub = f" ({self.subcategoria.nombre})" if self.subcategoria else ""
        return f"{self.nombre}{sub} - R$ {self.precio_reales}"

    def precio_guaranies(self):
        """Calcula el precio en guaraníes según cotización"""
        return int(self.precio_reales * self.cotizacion_real)

    def precio_revendedora(self):
        """Precio con 20% descuento en guaraníes"""
        return int(self.precio_guaranies() * 0.80)
    
class ListaDeseos(models.Model):
    """Productos que el usuario guarda para después"""
    usuario = models.ForeignKey('usuarios.Usuario', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Lista de Deseos"
        verbose_name_plural = "Listas de Deseos"
        unique_together = ['usuario', 'producto']

    def __str__(self):
        return f"{self.usuario.username} - {self.producto.nombre}"

class Valoracion(models.Model):
    """Valoración de un producto por un usuario"""
    usuario = models.ForeignKey('usuarios.Usuario', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='valoraciones')
    estrellas = models.IntegerField(choices=[(i, f'{i} estrella(s)') for i in range(1, 6)])
    comentario = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Valoración"
        verbose_name_plural = "Valoraciones"

    def __str__(self):
        return f"{self.usuario.username} - {self.producto.nombre} ⭐{self.estrellas}"