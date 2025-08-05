from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, IntegerField, DateField, TextAreaField, SubmitField, PasswordField, BooleanField, HiddenField, SelectField
from wtforms.validators import DataRequired, Email, Length, InputRequired, URL, Optional
from datetime import date, timedelta

#--------------- Formulario prestamos ---------------
    
class PrestamoForm(FlaskForm):
    nombre_usuario = StringField('Nombre del usuario', validators=[DataRequired()])
    titulo_libro = StringField('Título del libro', validators=[DataRequired()])
    fecha_devolucion_prevista = DateField('Fecha prevista', validators=[DataRequired()])
    submit_prestamo = SubmitField('Agregar prestamo')
    
#------------ Formulario revisar prestamo ------------
    
class AutorizarPrestamoForm(FlaskForm):
    prestamo_id = HiddenField()
    aceptar = SubmitField('Aceptar solicitud')
    rechazar = SubmitField('Rechazar solicitud')
    
#----------- Formulario solicitar libro --------------

class SolicitudLibroForm(FlaskForm):
    libro_id = SelectField("Selecciona un libro", coerce=int, validators=[DataRequired()])
    submit_solicitar = SubmitField("Solicitar libro")

#------------- Formulario agregar usuario ------------
class UsuarioForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired()])
    puesto = StringField('Puesto', validators=[DataRequired()])
    agencia = StringField('Agencia', validators=[DataRequired()])
    telefono = StringField('Teléfono')
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = StringField('Contraseña', validators=[DataRequired()])
    submit_usuario= SubmitField('Agregar usuario')
    
#--------------- Formulario agregar libro -------------------
class LibroForm(FlaskForm):
    imagen = StringField('URL de la imagen', validators=[Optional(), URL()])
    titulo = StringField('Título', validators=[DataRequired()])
    autor = StringField('Autor', validators=[DataRequired()])
    año_publicacion = IntegerField('Año de publicación', validators=[DataRequired()])
    cantidad = IntegerField('Cantidad', validators=[DataRequired()])
    submit_libro = SubmitField('Agregar libro')

#------------- Formulario devolucion -----------------------
class DevolucionForm(FlaskForm):
    nombre_usuario = StringField('Nombre del Usuario', validators=[DataRequired()])
    titulo_libro = StringField('Libro a Devolver', validators=[DataRequired()])
    observaciones = TextAreaField('Observaciones')
    submit_devolucion = SubmitField('Devolver libro')

#------ Formulario inicio de sesion ---------------
    
class LoginForm(FlaskForm):
    email = StringField('Correo electrónico', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember_me = BooleanField('Recordarme')
    submit_iniciar = SubmitField('Iniciar sesión')

#-------- Formulario de registro ----------------
    
class RegisterForm(FlaskForm):
    nombre = StringField('Nombre completo', validators=[DataRequired(), Length(min=2, max=100)])
    puesto = StringField('Puesto', validators=[DataRequired()])
    agencia = StringField('Agencia', validators=[DataRequired()])
    telefono = StringField('Teléfono')
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    submit_registrar = SubmitField('Registrarse')
    
#--------- Formulario agregar administrador -------------

class AdminRegisterForm(FlaskForm):
    nombre = StringField('Nombre', validators=[InputRequired()])
    puesto = StringField('Puesto', validators=[InputRequired()])
    agencia = StringField('Agencia', validators=[InputRequired()])
    telefono = StringField('Teléfono')
    email = StringField('Email', validators=[InputRequired(), Email()])
    password = PasswordField('Contraseña', validators=[InputRequired(), Length(min=6)])
    confirmar_admin = BooleanField('Confirmar que este usuario es administrador', default=True)
    submit = SubmitField('Registrar administrador')