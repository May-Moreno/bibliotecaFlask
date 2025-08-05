from flask import Flask, flash, redirect, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect, CSRFError

# Inicialización de extensiones
db = SQLAlchemy()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_ECHO'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root@localhost/biblioteca'
    app.config['SECRET_KEY'] = 'esta_es_mi_clave_secreta_1234'

    # Inicialización de extensiones con la aplicación
    db.init_app(app)
    csrf.init_app(app)
    
    # Manejo de errores CSRF
    @app.errorhandler(CSRFError)
    def handle_csrf_error(e):
        flash("La sesión expiró. Por favor, vuelve a enviar el formulario.", "danger")
        return redirect(request.referrer or url_for('main.login'))

    # Importación de rutas
    from . import routes
    app.register_blueprint(routes.bp)

    return app
