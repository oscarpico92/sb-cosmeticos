import matplotlib
matplotlib.use('Agg')  # No abrir ventanas, solo guardar imágenes
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import os
from django.conf import settings
from io import BytesIO
import base64
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta


# Colores SB Cosméticos
ROSA = '#e91e63'
ROSA_OSCURO = '#c2185b'
DORADO = '#d4a017'
DORADO_CLARO = '#f4e4bc'
GRIS = '#999999'
VERDE = '#27ae60'
MORADO = '#8e44ad'
NARANJA = '#e67e22'


def grafico_ventas_mensuales(pedidos):
    """Gráfico de barras: Ventas por mes"""
    if not pedidos:
        return None
    
    # Agrupar por mes
    ventas_por_mes = {}
    for pedido in pedidos:
        mes = pedido.fecha.strftime('%b %Y')
        if mes not in ventas_por_mes:
            ventas_por_mes[mes] = 0
        ventas_por_mes[mes] += float(pedido.total)
    
    meses = list(ventas_por_mes.keys())[-6:]  # Últimos 6 meses
    valores = [ventas_por_mes[m] for m in meses]
    
    # Crear gráfico
    fig, ax = plt.subplots(figsize=(10, 5))
    barras = ax.bar(meses, valores, color=[ROSA, ROSA_OSCURO, DORADO, VERDE, MORADO, NARANJA], edgecolor='white')
    
    # Formatear
    ax.set_title('Ventas Mensuales - SB Cosméticos', fontsize=16, fontweight='bold', color=ROSA_OSCURO)
    ax.set_ylabel('Guaraníes (Gs.)', fontsize=12)
    ax.set_xlabel('Mes', fontsize=12)
    
    # Formatear números en guaraníes
    def formato_gs(x, p):
        if x >= 1000000:
            return f'Gs. {x/1000000:.1f}M'
        return f'Gs. {x/1000:.0f}K'
    
    ax.yaxis.set_major_formatter(FuncFormatter(formato_gs))
    
    # Agregar valores encima de las barras
    for barra in barras:
        altura = barra.get_height()
        ax.text(barra.get_x() + barra.get_width()/2., altura + 10000,
                f'Gs. {altura:,.0f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Guardar a base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
    buffer.seek(0)
    imagen_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()
    
    return imagen_base64


def grafico_productos_vendidos(pedidos):
    """Gráfico circular: Productos más vendidos"""
    from pedidos.models import DetallePedido
    
    if not pedidos:
        return None
    
    # Contar productos vendidos
    productos_vendidos = {}
    detalles = DetallePedido.objects.filter(pedido__in=pedidos)
    
    for detalle in detalles:
        nombre = detalle.producto.nombre[:25]
        if nombre not in productos_vendidos:
            productos_vendidos[nombre] = 0
        productos_vendidos[nombre] += detalle.cantidad
    
    # Top 5
    top = sorted(productos_vendidos.items(), key=lambda x: x[1], reverse=True)[:5]
    nombres = [t[0] for t in top]
    cantidades = [t[1] for t in top]
    
    colores = [ROSA, DORADO, VERDE, MORADO, NARANJA]
    
    fig, ax = plt.subplots(figsize=(8, 6))
    wedges, texts, autotexts = ax.pie(
        cantidades,
        labels=nombres,
        colors=colores[:len(nombres)],
        autopct='%1.1f%%',
        startangle=90,
        textprops={'fontsize': 10}
    )
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
    
    ax.set_title('Productos Más Vendidos', fontsize=16, fontweight='bold', color=ROSA_OSCURO)
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
    buffer.seek(0)
    imagen_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()
    
    return imagen_base64


def grafico_estados_pedidos(pedidos):
    """Gráfico de torta: Estados de pedidos"""
    if not pedidos:
        return None
    
    estados = {}
    for pedido in pedidos:
        estado = pedido.get_estado_display()
        if estado not in estados:
            estados[estado] = 0
        estados[estado] += 1
    
    etiquetas = list(estados.keys())
    valores = list(estados.values())
    colores_estados = {
        '🟡 Pendiente': '#f39c12',
        '🟢 Pagado': '#27ae60',
        '📦 Preparando': '#3498db',
        '✅ Entregado': '#2ecc71',
        '❌ Cancelado': '#e74c3c',
    }
    colores = [colores_estados.get(e, GRIS) for e in etiquetas]
    
    fig, ax = plt.subplots(figsize=(8, 6))
    wedges, texts, autotexts = ax.pie(
        valores,
        labels=etiquetas,
        colors=colores,
        autopct='%1.1f%%',
        startangle=90,
        textprops={'fontsize': 11}
    )
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
    
    ax.set_title('Estado de Pedidos', fontsize=16, fontweight='bold', color=ROSA_OSCURO)
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
    buffer.seek(0)
    imagen_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    plt.close()
    
    return imagen_base64