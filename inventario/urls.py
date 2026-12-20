from django.urls import path
from . import views

urlpatterns = [

    # INICIO Y SESIONES

    path('', views.inicio,
         name='inicio'),

    path('login/', views.iniciar_sesion,
         name='iniciar_sesion'),

    path('logout/', views.cerrar_sesion,
         name='cerrar_sesion'),

    # PRODUCTOS

    path('productos/', views.listar_productos,
         name='listar_productos'),

    path('productos/nuevo/', views.crear_producto,
         name='crear_producto'),

    path('productos/editar/<int:id>/',
         views.editar_producto,
         name='editar_producto'),

    path('productos/eliminar/<int:id>/',
         views.eliminar_producto,
         name='eliminar_producto'),

    # VENTAS

    path('ventas/', views.listar_ventas,
         name='listar_ventas'),

    path('ventas/nueva/', views.registrar_venta,
         name='registrar_venta'),

    path('ventas/detalle/<int:id>/',
         views.detalle_venta,
         name='detalle_venta'),

    # USUARIOS

    path('usuarios/', views.listar_usuarios,
         name='listar_usuarios'),

    # REPORTES

    path('reportes/', views.reportes,
         name='reportes'),

]