from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
import datetime
from .models import Usuario
from productos.models import Producto, Categoria
from pedidos.models import Pedido


def registro(request):
    """Registro de nuevos usuarios (clientes o revendedoras)"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        es_revendedora = request.POST.get('es_revendedora') == 'on'
        
        if Usuario.objects.filter(username=username).exists():
            messages.error(request, '❌ El nombre de usuario ya existe.')
        else:
            usuario = Usuario.objects.create_user(
                username=username,
                password=password,
                email=email,
                es_revendedora=es_revendedora,
                descuento=0.20 if es_revendedora else 0.00,
            )
            login(request, usuario)
            messages.success(request, f'✅ ¡Bienvenido/a {username}!')
            return redirect('panel_admin' if usuario.is_staff else 'catalogo')
    
    return render(request, 'usuarios/registro.html')


def login_view(request):
    """Inicio de sesión"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        usuario = authenticate(request, username=username, password=password)
        
        if usuario is not None:
            login(request, usuario)
            messages.success(request, f'✅ ¡Hola {username}!')
            if usuario.is_staff or usuario.is_superuser:
                return redirect('panel_admin')
            return redirect('catalogo')
        else:
            messages.error(request, '❌ Usuario o contraseña incorrectos.')
    
    return render(request, 'usuarios/login.html')


def logout_view(request):
    """Cerrar sesión"""
    logout(request)
    return redirect('catalogo')


@login_required
def panel_revendedora(request):
    """Panel exclusivo para revendedoras con comisiones"""
    if not request.user.es_revendedora:
        messages.error(request, 'Acceso restringido.')
        return redirect('catalogo')
    
    # Pedidos de la revendedora
    pedidos = Pedido.objects.filter(usuario=request.user).order_by('-fecha')[:10]
    total_pedidos = Pedido.objects.filter(usuario=request.user).count()
    
    # Pedidos completados (entregados)
    pedidos_ganancias = Pedido.objects.filter(
        usuario=request.user,
        estado='entregado'
    )
    
    # Calcular ganancias
    ganancias = 0
    for pedido in pedidos_ganancias:
        for detalle in pedido.detalles.all():
            precio_normal = detalle.producto.precio_guaranies()
            precio_revendedora = detalle.producto.precio_revendedora()
            ganancia_por_producto = (precio_normal - precio_revendedora) * detalle.cantidad
            ganancias += ganancia_por_producto
    
    contexto = {
        'pedidos': pedidos,
        'total_pedidos': total_pedidos,
        'ganancias': ganancias,
        'pedidos_completados': pedidos_ganancias.count(),
    }
    return render(request, 'usuarios/panel.html', contexto)


@login_required
def panel_admin(request):
    """Panel de administración personalizado estilo Natura"""
    if not request.user.is_staff:
        messages.error(request, '❌ Acceso restringido.')
        return redirect('catalogo')
    
    # Estadísticas
    total_revendedoras = Usuario.objects.filter(es_revendedora=True).count()
    total_clientes = Usuario.objects.filter(es_revendedora=False, is_staff=False).count()
    total_productos = Producto.objects.filter(activo=True).count()
    total_pedidos = Pedido.objects.count()
    pedidos_pendientes = Pedido.objects.filter(estado='pendiente').count()
    
    # Ingresos del mes
    hoy = timezone.now()
    inicio_mes = hoy.replace(day=1, hour=0, minute=0, second=0)
    ingresos_mes = Pedido.objects.filter(
        fecha__gte=inicio_mes,
        estado__in=['pagado', 'entregado']
    ).aggregate(total=Sum('total'))['total'] or 0
    
    # Últimos pedidos
    ultimos_pedidos = Pedido.objects.all().order_by('-fecha')[:10]
    
    # Productos con stock bajo
    stock_bajo = Producto.objects.filter(stock__lte=5, activo=True)
    
    contexto = {
        'total_revendedoras': total_revendedoras,
        'total_clientes': total_clientes,
        'total_productos': total_productos,
        'total_pedidos': total_pedidos,
        'pedidos_pendientes': pedidos_pendientes,
        'ingresos_mes': ingresos_mes,
        'ultimos_pedidos': ultimos_pedidos,
        'stock_bajo': stock_bajo,
    }
    return render(request, 'usuarios/panel_admin.html', contexto)


def app_movil(request):
    """Vista optimizada para la app móvil"""
    return render(request, 'usuarios/panel_admin_movil.html')

@login_required
def perfil(request):
    """Editar perfil de usuario"""
    if request.method == 'POST':
        usuario = request.user
        usuario.email = request.POST.get('email', usuario.email)
        usuario.telefono = request.POST.get('telefono', usuario.telefono)
        usuario.direccion = request.POST.get('direccion', usuario.direccion)
        
        # Cambiar contraseña si se ingresó
        nueva_password = request.POST.get('nueva_password')
        if nueva_password:
            if len(nueva_password) >= 6:
                usuario.set_password(nueva_password)
                messages.success(request, 'Contraseña actualizada. Iniciá sesión de nuevo.')
                usuario.save()
                return redirect('login')
            else:
                messages.error(request, 'La contraseña debe tener al menos 6 caracteres.')
                return redirect('perfil')
        
        usuario.save()
        messages.success(request, 'Perfil actualizado correctamente.')
        return redirect('perfil')
    
    return render(request, 'usuarios/perfil.html')

def recuperar_password(request):
    """Recuperar contraseña por email"""
    if request.method == 'POST':
        email = request.POST.get('email')
        
        try:
            usuario = Usuario.objects.get(email=email)
            # En producción, enviar email con link
            messages.success(request, f'Se envió un link de recuperación a {email}.')
        except Usuario.DoesNotExist:
            messages.error(request, 'No se encontró un usuario con ese email.')
        
        return redirect('login')
    
    return render(request, 'usuarios/recuperar.html')