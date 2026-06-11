from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .models import Carrito, Pedido, DetallePedido
from productos.models import Producto
from utils.generar_recibo import generar_recibo_pdf
from utils.whatsapp import enviar_whatsapp_admin, enviar_whatsapp_cliente


@login_required
def ver_carrito(request):
    items = Carrito.objects.filter(usuario=request.user)
    
    total = 0
    for item in items:
        total += item.subtotal()
    
    contexto = {
        'items': items,
        'total': total,
        'es_revendedora': request.user.es_revendedora,
    }
    return render(request, 'pedidos/carrito.html', contexto)


@login_required
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id, activo=True)
    
    if producto.stock < 1:
        messages.error(request, 'Producto sin stock.')
        return redirect('catalogo')
    
    item, creado = Carrito.objects.get_or_create(
        usuario=request.user,
        producto=producto,
        defaults={'cantidad': 1}
    )
    
    if not creado:
        if item.cantidad < producto.stock:
            item.cantidad += 1
            item.save()
            messages.success(request, f'Cantidad actualizada: {producto.nombre} x{item.cantidad}')
        else:
            messages.warning(request, f'Stock maximo alcanzado para {producto.nombre}')
    else:
        messages.success(request, f'{producto.nombre} agregado al carrito')
    
    return redirect('ver_carrito')


@login_required
def actualizar_carrito(request, item_id):
    item = get_object_or_404(Carrito, id=item_id, usuario=request.user)
    
    if request.method == 'POST':
        cantidad = int(request.POST.get('cantidad', 1))
        
        if cantidad <= 0:
            item.delete()
            messages.success(request, 'Producto eliminado del carrito.')
        elif cantidad > item.producto.stock:
            messages.warning(request, f'Stock insuficiente. Maximo: {item.producto.stock}')
        else:
            item.cantidad = cantidad
            item.save()
            messages.success(request, 'Cantidad actualizada.')
    
    return redirect('ver_carrito')


@login_required
def eliminar_del_carrito(request, item_id):
    item = get_object_or_404(Carrito, id=item_id, usuario=request.user)
    item.delete()
    messages.success(request, 'Producto eliminado del carrito.')
    return redirect('ver_carrito')


@login_required
def checkout(request):
    items = Carrito.objects.filter(usuario=request.user)
    
    if not items:
        messages.error(request, 'Tu carrito esta vacio.')
        return redirect('ver_carrito')
    
    if request.method == 'POST':
        total = 0
        for item in items:
            total += item.subtotal()
        
        pedido = Pedido.objects.create(
            usuario=request.user,
            es_pedido_revendedora=request.user.es_revendedora,
            total=total,
            metodo_pago=request.POST.get('metodo_pago', 'transferencia'),
            direccion_entrega=request.POST.get('direccion', ''),
            telefono_contacto=request.POST.get('telefono', ''),
            ciudad=request.POST.get('ciudad', ''),
            nota=request.POST.get('nota', ''),
            numero_referencia=request.POST.get('referencia', ''),
        )
        
        if 'comprobante' in request.FILES:
            pedido.comprobante_pago = request.FILES['comprobante']
        
        pedido.save()
        
        for item in items:
            if request.user.es_revendedora:
                precio = item.producto.precio_revendedora()
            else:
                precio = item.producto.precio_guaranies()
            
            DetallePedido.objects.create(
                pedido=pedido,
                producto=item.producto,
                cantidad=item.cantidad,
                precio_unitario=precio,
            )
            
            item.producto.stock -= item.cantidad
            item.producto.save()
        
        items.delete()
        
        messages.success(request, f'Pedido #{pedido.id} creado con exito! Total: Gs. {total:,}')
        
        # Enviar notificacion WhatsApp al admin
        try:
            enviar_whatsapp_admin(pedido)
        except:
            pass
        
        # Enviar confirmacion al cliente
        try:
            enviar_whatsapp_cliente(pedido)
        except:
            pass
        
        return redirect('mis_pedidos')
    
    total = 0
    for item in items:
        total += item.subtotal()
    
    contexto = {
        'items': items,
        'total': total,
        'es_revendedora': request.user.es_revendedora,
    }
    return render(request, 'pedidos/checkout.html', contexto)


@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(usuario=request.user).order_by('-fecha')
    contexto = {'pedidos': pedidos}
    return render(request, 'pedidos/mis_pedidos.html', contexto)


@login_required
def descargar_recibo(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    
    if pedido.usuario != request.user and not request.user.is_staff:
        messages.error(request, 'No tenes permiso para ver este recibo.')
        return redirect('mis_pedidos')
    
    pdf = generar_recibo_pdf(pedido)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="SB_Recibo_{pedido.id}.pdf"'
    return response