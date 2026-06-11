from reportlab.lib.pagesizes import A5
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from django.conf import settings
import os
from io import BytesIO


def generar_recibo_pdf(pedido):
    """Genera un recibo en PDF para un pedido"""
    buffer = BytesIO()
    
    # Colores SB Cosméticos
    rosa = HexColor('#e91e63')
    dorado = HexColor('#d4a017')
    gris = HexColor('#666666')
    blanco = HexColor('#ffffff')
    
    # Crear PDF
    c = canvas.Canvas(buffer, pagesize=A5)
    ancho, alto = A5  # 14.8 x 21 cm
    
    # Fondo rosa superior
    c.setFillColor(rosa)
    c.rect(0, alto - 4*cm, ancho, 4*cm, fill=True, stroke=False)
    
    # Título
    c.setFillColor(blanco)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(1.5*cm, alto - 2*cm, "SB Cosméticos")
    c.setFont("Helvetica", 10)
    c.drawString(1.5*cm, alto - 2.7*cm, "Natura & Avon - Paraguay")
    
    # Número de pedido
    c.setFillColor(dorado)
    c.setFont("Helvetica-Bold", 14)
    c.drawRightString(ancho - 1.5*cm, alto - 2*cm, f"RECIBO #{pedido.id}")
    
    # Línea dorada
    c.setStrokeColor(dorado)
    c.setLineWidth(2)
    c.line(1.5*cm, alto - 4.5*cm, ancho - 1.5*cm, alto - 4.5*cm)
    
    # Datos del cliente
    y = alto - 5.5*cm
    c.setFillColor(HexColor('#333333'))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.5*cm, y, "DATOS DEL CLIENTE")
    
    c.setFont("Helvetica", 10)
    c.setFillColor(gris)
    y -= 0.6*cm
    c.drawString(1.5*cm, y, f"Cliente: {pedido.usuario.username}")
    y -= 0.5*cm
    c.drawString(1.5*cm, y, f"Fecha: {pedido.fecha.strftime('%d/%m/%Y %H:%M')}")
    y -= 0.5*cm
    tipo = "🌟 Revendedora (20% OFF)" if pedido.es_pedido_revendedora else "👤 Cliente"
    c.drawString(1.5*cm, y, f"Tipo: {tipo}")
    y -= 0.5*cm
    c.drawString(1.5*cm, y, f"Teléfono: {pedido.telefono_contacto}")
    y -= 0.5*cm
    c.drawString(1.5*cm, y, f"Ciudad: {pedido.ciudad}")
    y -= 0.5*cm
    c.drawString(1.5*cm, y, f"Dirección: {pedido.direccion_entrega}")
    
    # Método de pago y estado
    y -= 1*cm
    c.setFillColor(HexColor('#333333'))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.5*cm, y, "PAGO Y ESTADO")
    c.setFont("Helvetica", 10)
    c.setFillColor(gris)
    y -= 0.6*cm
    c.drawString(1.5*cm, y, f"Método: {pedido.get_metodo_pago_display()}")
    y -= 0.5*cm
    c.drawString(1.5*cm, y, f"Estado: {pedido.get_estado_display()}")
    if pedido.numero_referencia:
        y -= 0.5*cm
        c.drawString(1.5*cm, y, f"Referencia: {pedido.numero_referencia}")
    
    # Línea separadora
    y -= 0.8*cm
    c.setStrokeColor(rosa)
    c.setLineWidth(1)
    c.line(1.5*cm, y, ancho - 1.5*cm, y)
    
    # Productos
    y -= 1*cm
    c.setFillColor(HexColor('#333333'))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.5*cm, y, "PRODUCTOS")
    
    y -= 0.8*cm
    # Encabezado de tabla
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(blanco)
    c.setFillColor(rosa)
    c.rect(1.5*cm, y - 0.4*cm, ancho - 3*cm, 0.6*cm, fill=True, stroke=False)
    c.setFillColor(blanco)
    c.drawString(1.7*cm, y, "Producto")
    c.drawRightString(ancho - 4.5*cm, y, "Cant.")
    c.drawRightString(ancho - 1.7*cm, y, "Precio")
    
    y -= 0.8*cm
    c.setFont("Helvetica", 9)
    c.setFillColor(gris)
    
    for detalle in pedido.detalles.all():
        if y < 4*cm:  # Si queda poco espacio, nueva página
            c.showPage()
            y = alto - 2*cm
        
        c.drawString(1.7*cm, y, detalle.producto.nombre[:35])
        c.drawRightString(ancho - 4.5*cm, y, str(detalle.cantidad))
        c.drawRightString(ancho - 1.7*cm, y, f"Gs. {detalle.subtotal():,}")
        y -= 0.5*cm
    
    # Línea final
    y -= 0.5*cm
    c.setStrokeColor(dorado)
    c.setLineWidth(2)
    c.line(1.5*cm, y, ancho - 1.5*cm, y)
    
    # Total
    y -= 1*cm
    c.setFillColor(HexColor('#333333'))
    c.setFont("Helvetica-Bold", 16)
    c.drawString(1.5*cm, y, "TOTAL:")
    c.setFillColor(rosa)
    c.drawRightString(ancho - 1.5*cm, y, f"Gs. {pedido.total:,}")
    
    # Nota adicional
    if pedido.nota:
        y -= 1*cm
        c.setFont("Helvetica", 8)
        c.setFillColor(gris)
        c.drawString(1.5*cm, y, f"Nota: {pedido.nota}")
    
    # Pie de página
    c.setFont("Helvetica", 8)
    c.setFillColor(gris)
    c.drawString(1.5*cm, 2*cm, "SB Cosméticos - Natura & Avon Paraguay")
    c.drawRightString(ancho - 1.5*cm, 2*cm, "📞 0994-506-060")
    c.drawString(1.5*cm, 1.5*cm, "¡Gracias por tu compra!")
    
    # Guardar
    c.showPage()
    c.save()
    
    pdf = buffer.getvalue()
    buffer.close()
    return pdf