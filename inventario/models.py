
from django.db import models


class Usuario(models.Model):
    nombre_usuario = models.CharField(unique=True, max_length=40)
    clave = models.CharField(max_length=200)
    rol = models.CharField(max_length=50)
    fecha_creacion = models.DateTimeField(blank=True, null=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre_usuario

    class Meta:
        managed = False
        db_table = 'usuario'


class Producto(models.Model):
    descripcion = models.CharField(max_length=150)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField()
    id_usuario = models.ForeignKey(
        Usuario, models.DO_NOTHING, db_column='id_usuario'
    )
    fecha_registro = models.DateTimeField(blank=True, null=True)
    codigo_barras = models.CharField(
        max_length=100, blank=True, null=True
    )

    def __str__(self):
        return self.descripcion

    class Meta:
        managed = False
        db_table = 'producto'


class Venta(models.Model):
    id_usuario = models.ForeignKey(
        Usuario, models.DO_NOTHING,
        db_column='id_usuario', blank=True, null=True
    )
    fecha_venta = models.DateTimeField(blank=True, null=True)
    total_venta = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'venta'


class DetalleVenta(models.Model):
    id_venta = models.ForeignKey(
        Venta, models.DO_NOTHING,
        db_column='id_venta', blank=True, null=True
    )
    id_producto = models.ForeignKey(
        Producto, models.DO_NOTHING,
        db_column='id_producto', blank=True, null=True
    )
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(
        max_digits=10, decimal_places=2
    )

    class Meta:
        managed = False
        db_table = 'detalle_venta'
