from . import db
from datetime import date

class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    puesto = db.Column(db.String(100), nullable=False)
    agencia = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    telefono = db.Column(db.String(20))
    password = db.Column(db.String(100), nullable=False)
    es_admin = db.Column(db.Boolean, nullable=False, default=False)

class Libro(db.Model):
    __tablename__ = 'libros'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    autor = db.Column(db.String(100), nullable=False)
    año_publicacion = db.Column(db.Integer)
    cantidad = db.Column(db.Integer)
    disponible = db.Column(db.Boolean, default=True)
    
    imagen = db.Column(db.String(200))

class Prestamo(db.Model):
    __tablename__ = 'prestamos'
    id = db.Column(db.Integer, primary_key=True)
    libro_id = db.Column(db.Integer, db.ForeignKey('libros.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    fecha_prestamo = db.Column(db.Date, default=date.today)
    fecha_devolucion_prevista = db.Column(db.Date, nullable=False)
    estado = db.Column(db.String(20), nullable=False, default='pendiente')
    
     # Relaciones
    usuario = db.relationship('Usuario', backref='prestamos')
    libro = db.relationship('Libro', backref='prestamos')

class Devolucion(db.Model):
    __tablename__ = 'devoluciones'
    id = db.Column(db.Integer, primary_key=True)
    prestamo_id = db.Column(db.Integer, db.ForeignKey('prestamos.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    libro_id = db.Column(db.Integer, db.ForeignKey('libros.id'), nullable=False)
    fecha_devolucion_real = db.Column(db.Date, default=date.today)
    observaciones = db.Column(db.Text)

    prestamo = db.relationship("Prestamo", backref="devoluciones")
    usuario = db.relationship("Usuario", backref="devoluciones")
    libro = db.relationship("Libro", backref="devoluciones")