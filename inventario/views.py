from django.db.models import F, DecimalField, ExpressionWrapper
from django.db.models.functions import TruncMonth
import json
from django.db import DatabaseError
from django.db import connection, transaction, IntegrityError
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Q, Sum
from django.utils import timezone
from functools import wraps
from .models import Producto, DetalleVenta, Usuario, Venta
from .forms import ProductoForm


# ==========================================
# PROTECCION DE SESIONES
# ==========================================

def sesion_requerida(funcion):
    @wraps(funcion)
    def verificar(request, *args, **kwargs):

        usuario_id = request.session.get('usuario_id')

        if not usuario_id:
            return redirect('iniciar_sesion')

        usuario = Usuario.objects.filter(
            pk=usuario_id,
            activo=True
        ).first()

        if not usuario:
            request.session.flush()
            return redirect('iniciar_sesion')

        request.session['nombre_usuario'] = usuario.nombre_usuario
        request.session['rol'] = usuario.rol

        return funcion(request, *args, **kwargs)

    return verificar


def administrador_requerido(funcion):
    @wraps(funcion)
    @sesion_requerida
    def verificar(request, *args, **kwargs):

        if request.session.get('rol') != 'Admin - Product Owner':

            messages.error(
                request,
                'No tiene permisos para realizar esta operación.'
            )

            return redirect('inicio')

        return funcion(request, *args, **kwargs)

    return verificar

# ==========================================
# DASHBOARD PRINCIPAL
# ==========================================

@sesion_requerida
def inicio(request):

    total_productos = Producto.objects.count()

    total_usuarios = Usuario.objects.filter(activo=True).count()

    total_ventas = Venta.objects.count()

    total_ingresos = Venta.objects.aggregate(
        total=Sum('total_venta')
    )['total'] or 0

    total_stock = Producto.objects.aggregate(
        total=Sum('stock')
    )['total'] or 0

    stock_bajo = Producto.objects.filter(
        stock__lte=10
    ).count()

    ultimos_productos = Producto.objects.select_related(
        'id_usuario'
    ).order_by('-id')[:5]

    ultimas_ventas = Venta.objects.select_related(
        'id_usuario'
    ).order_by('-id')[:5]

    contexto = {
        'total_productos': total_productos,
        'total_usuarios': total_usuarios,
        'total_ventas': total_ventas,
        'total_ingresos': total_ingresos,
        'total_stock': total_stock,
        'stock_bajo': stock_bajo,
        'ultimos_productos': ultimos_productos,
        'ultimas_ventas': ultimas_ventas,
    }

    return render(
        request,
        'inventario/inicio.html',
        contexto
    )


# ==========================================
# LISTAR Y BUSCAR PRODUCTOS
# ==========================================

@sesion_requerida
def listar_productos(request):

    busqueda = request.GET.get('buscar', '').strip()

    productos = Producto.objects.select_related(
        'id_usuario'
    ).order_by('id')

    if busqueda:
        productos = productos.filter(
            Q(descripcion__icontains=busqueda) |
            Q(codigo_barras__icontains=busqueda)
        )

    return render(request, 'inventario/productos.html', {
        'productos': productos,
        'busqueda': busqueda,
        'total_productos': productos.count(),
    })


# ==========================================
# REGISTRAR PRODUCTOS
# ==========================================

@sesion_requerida
def crear_producto(request):

    if request.method == 'POST':

        form = ProductoForm(request.POST)

        if form.is_valid():

            producto = form.save(commit=False)
            producto.fecha_registro = timezone.now()
            producto.save()

            messages.success(
                request,
                'Producto registrado correctamente.'
            )

            return redirect('listar_productos')

    else:
        form = ProductoForm()

    return render(request, 'inventario/producto_form.html', {
        'form': form,
        'titulo': 'Registrar producto',
    })


# ==========================================
# EDITAR PRODUCTOS
# ==========================================

@sesion_requerida
def editar_producto(request, id):

    producto = get_object_or_404(Producto, pk=id)

    if request.method == 'POST':

        form = ProductoForm(request.POST, instance=producto)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Producto actualizado correctamente.'
            )

            return redirect('listar_productos')

    else:
        form = ProductoForm(instance=producto)

    return render(request, 'inventario/producto_form.html', {
        'form': form,
        'titulo': 'Editar producto',
    })


# ==========================================
# ELIMINAR PRODUCTOS
# ==========================================

@sesion_requerida
def eliminar_producto(request, id):

    producto = get_object_or_404(Producto, pk=id)

    if request.method == 'POST':

        if DetalleVenta.objects.filter(
            id_producto=producto
        ).exists():

            messages.error(
                request,
                'No se puede eliminar un producto asociado a ventas.'
            )

        else:

            try:

                with transaction.atomic():
                    producto.delete()

                messages.success(
                    request,
                    'Producto eliminado correctamente.'
                )

            except IntegrityError:

                messages.error(
                    request,
                    'El producto tiene registros asociados.'
                )

        return redirect('listar_productos')

    return render(request, 'inventario/producto_eliminar.html', {
        'producto': producto,
    })


# ==========================================
# INICIAR SESION CON POSTGRESQL
# ==========================================

def iniciar_sesion(request):

    if request.session.get('usuario_id'):
        return redirect('inicio')

    error = None

    if request.method == 'POST':

        usuario = request.POST.get('usuario', '').strip()
        clave = request.POST.get('clave', '')

        with transaction.atomic():

            with connection.cursor() as cursor:

                cursor.execute(
                    "CALL public.sp_login_usuario(%s, %s, %s::refcursor)",
                    [usuario, clave, 'cursor_login']
                )

                cursor.execute(
                    "FETCH ALL FROM cursor_login"
                )

                resultado = cursor.fetchone()

        if resultado:

            request.session.cycle_key()

            request.session['usuario_id'] = resultado[0]
            request.session['nombre_usuario'] = usuario
            request.session['rol'] = resultado[1]

            return redirect('inicio')

        error = 'Usuario o contraseña incorrectos.'

    return render(
        request,
        'inventario/login.html',
        {'error': error}
    )


# ==========================================
# CERRAR SESION
# ==========================================

@require_POST
def cerrar_sesion(request):

    request.session.flush()

    return redirect('iniciar_sesion')
# ==========================================
# MODULO DE VENTAS
# ==========================================

@sesion_requerida
def listar_ventas(request):

    ventas = Venta.objects.select_related(
        'id_usuario'
    ).order_by('-id')

    return render(request, 'inventario/ventas.html', {
        'ventas': ventas,
        'total_ventas': ventas.count(),
    })


# ==========================================
# REGISTRAR NUEVA VENTA
# ==========================================

@sesion_requerida
def registrar_venta(request):

    productos = Producto.objects.filter(
        stock__gt=0
    ).order_by('descripcion')

    if request.method == 'POST':

        try:
            datos = json.loads(
                request.POST.get('productos', '[]')
            )

            if not isinstance(datos, list) or not datos:
                raise ValueError(
                    'Debe agregar al menos un producto.'
                )

            with transaction.atomic():

                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        CALL public.sp_registrar_venta(
                            %s, %s::jsonb, %s
                        )
                        """,
                        [
                            request.session['usuario_id'],
                            json.dumps(datos),
                            None
                        ]
                    )

                    resultado = cursor.fetchone()

                    id_venta = resultado[0]

            messages.success(
                request,
                'Venta registrada correctamente.'
            )

            return redirect(
                'detalle_venta',
                id=id_venta
            )

        except (ValueError, TypeError):
            messages.error(
                request,
                'Verifique los productos y cantidades.'
            )

        except DatabaseError:
            messages.error(
                request,
                'No se pudo registrar la venta. '
                'Verifique el stock disponible.'
            )

    return render(
        request,
        'inventario/venta_form.html',
        {'productos': productos}
    )


# ==========================================
# CONSULTAR DETALLE DE VENTA
# ==========================================

@sesion_requerida
def detalle_venta(request, id):

    venta = get_object_or_404(Venta, pk=id)

    detalles = DetalleVenta.objects.filter(
        id_venta=venta
    ).select_related('id_producto')

    for detalle in detalles:
        detalle.subtotal = (
            detalle.cantidad *
            detalle.precio_unitario
        )

    return render(
        request,
        'inventario/venta_detalle.html',
        {
            'venta': venta,
            'detalles': detalles,
        }
    )

# ==========================================
# MODULO DE GESTION DE USUARIOS
# ==========================================

@administrador_requerido
def listar_usuarios(request):

    busqueda = request.GET.get('buscar', '').strip()

    usuarios = Usuario.objects.filter(
        activo=True
    ).order_by('nombre_usuario')

    if busqueda:
        usuarios = usuarios.filter(
            Q(nombre_usuario__icontains=busqueda) |
            Q(rol__icontains=busqueda)
        )

    contexto = {
        'usuarios': usuarios,
        'busqueda': busqueda,
        'total_usuarios': Usuario.objects.filter(
            activo=True
        ).count(),
        'total_inactivos': Usuario.objects.filter(
            activo=False
        ).count(),
        'total_administradores': Usuario.objects.filter(
            activo=True,
            rol='Admin - Product Owner'
        ).count(),
    }

    return render(
        request,
        'inventario/usuarios.html',
        contexto
    )


# ==========================================
# REGISTRAR USUARIOS
# ==========================================

@administrador_requerido
def crear_usuario(request):

    if request.method == 'POST':

        nombre = request.POST.get(
            'nombre_usuario', ''
        ).strip()

        clave = request.POST.get('clave', '')

        rol = request.POST.get('rol', '').strip()

        if not nombre or not clave or not rol:

            messages.error(
                request,
                'Complete todos los campos.'
            )

        elif len(nombre) > 40 or len(rol) > 50:

            messages.error(
                request,
                'El nombre o el rol supera la longitud permitida.'
            )

        elif len(clave) < 4 or len(clave.encode('utf-8')) > 72:

            messages.error(
                request,
                'La contraseña debe tener al menos 4 caracteres '
                'y no superar 72 bytes.'
            )

        elif Usuario.objects.filter(
            nombre_usuario__iexact=nombre
        ).exists():

            messages.error(
                request,
                'El nombre de usuario ya existe.'
            )

        else:

            try:

                with transaction.atomic():

                    with connection.cursor() as cursor:

                        cursor.execute(
                            """
                            SELECT public.fn_insertar_usuario(
                                %s, %s, %s
                            )
                            """,
                            [nombre, clave, rol]
                        )

                messages.success(
                    request,
                    'Usuario registrado correctamente.'
                )

                return redirect('listar_usuarios')

            except DatabaseError:

                messages.error(
                    request,
                    'No se pudo registrar el usuario.'
                )

    return render(
        request,
        'inventario/usuario_form.html',
        {
            'titulo': 'Registrar usuario',
            'usuario': None,
        }
    )


# ==========================================
# EDITAR USUARIOS
# ==========================================

@administrador_requerido
def editar_usuario(request, id):

    usuario = get_object_or_404(Usuario, pk=id)

    if request.method == 'POST':

        nombre = request.POST.get(
            'nombre_usuario', ''
        ).strip()

        rol = request.POST.get('rol', '').strip()

        clave = request.POST.get('clave', '')

        if usuario.pk == request.session['usuario_id']:
            rol = 'Admin - Product Owner'

        if not nombre or not rol:

            messages.error(
                request,
                'Complete los campos obligatorios.'
            )

        elif len(nombre) > 40 or len(rol) > 50:

            messages.error(
                request,
                'El nombre o el rol supera la longitud permitida.'
            )

        elif clave and (
            len(clave) < 4 or len(clave.encode('utf-8')) > 72
        ):

            messages.error(
                request,
                'La contraseña debe tener al menos 4 caracteres '
                'y no superar 72 bytes.'
            )

        elif Usuario.objects.filter(
            nombre_usuario__iexact=nombre
        ).exclude(pk=id).exists():

            messages.error(
                request,
                'El nombre de usuario ya existe.'
            )

        else:

            try:

                with transaction.atomic():

                    Usuario.objects.filter(pk=id).update(
                        nombre_usuario=nombre,
                        rol=rol
                    )

                    if clave:

                        with connection.cursor() as cursor:

                            cursor.execute(
                                """
                                UPDATE public.usuario
                                SET clave = crypt(
                                    %s, gen_salt('bf', 12)
                                )
                                WHERE id = %s
                                """,
                                [clave, id]
                            )

                if id == request.session['usuario_id']:

                    request.session['nombre_usuario'] = nombre
                    request.session['rol'] = rol

                messages.success(
                    request,
                    'Usuario actualizado correctamente.'
                )

                return redirect('listar_usuarios')

            except DatabaseError:

                messages.error(
                    request,
                    'No se pudo actualizar el usuario.'
                )

    return render(
        request,
        'inventario/usuario_form.html',
        {
            'titulo': 'Editar usuario',
            'usuario': usuario,
        }
    )


# ==========================================
# DESACTIVAR USUARIOS
# ==========================================

@administrador_requerido
@require_POST
def desactivar_usuario(request, id):

    usuario = get_object_or_404(Usuario, pk=id)

    if usuario.pk == request.session['usuario_id']:

        messages.error(
            request,
            'No puede desactivar su propia cuenta.'
        )

        return redirect('listar_usuarios')

    Usuario.objects.filter(pk=id).update(activo=False)

    messages.success(
        request,
        'Usuario desactivado correctamente.'
    )

    return redirect('listar_usuarios')


# ==========================================
# LISTAR USUARIOS INACTIVOS
# ==========================================

@administrador_requerido
def usuarios_inactivos(request):

    usuarios = Usuario.objects.filter(
        activo=False
    ).order_by('nombre_usuario')

    return render(
        request,
        'inventario/usuarios_inactivos.html',
        {'usuarios': usuarios}
    )


# ==========================================
# REACTIVAR USUARIOS
# ==========================================

@administrador_requerido
@require_POST
def activar_usuario(request, id):

    usuario = get_object_or_404(Usuario, pk=id)

    Usuario.objects.filter(pk=id).update(activo=True)

    messages.success(
        request,
        'Usuario activado correctamente.'
    )

    return redirect('usuarios_inactivos')


# ==========================================
# MODULO DE USUARIOS
# ==========================================

@sesion_requerida
def listar_usuarios(request):

    usuarios = Usuario.objects.filter(
        activo=True
    ).order_by('id')

    return render(
        request,
        'inventario/usuarios.html',
        {
            'usuarios': usuarios,
            'total_usuarios': usuarios.count(),
        }
    )

# ==========================================
# MODULO DE REPORTES Y ESTADISTICAS
# ==========================================

@sesion_requerida
def reportes(request):

    # Indicadores generales

    total_ventas = Venta.objects.count()

    total_productos = Producto.objects.count()

    total_ingresos = Venta.objects.aggregate(
        total=Sum('total_venta')
    )['total'] or 0

    total_stock = Producto.objects.aggregate(
        total=Sum('stock')
    )['total'] or 0

    # Ingresos agrupados por mes

    ventas_mensuales = (
        Venta.objects
        .filter(fecha_venta__isnull=False)
        .annotate(mes=TruncMonth('fecha_venta'))
        .values('mes')
        .annotate(total=Sum('total_venta'))
        .order_by('mes')
    )

    nombres_meses = [
        'Enero', 'Febrero', 'Marzo',
        'Abril', 'Mayo', 'Junio',
        'Julio', 'Agosto', 'Septiembre',
        'Octubre', 'Noviembre', 'Diciembre'
    ]

    meses = []
    ingresos_mensuales = []

    for venta in ventas_mensuales:

        fecha = venta['mes']

        meses.append(
            f"{nombres_meses[fecha.month - 1]} {fecha.year}"
        )

        ingresos_mensuales.append(
            float(venta['total'] or 0)
        )

    # Ranking de productos mas vendidos

    productos_vendidos = list(
        DetalleVenta.objects
        .filter(id_producto__isnull=False)
        .values(
            'id_producto',
            'id_producto__descripcion'
        )
        .annotate(
            cantidad_total=Sum('cantidad'),

            ingresos=Sum(
                ExpressionWrapper(
                    F('cantidad') * F('precio_unitario'),
                    output_field=DecimalField(
                        max_digits=18,
                        decimal_places=2
                    )
                )
            )
        )
        .order_by('-cantidad_total', 'id_producto')[:10]
    )

    # Datos para el grafico de productos

    nombres_productos = [
        producto['id_producto__descripcion']
        for producto in productos_vendidos
    ]

    cantidades_productos = [
        producto['cantidad_total']
        for producto in productos_vendidos
    ]

    # Productos con stock bajo

    productos_stock_bajo = Producto.objects.filter(
        stock__lte=10
    ).order_by('stock')

    # Enviar informacion a la plantilla HTML

    contexto = {
        'total_ventas': total_ventas,
        'total_productos': total_productos,
        'total_ingresos': total_ingresos,
        'total_stock': total_stock,
        'meses': meses,
        'ingresos_mensuales': ingresos_mensuales,
        'productos_vendidos': productos_vendidos,
        'nombres_productos': nombres_productos,
        'cantidades_productos': cantidades_productos,
        'productos_stock_bajo': productos_stock_bajo,
    }

    return render(
        request,
        'inventario/reportes.html',
        contexto
    )