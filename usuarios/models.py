from django.db import models
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
    """
    Modelo personalizado de usuario.
    Sirve para clientes normales Y revendedoras.
    """
    es_revendedora = models.BooleanField(
        default=False,
        verbose_name="¿Es revendedora?"
    )
    descuento = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0.00,
        verbose_name="Descuento (ej: 0.20 = 20%)"
    )
    saldo_pendiente = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=0,
        verbose_name="Saldo pendiente (Gs.)"
    )
    telefono = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Teléfono"
    )
    direccion = models.TextField(
        blank=True,
        verbose_name="Dirección"
    )
    
    comision = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        verbose_name="Comisión (%)"
    )
    ganancias_totales = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=0,
        verbose_name="Ganancias totales (Gs.)"
    )

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def __str__(self):
        tipo = "🌟 Revendedora" if self.es_revendedora else "👤 Cliente"
        return f"{self.username} - {tipo}"