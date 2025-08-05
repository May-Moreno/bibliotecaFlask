from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash #importacion de revisar contraseña encriptada y encriptar contraseña
from datetime import date, timedelta
from .models import Usuario, Libro, Prestamo, Devolucion  #importaciones de modelos
from .forms import UsuarioForm, LibroForm, PrestamoForm, DevolucionForm, LoginForm, RegisterForm, AdminRegisterForm, SolicitudLibroForm, AutorizarPrestamoForm  #importaciones de formularios
from . import db
import traceback
import os

bp = Blueprint('main', __name__)

# ---------------- Ruta Acceso Denegado -------

@bp.route('/acceso_denegado')
def acceso_denegado():
    return render_template('acceso_denegado.html'), 403


# ----------------- Ruta Menu -----------------
@bp.route('/menu', methods=['GET', 'POST'])
def index():
    print("Entrando a /menu")
    print("session:", dict(session))

    if not session.get('es_admin'):
        print("Redirigiendo por no ser admin")
        return redirect(url_for('main.acceso_denegado'))


    uform = UsuarioForm(prefix='u')
    lform = LibroForm(prefix='l')
    pform = PrestamoForm(prefix='p')
    dform = DevolucionForm(prefix='d')

    # -------- crear usuario --------
    if uform.submit_usuario.data and uform.validate_on_submit():
        try:
            u = Usuario(
                nombre=uform.nombre.data,
                puesto=uform.puesto.data,
                agencia=uform.agencia.data,
                telefono=uform.telefono.data,
                email=uform.email.data,
                password=generate_password_hash(uform.password.data)
            )
            db.session.add(u)
            db.session.commit()
            flash("Usuario creado", "success")
            return redirect(url_for('main.index'))
        except SQLAlchemyError as e:
            db.session.rollback()
            traceback.print_exc()
            flash(f"Error al crear usuario: {str(e)}", "danger")
    else:
        print("Errores usuario:", uform.errors)


    # -------- crear libro --------
    if lform.submit_libro.data and lform.validate_on_submit():
        try:
            imagen_url = lform.imagen.data.strip() or "img/default.png"
            l = Libro(
                titulo=lform.titulo.data,
                imagen=imagen_url,
                autor=lform.autor.data,
                año_publicacion=lform.año_publicacion.data,
                cantidad=lform.cantidad.data,
                disponible=True
            )
            db.session.add(l)
            db.session.commit()
            flash("Libro registrado", "success")
            return redirect(url_for('main.index'))
        except SQLAlchemyError as e:
            db.session.rollback()
            traceback.print_exc()
            flash(f"Error al crear usuario: {str(e)}", "danger")
    else:
        print("Errores libro:", lform.errors)

    # -------- solicitar préstamo --------
    if pform.submit_prestamo.data and pform.validate_on_submit():
        try:
            usuario = Usuario.query.filter_by(nombre=pform.nombre_usuario.data.strip()).first()
            libro = Libro.query.filter_by(titulo=pform.titulo_libro.data.strip()).first()
            if usuario and libro and libro.disponible:
                libro.disponible = False
                prestamo = Prestamo(
                    usuario_id=usuario.id,
                    libro_id=libro.id,
                    fecha_devolucion_prevista=date.today() + timedelta(days=7),  # ejemplo
                    estado="activo"
                )
                db.session.add(prestamo)
                db.session.commit()
                flash("Préstamo registrado", "success")
                return redirect(url_for('main.index'))
            else:
                flash("Usuario o libro no encontrado, o libro no disponible", "danger")
                return redirect(url_for('main.index'))
        except SQLAlchemyError as e:
            db.session.rollback()
            traceback.print_exc()
            flash(f"Error al crear usuario: {str(e)}", "danger")
    else:
        print("Errores préstamo:", pform.errors)

    # -------- registrar devolución --------
    if dform.submit_devolucion.data and dform.validate_on_submit():
        try:
            usuario_nombre = dform.nombre_usuario.data.strip()
            libro_titulo = dform.titulo_libro.data.strip()

            prestamo = (
                Prestamo.query.join(Usuario).join(Libro)
                .filter(Usuario.nombre == usuario_nombre,
                        Libro.titulo == libro_titulo,
                        Prestamo.estado == 'activo')
                .first()
            )

            if not prestamo:
                flash("Préstamo activo no encontrado.", "warning")
                return redirect(url_for('main.index'))

            # AGREGAR VERIFICACIÓN DE RELACIONES
            if not prestamo.libro or not prestamo.usuario:
                flash("Error interno: Relaciones no definidas en el préstamo.", "danger")
                return redirect(url_for('main.index'))

            devolucion = Devolucion(
                prestamo_id=prestamo.id,
                usuario_id=prestamo.usuario_id,
                libro_id=prestamo.libro_id,
                observaciones=dform.observaciones.data
            )

            db.session.add(devolucion)

            prestamo.estado = 'completado'

            libro = prestamo.libro
            libro.cantidad += 1
            libro.disponible = True

            db.session.commit()
            flash("Devolución registrada correctamente.", "success")

        except Exception as e:
            db.session.rollback()
            import traceback
            traceback.print_exc()
            flash(f"Error inesperado al registrar devolución: {str(e)}", "danger")
            return redirect(url_for('main.index'))
    else:
        print("Errores devolución:", dform.errors)
    

        #return redirect(url_for('main.index'))


    # ———— resto de la paginación y listado ————
    qs = request.args.get('q_usuario', '', type=str)
    usuarios = Usuario.query.filter(Usuario.nombre.ilike(f'%{qs}%')).paginate(page=request.args.get('u_page',1), per_page=5)

    qs2 = request.args.get('q_libro', '', type=str)
    libros = Libro.query.filter(Libro.titulo.ilike(f'%{qs2}%')).paginate(page=request.args.get('l_page',1), per_page=5)

    qs3 = request.args.get('q_prestamo', '', type=str)
    prestamos = Prestamo.query.filter(Prestamo.estado.ilike(f'%{qs3}%')).paginate(page=request.args.get('p_page',1), per_page=5)
    
    qs4 = request.args.get('buscar_devolucion', '')

    devoluciones = (
        Devolucion.query
        .join(Usuario, Devolucion.usuario_id == Usuario.id)
        .join(Libro, Devolucion.libro_id == Libro.id)
        .filter(Usuario.nombre.ilike(f'%{qs4}%'))
        .order_by(Devolucion.fecha_devolucion_real.desc())
        .paginate(page=request.args.get('d_page', 1, type=int), per_page=5)
    )

    # autorización de préstamos pendientes...
    prestamos_pendientes = Prestamo.query.filter_by(estado='pendiente').all()
    prestamo_form_pairs = []
    for prestamo in prestamos_pendientes:
        form = AutorizarPrestamoForm(prefix=str(prestamo.id))
        form.prestamo_id.data = prestamo.id
        prestamo_form_pairs.append((prestamo, form))

    for prestamo, form in prestamo_form_pairs:
        if form.validate_on_submit() and request.form.get('form_name') == 'autorizar':
            accion = request.form.get('accion')
            if accion == 'aceptar':
                prestamo.estado = 'activo'
                flash('Préstamo autorizado correctamente.', 'success')
            elif accion == 'rechazar':
                prestamo.estado = 'rechazado'
                flash('Préstamo rechazado.', 'info')
            db.session.commit()
            return redirect(url_for('main.index'))


    return render_template('index.html',
       uform=uform, lform=lform, pform=pform, dform=dform,
       usuarios=usuarios, libros=libros, prestamos=prestamos,
       prestamo_form_pairs=prestamo_form_pairs, qs=qs, qs2=qs2, qs3=qs3, devoluciones=devoluciones, qs4=qs4)



    
#------------- Ruta Login ----------------
 
from werkzeug.security import check_password_hash

@bp.route('/', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data

        user = Usuario.query.filter_by(email=email).first()

        if not user:
            flash('Correo no registrado.', 'danger')
            return redirect(url_for('main.login'))

        if check_password_hash(user.password, password):
            session['usuario_id'] = user.id
            session['usuario_nombre'] = user.nombre
            session['es_admin'] = bool(user.es_admin)

            print("Inicio de sesión exitoso")
            print("es_admin desde login:", session.get('es_admin'))

            if user.es_admin:
                return redirect('/menu')
            else:
                return redirect('/solicitar_libros')
        else:
            flash('Contraseña incorrecta', 'danger')
    else:
        print("Errores login:", form.errors)

    return render_template('login.html', form=form, mostrar_navbar=False)



#------ Ruta Registro ------------

@bp.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        nombre=form.nombre.data
        puesto=form.puesto.data
        agencia=form.agencia.data
        telefono=form.telefono.data
        email=form.email.data
        password=generate_password_hash(form.password.data)

        existing_user = Usuario.query.filter_by(email=email).first()
        if existing_user:
            flash('El correo electrónico ya está registrado.', 'danger')
            return redirect(url_for('main.register'))

        nuevo_usuario = Usuario(nombre=nombre, email=email, password=password, puesto=puesto, agencia=agencia, telefono=telefono)
        db.session.add(nuevo_usuario)
        db.session.commit()

        flash('Registro exitoso. Por favor, inicia sesión.', 'success')
        return redirect(url_for('main.login'))

    return render_template('register.html', form=form, mostrar_navbar=False)

#------------ Ruta Solicitar libros -----------

@bp.route('/solicitar_libros', methods=['GET', 'POST'])
def solicitar_libros():
    if 'usuario_id' not in session:
        flash("Debes iniciar sesión para acceder", "warning")
        return redirect(url_for('main.login'))

    libros_disponibles = Libro.query.filter_by(disponible=True).all()
    form = SolicitudLibroForm()

    # Llenar el select dinámicamente
    form.libro_id.choices = [(l.id, f"{l.titulo} ({l.autor})") for l in libros_disponibles]

    if form.validate_on_submit():
        libro_id = form.libro_id.data
        fecha_devolucion = date.today() + timedelta(days=7)
        nuevo_prestamo = Prestamo(
            usuario_id=session['usuario_id'],
            libro_id=libro_id,
            fecha_prestamo=date.today(),
            fecha_devolucion_prevista=fecha_devolucion,
            estado='pendiente'
        )
        db.session.add(nuevo_prestamo)
        db.session.commit()
        flash("Solicitud enviada", "success")
        return redirect(url_for('main.solicitar_libros'))

    # cargar historial de préstamos
    prestamos = Prestamo.query.filter_by(usuario_id=session['usuario_id']).all()
    return render_template("solicitar_libros.html", libros=libros_disponibles, prestamos=prestamos, form=form)

#----------- Ruta Registrar Administrador -----------------
@bp.route('/register_admin', methods=['GET', 'POST'])
def register_admin():
    form = AdminRegisterForm()
    if form.validate_on_submit():
        nombre = form.nombre.data
        puesto = form.puesto.data
        agencia = form.agencia.data
        telefono = form.telefono.data
        email = form.email.data
        password = generate_password_hash(form.password.data)
        es_admin = form.confirmar_admin.data

        existente = Usuario.query.filter_by(email=email).first()
        if existente:
            flash('Ya existe un usuario con ese correo.', 'danger')
            return redirect('/register_admin')

        nuevo_admin = Usuario(
            nombre=nombre,
            puesto=puesto,
            agencia=agencia,
            telefono=telefono,
            email=email,
            password=password,
            es_admin=es_admin
        )
        db.session.add(nuevo_admin)
        db.session.commit()
        flash('Administrador creado correctamente.', 'success')
        return redirect('/menu')
    
    return render_template('register_admin.html', form=form, mostrar_navbar=False)

# ---------- Ruta catalogo de libros -----------
@bp.route("/libros")

# ----------- Ruta vista de prestamos
@bp.route("/prestamos")

#------------ Ruta Cerrar Sesion -----------

@bp.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada", "info")
    return redirect(url_for('main.login'))