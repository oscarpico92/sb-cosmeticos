from django.urls import path
from . import views

urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('panel/', views.panel_revendedora, name='panel_revendedora'),
    path('admin-panel/', views.panel_admin, name='panel_admin'),
    path('app/', views.app_movil, name='app_movil'),
    path('perfil/', views.perfil, name='perfil'),
    path('recuperar-password/', views.recuperar_password, name='recuperar_password'),
]