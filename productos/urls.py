from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('catalogo/', views.catalogo, name='catalogo'),   
    path('producto/<int:producto_id>/', views.detalle_producto, name='detalle_producto'),
    path('deseos/', views.lista_deseos, name='lista_deseos'),
    path('deseos/<int:producto_id>/', views.toggle_deseo, name='toggle_deseo'),
    path('valorar/<int:producto_id>/', views.valorar_producto, name='valorar_producto'),
]