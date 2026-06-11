from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Producto, Categoria, Subcategoria, ListaDeseos, Valoracion


def home(request):
    """Página de inicio con banners y productos destacados"""
    categorias = Categoria.objects.all()
    productos_destacados = Producto.objects.filter(activo=True, destacado=True, stock__gt=0)[:8]
    productos_nuevos = Producto.objects.filter(activo=True, stock__gt=0).order_by('-id')[:8]
    es_revendedora = request.user.is_authenticated and request.user.es_revendedora
    
    contexto = {
        'categorias': categorias,
        'productos_destacados': productos_destacados,
        'productos_nuevos': productos_nuevos,
        'es_revendedora': es_revendedora,
    }
    return render(request, 'productos/home.html', contexto)


def catalogo(request):
    """Vista principal de la tienda con categorías, subcategorías y buscador"""
    categorias = Categoria.objects.all()
    subcategorias = Subcategoria.objects.all()
    productos = Producto.objects.filter(activo=True, stock__gt=0)
    
    # Buscador
    busqueda = request.GET.get('q', '')
    if busqueda:
        productos = productos.filter(
            models.Q(nombre__icontains=busqueda) |
            models.Q(descripcion__icontains=busqueda) |
            models.Q(codigo__icontains=busqueda) |
            models.Q(categoria__nombre__icontains=busqueda) |
            models.Q(subcategoria__nombre__icontains=busqueda)
        )
    
    # Filtros
    categoria_id = request.GET.get('categoria')
    subcategoria_id = request.GET.get('subcategoria')
    
    if subcategoria_id:
        productos = productos.filter(subcategoria_id=subcategoria_id)
    elif categoria_id:
        productos = productos.filter(categoria_id=categoria_id)
    
    es_revendedora = request.user.is_authenticated and request.user.es_revendedora
    
    contexto = {
        'categorias': categorias,
        'subcategorias': subcategorias,
        'productos': productos,
        'categoria_activa': categoria_id,
        'subcategoria_activa': subcategoria_id,
        'es_revendedora': es_revendedora,
        'busqueda': busqueda,
        'total_resultados': productos.count() if busqueda else None,
    }
    return render(request, 'productos/catalogo.html', contexto)


def detalle_producto(request, producto_id):
    """Vista de detalle de un producto"""
    producto = get_object_or_404(Producto, id=producto_id, activo=True)
    es_revendedora = request.user.is_authenticated and request.user.es_revendedora
    
    contexto = {
        'producto': producto,
        'es_revendedora': es_revendedora,
    }
    return render(request, 'productos/detalle.html', contexto)


@login_required
def toggle_deseo(request, producto_id):
    """Agrega o quita de la lista de deseos"""
    producto = get_object_or_404(Producto, id=producto_id)
    deseo, creado = ListaDeseos.objects.get_or_create(usuario=request.user, producto=producto)
    
    if not creado:
        deseo.delete()
        messages.success(request, f'💔 {producto.nombre} eliminado de deseos.')
    else:
        messages.success(request, f'❤️ {producto.nombre} agregado a deseos!')
    
    return redirect(request.META.get('HTTP_REFERER', 'home'))


@login_required
def lista_deseos(request):
    """Ver lista de deseos"""
    deseos = ListaDeseos.objects.filter(usuario=request.user)
    es_revendedora = request.user.es_revendedora
    
    contexto = {
        'deseos': deseos,
        'es_revendedora': es_revendedora,
    }
    return render(request, 'productos/deseos.html', contexto)


@login_required
def valorar_producto(request, producto_id):
    """Valorar un producto"""
    producto = get_object_or_404(Producto, id=producto_id)
    
    if request.method == 'POST':
        estrellas = int(request.POST.get('estrellas', 5))
        comentario = request.POST.get('comentario', '')
        
        valoracion, creado = Valoracion.objects.update_or_create(
            usuario=request.user,
            producto=producto,
            defaults={'estrellas': estrellas, 'comentario': comentario}
        )
        
        messages.success(request, f'⭐ ¡Gracias por valorar {producto.nombre}!')
    
    return redirect('detalle_producto', producto_id=producto_id)