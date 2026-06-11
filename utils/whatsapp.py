import urllib.parse
import webbrowser


def enviar_whatsapp_admin(pedido):
    """Envía notificación por WhatsApp al admin cuando hay un nuevo pedido"""
    
    # Tu número de WhatsApp (con código de país)
    numero_admin = "595994506060"  # Cambiá por tu número: 595 + tu número sin 0
    
    # Calcular total
    total = pedido.total
    
    # Contar productos
    cantidad_productos = pedido.detalles.count()
    
    # Tipo de cliente
    tipo = "🌟 Revendedora" if pedido.es_pedido_revendedora else "👤 Cliente"
    
    # Armar mensaje
    mensaje = f"""
🛍️ *NUEVO PEDIDO - SB Cosméticos*

📦 *Pedido #{pedido.id}*
👤 *Cliente:* {pedido.usuario.username}
📋 *Tipo:* {tipo}
💰 *Total:* Gs. {total:,}
📱 *Teléfono:* {pedido.telefono_contacto}
📍 *Ciudad:* {pedido.ciudad}
📍 *Dirección:* {pedido.direccion_entrega}
💳 *Pago:* {pedido.get_metodo_pago_display()}
📦 *Productos:* {cantidad_productos} items

{f'🔢 *Ref:* {pedido.numero_referencia}' if pedido.numero_referencia else ''}
{f'📝 *Nota:* {pedido.nota}' if pedido.nota else ''}

✨ _SB Cosméticos - Natura & Avon Paraguay_
    """
    
    # Codificar mensaje para URL
    mensaje_codificado = urllib.parse.quote(mensaje.strip())
    
    # Crear link de WhatsApp
    url = f"https://wa.me/{numero_admin}?text={mensaje_codificado}"
    
    # Abrir en el navegador (para desarrollo)
    webbrowser.open(url)
    
    return url


def enviar_whatsapp_cliente(pedido):
    """Envía confirmación por WhatsApp al cliente"""
    
    # Número del cliente (si tiene teléfono guardado)
    if not pedido.telefono_contacto:
        return None
    
    # Limpiar número (quitar guiones, espacios)
    numero_cliente = pedido.telefono_contacto.replace("-", "").replace(" ", "")
    
    # Si el número empieza con 0, reemplazar por 595
    if numero_cliente.startswith("0"):
        numero_cliente = "595" + numero_cliente[1:]
    elif not numero_cliente.startswith("595"):
        numero_cliente = "595" + numero_cliente
    
    mensaje = f"""
✨ *SB Cosméticos - Pedido Confirmado*

¡Gracias por tu compra, {pedido.usuario.username}! 🎉

📦 *Pedido #{pedido.id}*
💰 *Total:* Gs. {pedido.total:,}
💳 *Pago:* {pedido.get_metodo_pago_display()}
📍 *Entrega:* {pedido.ciudad}

Tu pedido será procesado a la brevedad.
Cualquier consulta: 0994-506-060

✨ _SB Cosméticos - Natura & Avon Paraguay_
    """
    
    mensaje_codificado = urllib.parse.quote(mensaje.strip())
    url = f"https://wa.me/{numero_cliente}?text={mensaje_codificado}"
    
    webbrowser.open(url)
    
    return url