from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.contrib import messages
from django.http import HttpResponseForbidden
from functools import wraps

def role_required(*roles):
    """Decorador que restringe el acceso a uno o más roles de grupo."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.groups.filter(name__in=roles).exists():
                return HttpResponseForbidden('No tienes permiso para acceder a esta página.')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

# login
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            grupos = user.groups.values_list('name', flat=True)
            if 'Administrador' in grupos:
                return redirect('dashboard_admin')
            elif 'Veterinario' in grupos:
                return redirect('dashboard_vet')
            elif 'Recepcionista' in grupos:
                return redirect('dashboard_recep')
            else:
                return redirect('dashboard_admin')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')
    return render(request, 'login.html')

# logout
def logout_view(request):
    logout(request)
    return redirect('login')

# dashboard administrador
@login_required
@role_required('Administrador')
def dashboard_admin(request):
    with connection.cursor() as cursor:
        cursor.execute("select count(*) from duenos")
        total_duenos = cursor.fetchone()[0]
        cursor.execute("select count(*) from mascotas")
        total_mascotas = cursor.fetchone()[0]
        cursor.execute("select count(*) from consultas")
        total_consultas = cursor.fetchone()[0]
        cursor.execute("select count(*) from veterinarios where estado = 'Activo'")
        total_vets = cursor.fetchone()[0]
        cursor.execute("select count(*) from consultas where estado = 'Pendiente'")
        consultas_pendientes = cursor.fetchone()[0]
        cursor.execute("select count(*) from facturas")
        total_facturas = cursor.fetchone()[0]
        cursor.execute("""
            select top 5 c.consulta_id, m.nombre, v.nombre_completo, c.estado, c.fecha_consulta
            from consultas c
            inner join mascotas m  on c.mascota_id    = m.mascota_id
            inner join veterinarios v on c.veterinario_id = v.veterinario_id
            order by c.fecha_consulta desc
        """)
        consultas_recientes = cursor.fetchall()
    context = {
        'total_duenos': total_duenos,
        'total_mascotas': total_mascotas,
        'total_consultas': total_consultas,
        'total_vets': total_vets,
        'consultas_pendientes': consultas_pendientes,
        'total_facturas': total_facturas,
        'consultas_recientes': consultas_recientes,
    }
    return render(request, 'dashboard_admin.html', context)

# dashboard veterinario
@login_required
@role_required('Veterinario')
def dashboard_vet(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            select top 10 c.consulta_id, m.nombre as mascota,
                   c.motivo, c.estado, c.fecha_consulta
            from consultas c
            inner join mascotas m on c.mascota_id = m.mascota_id
            order by c.fecha_consulta desc
        """)
        consultas = cursor.fetchall()
        cursor.execute("select count(*) from consultas where estado = 'Pendiente'")
        total_pendientes = cursor.fetchone()[0]
        cursor.execute("select count(*) from consultas where estado = 'En Proceso'")
        total_en_proceso = cursor.fetchone()[0]
        cursor.execute("select count(*) from consultas where estado = 'Atendida'")
        total_atendidas = cursor.fetchone()[0]
        cursor.execute("select count(*) from tratamientos")
        total_tratamientos = cursor.fetchone()[0]
    return render(request, 'dashboard_vet.html', {
        'consultas': consultas,
        'total_pendientes': total_pendientes,
        'total_en_proceso': total_en_proceso,
        'total_atendidas': total_atendidas,
        'total_tratamientos': total_tratamientos,
    })

# dashboard recepcionista
@login_required
@role_required('Recepcionista')
def dashboard_recep(request):
    with connection.cursor() as cursor:
        cursor.execute("select top 5 dueno_id, nombre_completo, email, telefono from duenos order by dueno_id desc")
        duenos = cursor.fetchall()
        cursor.execute("select top 5 mascota_id, nombre, especie, raza, edad from mascotas order by mascota_id desc")
        mascotas = cursor.fetchall()
        cursor.execute("select count(*) from duenos")
        total_duenos = cursor.fetchone()[0]
        cursor.execute("select count(*) from mascotas")
        total_mascotas = cursor.fetchone()[0]
        cursor.execute("select count(*) from consultas where estado = 'Pendiente'")
        total_pendientes = cursor.fetchone()[0]
        cursor.execute("select count(*) from facturas")
        total_facturas = cursor.fetchone()[0]
    return render(request, 'dashboard_recep.html', {
        'duenos': duenos,
        'mascotas': mascotas,
        'total_duenos': total_duenos,
        'total_mascotas': total_mascotas,
        'total_pendientes': total_pendientes,
        'total_facturas': total_facturas,
    })
# lista duenos
@login_required
def lista_duenos(request):
    is_admin = request.user.groups.filter(name='Administrador').exists()
    with connection.cursor() as cursor:
        cursor.execute("""
            select dueno_id, nombre_completo, email, telefono, direccion,
                   convert(varchar(max), numero_documento) as numero_documento
            from duenos order by dueno_id desc
        """)
        duenos = cursor.fetchall()
    return render(request, 'lista_duenos.html', {'duenos': duenos, 'is_admin': is_admin})

# lista mascotas
@login_required
def lista_mascotas(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            select m.mascota_id, m.nombre, m.especie, m.raza, m.edad, m.peso, d.nombre_completo
            from mascotas m
            inner join duenos d on m.dueno_id = d.dueno_id
            order by m.mascota_id desc
        """)
        mascotas = cursor.fetchall()
    return render(request, 'lista_mascotas.html', {'mascotas': mascotas})

# lista consultas
@login_required
def lista_consultas(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            select c.consulta_id, m.nombre as mascota, v.nombre_completo as veterinario,
                   c.fecha_consulta, c.motivo, c.estado
            from consultas c
            inner join mascotas m on c.mascota_id = m.mascota_id
            inner join veterinarios v on c.veterinario_id = v.veterinario_id
            order by c.fecha_consulta desc
        """)
        consultas = cursor.fetchall()
    return render(request, 'lista_consultas.html', {'consultas': consultas})

# ranking veterinarios
@login_required
def ranking_vets(request):
    with connection.cursor() as cursor:
        cursor.execute("select * from vw_ranking_veterinarios")
        ranking = cursor.fetchall()
    return render(request, 'ranking_vets.html', {'ranking': ranking})
# formulario registrar dueno
@login_required
def registrar_dueno(request):
    if request.method == 'POST':
        nombre   = request.POST.get('nombre_completo')
        email    = request.POST.get('email')
        telefono = request.POST.get('telefono')
        direccion = request.POST.get('direccion')
        tipo_doc  = request.POST.get('tipo_documento')
        num_doc   = request.POST.get('numero_documento')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "exec sp_registrar_dueno %s, %s, %s, %s, %s, %s",
                    [nombre, email, telefono, direccion, tipo_doc, num_doc]
                )
            messages.success(request, 'Dueno registrado correctamente.')
            return redirect('lista_duenos')
        except Exception as e:
            messages.error(request, f'Error al registrar: {e}')
    return render(request, 'form_dueno.html')


# formulario registrar mascota
@login_required
def registrar_mascota(request):
    with connection.cursor() as cursor:
        cursor.execute("select dueno_id, nombre_completo from duenos order by nombre_completo")
        duenos = cursor.fetchall()

    if request.method == 'POST':
        nombre   = request.POST.get('nombre')
        especie  = request.POST.get('especie')
        raza     = request.POST.get('raza')
        edad     = request.POST.get('edad')
        peso     = request.POST.get('peso')
        dueno_id = request.POST.get('dueno_id')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "insert into mascotas (nombre, especie, raza, edad, peso, dueno_id, fecha_modificacion) values (%s, %s, %s, %s, %s, %s, GETDATE())",
                    [nombre, especie, raza, edad, peso, dueno_id]
                )
            messages.success(request, 'Mascota registrada correctamente.')
            return redirect('lista_mascotas')
        except Exception as e:
            messages.error(request, f'Error al registrar: {e}')
    return render(request, 'form_mascota.html', {'duenos': duenos})


# formulario registrar consulta
@login_required
def registrar_consulta(request):
    with connection.cursor() as cursor:
        cursor.execute("select mascota_id, nombre from mascotas order by nombre")
        mascotas = cursor.fetchall()
        cursor.execute("select veterinario_id, nombre_completo from veterinarios where estado = 'Activo' order by nombre_completo")
        veterinarios = cursor.fetchall()

    if request.method == 'POST':
        mascota_id     = request.POST.get('mascota_id')
        veterinario_id = request.POST.get('veterinario_id')
        motivo         = request.POST.get('motivo')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "exec sp_registrar_consulta %s, %s, %s",
                    [mascota_id, veterinario_id, motivo]
                )
            messages.success(request, 'Consulta registrada correctamente.')
            return redirect('lista_consultas')
        except Exception as e:
            messages.error(request, f'Error al registrar: {e}')
    return render(request, 'form_consulta.html', {'mascotas': mascotas, 'veterinarios': veterinarios})

# cambiar estado de consulta (solo veterinario)
@login_required
@role_required('Veterinario')
def cambiar_estado_consulta(request, consulta_id):
    
    if request.method == 'POST':
        nuevo_estado = request.POST.get('estado')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "update consultas set estado = %s, fecha_modificacion = getdate() where consulta_id = %s",
                    [nuevo_estado, consulta_id]
                )
            messages.success(request, 'Estado actualizado correctamente.')
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return redirect('dashboard_vet')

# lista facturas (administrador y recepcionista)
@login_required
@role_required('Administrador', 'Recepcionista')
def lista_facturas(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            select f.factura_id, m.nombre as mascota, v.nombre_completo as veterinario,
                   f.fecha, f.total, f.metodo_pago
            from facturas f
            inner join consultas c  on f.consulta_id = c.consulta_id
            inner join mascotas m   on c.mascota_id = m.mascota_id
            inner join veterinarios v on c.veterinario_id = v.veterinario_id
            order by f.factura_id desc
        """)
        facturas = cursor.fetchall()
    return render(request, 'lista_facturas.html', {'facturas': facturas})


# detalle de una factura (administrador y recepcionista)
@login_required
@role_required('Administrador', 'Recepcionista')
def detalle_factura(request, factura_id):
    is_admin = request.user.groups.filter(name='Administrador').exists()
    with connection.cursor() as cursor:
        cursor.execute("""
            select f.factura_id, m.nombre as mascota, v.nombre_completo as veterinario,
                   f.fecha, f.total, f.metodo_pago,
                   convert(varchar(max), f.referencia_pago) as referencia_pago
            from facturas f
            inner join consultas c   on f.consulta_id = c.consulta_id
            inner join mascotas m    on c.mascota_id = m.mascota_id
            inner join veterinarios v on c.veterinario_id = v.veterinario_id
            where f.factura_id = %s
        """, [factura_id])
        factura = cursor.fetchone()

        cursor.execute("""
            select concepto, cantidad, precio_unitario, subtotal
            from detalle_facturas
            where factura_id = %s
        """, [factura_id])
        detalles = cursor.fetchall()
    return render(request, 'detalle_factura.html', {
        'factura': factura,
        'detalles': detalles,
        'is_admin': is_admin,
    })

# formulario registrar tratamiento (solo veterinario)
@login_required
@role_required('Veterinario')
def registrar_tratamiento(request):

    with connection.cursor() as cursor:
        cursor.execute("""
            select c.consulta_id, m.nombre as mascota, c.motivo
            from consultas c
            inner join mascotas m on c.mascota_id = m.mascota_id
            where c.estado = 'Pendiente' or c.estado = 'En Proceso'
            order by c.fecha_consulta desc
        """)
        consultas = cursor.fetchall()

    if request.method == 'POST':
        consulta_id   = request.POST.get('consulta_id')
        diagnostico   = request.POST.get('diagnostico')
        tratamiento   = request.POST.get('tratamiento')
        observaciones = request.POST.get('observaciones')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "exec sp_registrar_tratamiento %s, %s, %s, %s",
                    [consulta_id, diagnostico, tratamiento, observaciones]
                )
            messages.success(request, 'Tratamiento registrado correctamente.')
            return redirect('dashboard_vet')
        except Exception as e:
            messages.error(request, f'Error al registrar: {e}')

    return render(request, 'form_tratamiento.html', {'consultas': consultas})

# formulario registrar factura (administrador y recepcionista)
@login_required
@role_required('Administrador', 'Recepcionista')
def registrar_factura(request):

    with connection.cursor() as cursor:
        cursor.execute("""
            select c.consulta_id, m.nombre as mascota, v.nombre_completo as veterinario, c.motivo
            from consultas c
            inner join mascotas m on c.mascota_id = m.mascota_id
            inner join veterinarios v on c.veterinario_id = v.veterinario_id
            where c.estado = 'Atendida'
            order by c.fecha_consulta desc
        """)
        consultas = cursor.fetchall()

    if request.method == 'POST':
        consulta_id = request.POST.get('consulta_id')
        metodo_pago = request.POST.get('metodo_pago')
        conceptos   = request.POST.getlist('concepto')
        cantidades  = request.POST.getlist('cantidad')
        precios     = request.POST.getlist('precio_unitario')

        if not consulta_id or not metodo_pago:
            messages.error(request, 'Selecciona una consulta y un método de pago.')
            return render(request, 'form_factura.html', {'consultas': consultas})

        lineas = [(c, int(q or 1), float(p or 0)) for c, q, p in zip(conceptos, cantidades, precios) if c and c.strip()]
        total = sum(q * p for _, q, p in lineas)

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "insert into facturas (consulta_id, total, metodo_pago, fecha, fecha_modificacion) "
                    "values (%s, %s, %s, CAST(GETDATE() AS DATE), GETDATE())",
                    [consulta_id, total, metodo_pago]
                )
                cursor.execute("SELECT SCOPE_IDENTITY()")
                factura_id = int(cursor.fetchone()[0])
                for concepto, cantidad, precio in lineas:
                    subtotal = cantidad * precio
                    cursor.execute(
                        "insert into detalle_facturas (factura_id, concepto, cantidad, precio_unitario, subtotal, fecha_modificacion) values (%s, %s, %s, %s, %s, GETDATE())",
                        [factura_id, concepto, cantidad, precio, subtotal]
                    )
            messages.success(request, 'Factura registrada correctamente.')
            return redirect('lista_facturas')
        except Exception as e:
            messages.error(request, f'Error al registrar: {e}')

    return render(request, 'form_factura.html', {'consultas': consultas})


# lista tratamientos (administrador y veterinario)
@login_required
@role_required('Administrador', 'Veterinario')
def lista_tratamientos(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            select t.tratamiento_id, m.nombre as mascota, v.nombre_completo as veterinario,
                   convert(varchar(max), t.diagnostico)   as diagnostico,
                   convert(varchar(max), t.tratamiento)   as tratamiento,
                   convert(varchar(max), t.observaciones) as observaciones,
                   t.fecha_modificacion
            from tratamientos t
            inner join consultas c   on t.consulta_id = c.consulta_id
            inner join mascotas m    on c.mascota_id  = m.mascota_id
            inner join veterinarios v on c.veterinario_id = v.veterinario_id
            order by t.tratamiento_id desc
        """)
        tratamientos = cursor.fetchall()
    return render(request, 'lista_tratamientos.html', {'tratamientos': tratamientos})


# eliminar dueno (solo administrador)
@login_required
@role_required('Administrador')
def eliminar_dueno(request, dueno_id):
    if request.method == 'POST':
        try:
            with connection.cursor() as cursor:
                cursor.execute("delete from duenos where dueno_id = %s", [dueno_id])
            messages.success(request, 'Dueño eliminado correctamente.')
        except Exception as e:
            messages.error(request, f'No se pudo eliminar: {e}')
    return redirect('lista_duenos')


# eliminar mascota (solo administrador)
@login_required
@role_required('Administrador')
def eliminar_mascota(request, mascota_id):
    if request.method == 'POST':
        try:
            with connection.cursor() as cursor:
                cursor.execute("delete from mascotas where mascota_id = %s", [mascota_id])
            messages.success(request, 'Mascota eliminada correctamente.')
        except Exception as e:
            messages.error(request, f'No se pudo eliminar: {e}')
    return redirect('lista_mascotas')


# eliminar consulta (solo administrador)
@login_required
@role_required('Administrador')
def eliminar_consulta(request, consulta_id):
    if request.method == 'POST':
        try:
            with connection.cursor() as cursor:
                cursor.execute("delete from consultas where consulta_id = %s", [consulta_id])
            messages.success(request, 'Consulta eliminada correctamente.')
        except Exception as e:
            messages.error(request, f'No se pudo eliminar: {e}')
    return redirect('lista_consultas')


# eliminar factura (solo administrador)
@login_required
@role_required('Administrador')
def eliminar_factura(request, factura_id):
    if request.method == 'POST':
        try:
            with connection.cursor() as cursor:
                cursor.execute("delete from detalle_facturas where factura_id = %s", [factura_id])
                cursor.execute("delete from facturas where factura_id = %s", [factura_id])
            messages.success(request, 'Factura eliminada correctamente.')
        except Exception as e:
            messages.error(request, f'No se pudo eliminar: {e}')
    return redirect('lista_facturas')


# eliminar tratamiento (administrador y veterinario)
@login_required
@role_required('Administrador', 'Veterinario')
def eliminar_tratamiento(request, tratamiento_id):
    if request.method == 'POST':
        try:
            with connection.cursor() as cursor:
                cursor.execute("delete from tratamientos where tratamiento_id = %s", [tratamiento_id])
            messages.success(request, 'Tratamiento eliminado correctamente.')
        except Exception as e:
            messages.error(request, f'No se pudo eliminar: {e}')
    return redirect('lista_tratamientos')


# editar dueno (solo administrador)
@login_required
@role_required('Administrador')
def editar_dueno(request, dueno_id):
    with connection.cursor() as cursor:
        cursor.execute(
            "select dueno_id, nombre_completo, email, telefono, direccion, tipo_documento from duenos where dueno_id = %s",
            [dueno_id]
        )
        dueno = cursor.fetchone()
    if not dueno:
        messages.error(request, 'Dueño no encontrado.')
        return redirect('lista_duenos')
    if request.method == 'POST':
        nombre    = request.POST.get('nombre_completo')
        email     = request.POST.get('email')
        telefono  = request.POST.get('telefono')
        direccion = request.POST.get('direccion')
        tipo_doc  = request.POST.get('tipo_documento')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "update duenos set nombre_completo=%s, email=%s, telefono=%s, direccion=%s, tipo_documento=%s, fecha_modificacion=GETDATE() where dueno_id=%s",
                    [nombre, email, telefono, direccion, tipo_doc, dueno_id]
                )
            messages.success(request, 'Dueño actualizado correctamente.')
            return redirect('lista_duenos')
        except Exception as e:
            messages.error(request, f'Error al actualizar: {e}')
    return render(request, 'form_editar_dueno.html', {'dueno': dueno})


# editar mascota (solo administrador)
@login_required
@role_required('Administrador')
def editar_mascota(request, mascota_id):
    with connection.cursor() as cursor:
        cursor.execute(
            "select mascota_id, nombre, especie, raza, edad, peso, dueno_id from mascotas where mascota_id = %s",
            [mascota_id]
        )
        mascota = cursor.fetchone()
        cursor.execute("select dueno_id, nombre_completo from duenos order by nombre_completo")
        duenos = cursor.fetchall()
    if not mascota:
        messages.error(request, 'Mascota no encontrada.')
        return redirect('lista_mascotas')
    if request.method == 'POST':
        nombre   = request.POST.get('nombre')
        especie  = request.POST.get('especie')
        raza     = request.POST.get('raza')
        edad     = request.POST.get('edad')
        peso     = request.POST.get('peso')
        dueno_id = request.POST.get('dueno_id')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "update mascotas set nombre=%s, especie=%s, raza=%s, edad=%s, peso=%s, dueno_id=%s, fecha_modificacion=GETDATE() where mascota_id=%s",
                    [nombre, especie, raza, edad, peso, dueno_id, mascota_id]
                )
            messages.success(request, 'Mascota actualizada correctamente.')
            return redirect('lista_mascotas')
        except Exception as e:
            messages.error(request, f'Error al actualizar: {e}')
    return render(request, 'form_editar_mascota.html', {'mascota': mascota, 'duenos': duenos})


# editar consulta (solo administrador)
@login_required
@role_required('Administrador')
def editar_consulta(request, consulta_id):
    with connection.cursor() as cursor:
        cursor.execute(
            "select consulta_id, motivo, estado, mascota_id, veterinario_id from consultas where consulta_id = %s",
            [consulta_id]
        )
        consulta = cursor.fetchone()
    if not consulta:
        messages.error(request, 'Consulta no encontrada.')
        return redirect('lista_consultas')
    if request.method == 'POST':
        motivo = request.POST.get('motivo')
        estado = request.POST.get('estado')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "update consultas set motivo=%s, estado=%s, fecha_modificacion=getdate() where consulta_id=%s",
                    [motivo, estado, consulta_id]
                )
            messages.success(request, 'Consulta actualizada correctamente.')
            return redirect('lista_consultas')
        except Exception as e:
            messages.error(request, f'Error al actualizar: {e}')
    return render(request, 'form_editar_consulta.html', {'consulta': consulta})


# editar tratamiento (administrador y veterinario)
@login_required
@role_required('Administrador', 'Veterinario')
def editar_tratamiento(request, tratamiento_id):
    with connection.cursor() as cursor:
        cursor.execute("""
            select t.tratamiento_id,
                   convert(varchar(max), t.diagnostico)   as diagnostico,
                   convert(varchar(max), t.tratamiento)   as tratamiento,
                   convert(varchar(max), t.observaciones) as observaciones
            from tratamientos t where t.tratamiento_id = %s
        """, [tratamiento_id])
        tratamiento = cursor.fetchone()
    if not tratamiento:
        messages.error(request, 'Tratamiento no encontrado.')
        return redirect('lista_tratamientos')
    if request.method == 'POST':
        diagnostico   = request.POST.get('diagnostico')
        trat          = request.POST.get('tratamiento')
        observaciones = request.POST.get('observaciones')
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "update tratamientos set diagnostico=%s, tratamiento=%s, observaciones=%s, fecha_modificacion=getdate() where tratamiento_id=%s",
                    [diagnostico, trat, observaciones, tratamiento_id]
                )
            messages.success(request, 'Tratamiento actualizado correctamente.')
            return redirect('lista_tratamientos')
        except Exception as e:
            messages.error(request, f'Error al actualizar: {e}')
    return render(request, 'form_editar_tratamiento.html', {'tratamiento': tratamiento})


# auditorias (solo administrador)
@login_required
@role_required('Administrador')
def auditorias(request):

    with connection.cursor() as cursor:
        cursor.execute("select * from auditoria_duenos order by fecha_accion desc")
        aud_duenos = cursor.fetchall()
        cursor.execute("select * from auditoria_mascotas order by fecha_accion desc")
        aud_mascotas = cursor.fetchall()
        cursor.execute("select * from auditoria_veterinarios order by fecha_accion desc")
        aud_vets = cursor.fetchall()
        cursor.execute("select * from auditoria_consultas order by fecha_accion desc")
        aud_consultas = cursor.fetchall()
        cursor.execute("select * from auditoria_tratamientos order by fecha_accion desc")
        aud_tratamientos = cursor.fetchall()
        cursor.execute("select * from auditoria_facturas order by fecha_accion desc")
        aud_facturas = cursor.fetchall()

    return render(request, 'auditorias.html', {
        'aud_duenos':      aud_duenos,
        'aud_mascotas':    aud_mascotas,
        'aud_vets':        aud_vets,
        'aud_consultas':   aud_consultas,
        'aud_tratamientos':aud_tratamientos,
        'aud_facturas':    aud_facturas,
    })