from PIL import Image, ImageDraw, ImageFont
import os

# Crear carpeta si no existe
os.makedirs('media/productos', exist_ok=True)

# Configuración
categorias = {
    'perfumeria': ('#e91e63', 'Perfumería'),
    'maquillaje': ('#c2185b', 'Maquillaje'),
    'corporal': ('#d4a017', 'Cuidado Corporal'),
    'facial': ('#27ae60', 'Cuidado Facial'),
    'capilar': ('#8e44ad', 'Cuidado Capilar'),
    'infantil': ('#e67e22', 'Infantil'),
}

for nombre, (color, texto) in categorias.items():
    # Crear imagen 400x400
    img = Image.new('RGB', (400, 400), color)
    draw = ImageDraw.Draw(img)
    
    # Dibujar texto
    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except:
        font = ImageFont.load_default()
    
    # Centrar texto
    bbox = draw.textbbox((0, 0), texto, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = (400 - w) / 2
    y = (400 - h) / 2
    
    draw.text((x, y), texto, fill='white', font=font)
    draw.text((x, y - 40), 'SB Cosméticos', fill='white', font=font)
    
    img.save(f'media/productos/{nombre}.png')
    print(f'✅ Creada: {nombre}.png')

print('\n🎉 Imágenes de muestra creadas!')