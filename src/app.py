import os
from flask import Flask, request, jsonify, url_for, send_from_directory, render_template, redirect, abort, Response
from flask_cors import CORS
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_jwt_extended import JWTManager
from flask_login import LoginManager, login_user, logout_user, current_user
from flask_wtf.csrf import CSRFProtect, validate_csrf, CSRFError
from wtforms.validators import ValidationError
from datetime import timedelta 
from api.utils import APIException, generate_sitemap
from api.models import db, Order, Subscriber, Admins, BlogPost
from api.routes import api
from api.admin import setup_admin
from api.commands import setup_commands
from api.config import Config
import stripe
from api.services.email_service import send_contact_form_email # ¡NUEVO! Importar la función
import xml.etree.ElementTree as ET
from api.blog_pages import register_blog_pages

# Stripe conf
stripe.api_key = Config.STRIPE_SECRET_KEY

# from models import Person

ENV = "development" if os.getenv("FLASK_DEBUG") == "1" else "production"
static_file_dir = os.path.join(os.path.dirname(
    os.path.realpath(__file__)), '../dist/')
app = Flask(__name__)
app.url_map.strict_slashes = False

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=48)
jwt = JWTManager(app)

# --- CONFIGURACIÓN DE FLASK-LOGIN (PARA EL PANEL DE FLASK-ADMIN) ---
# Flask-Admin usa Flask-Login para su propio sistema de autenticación de sesiones.
# Necesitas una clave secreta para las sesiones de Flask.
# Clave para firmar las sesiones de administración
app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]

# Cookies seguras para Flask-Admin
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
# Configuración de CSRF
app.config["WTF_CSRF_CHECK_DEFAULT"] = False

csrf = CSRFProtect()
csrf.init_app(app)
# Configuración de autenticación para Flask-Admin
login_manager = LoginManager()
login_manager.init_app(app)
# Protección CSRF para los formularios de Flask


@login_manager.user_loader
def load_admin(admin_id):
    try:
        return db.session.get(Admins, int(admin_id))
    except (ValueError, TypeError):
        return None
                                                           

CORS(app, resources={r"/*": {"origins": os.getenv("FRONTEND_URL", "*")}})

# database condiguration
db_url = os.getenv("DATABASE_URL")

if db_url:
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        db_url.replace("postgres://", "postgresql+psycopg2://", 1)
              .replace("postgresql+psycopg://", "postgresql+psycopg2://", 1)
              .replace("postgresql://", "postgresql+psycopg2://", 1)
    )
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
MIGRATE = Migrate(app, db, directory=os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'migrations')), compare_type=True)
db.init_app(app)

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login_page():
    if request.method == 'GET':
        return render_template('admin_login.html')

    # Validar CSRF antes de comprobar las credenciales
    try:
        validate_csrf(request.form.get('csrf_token', ''))
    except (ValidationError, CSRFError):
        return jsonify({"error": "Solicitud no válida"}), 400

    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')

    admin = db.session.execute(
        db.select(Admins).where(Admins.email == email)
    ).scalar_one_or_none()

    if admin is None or not admin.verify_password(password):
        return render_template(
            'admin_login.html',
            error='Email o contraseña incorrectos'
        ), 401

    # Evitar reutilizar una sesión anterior
    from flask import session
    session.clear()

    login_user(admin, remember=False)

    return redirect('/admin/')

@app.route('/admin-logout', methods=['POST'])
def admin_logout():
    if not current_user.is_authenticated:
        abort(403)

    # Validar el token CSRF
    try:
        validate_csrf(request.form.get('csrf_token', ''))
    except (ValidationError, CSRFError):
        abort(400)

    logout_user()

    return redirect('/admin-login')


# add the admin
setup_admin(app)

# add the admin
setup_commands(app)

# Add all endpoints form the API with a "api" prefix
app.register_blueprint(api, url_prefix='/api')
register_blog_pages(app, static_file_dir)

# Handle/serialize errors like a JSON object


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# --- NUEVO MANEJADOR DE ERRORES GENÉRICO ---
@app.errorhandler(500)
def handle_server_error(e):
    print(f"ERROR: Se ha capturado un error 500 inesperado: {e}")
    return jsonify({"error": "Ocurrió un error inesperado en el servidor."}), 500
# ----------------------------------------


# generate sitemap with all your endpoints


@app.route('/')
def sitemap():
    if ENV == "development":
        return generate_sitemap(app)
    return send_from_directory(static_file_dir, 'index.html')

# any other endpoint will try to serve it like a static file

@app.route('/retiro', methods=['GET'])
def redirect_old_retreat_url():

    destination = '/retiro-creativo-para-mujeres'

    if request.query_string:

        destination += '?' + request.query_string.decode(
            'utf-8',
            errors='replace'
        )

    return redirect(destination, code=301)

@app.route('/sitemap.xml', methods=['GET'])
def public_sitemap():

    site_url = "https://www.thewomensground.com"

    root = ET.Element(
        "urlset",
        {
            "xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9",
            "xmlns:xhtml": "http://www.w3.org/1999/xhtml"
        }
    )

    def add_url(path, alternates=None):

        url = ET.SubElement(root, "url")

        ET.SubElement(url, "loc").text = (
            f"{site_url}{path}"
        )

        if alternates:

            for language, alternate_path in alternates.items():

                ET.SubElement(
                    url,
                    "xhtml:link",
                    {
                        "rel": "alternate",
                        "hreflang": language,
                        "href": f"{site_url}{alternate_path}"
                    }
                )

    # PÁGINAS GENERALES

    static_pages = [
        "/",
        "/eBook",
        "/eventshub",
        "/quickguide",
        "/contact"
    ]

    for path in static_pages:

        add_url(path)

    # RETIRO BILINGÜE

    retreat_alternates = {
        "es": "/retiro-creativo-para-mujeres",
        "en": "/en/creative-retreat-for-women"
    }

    for path in retreat_alternates.values():

        add_url(path, retreat_alternates)

    # PÁGINAS PRINCIPALES DEL BLOG

    blog_alternates = {
        "es": "/blog",
        "en": "/en/blog"
    }

    for path in blog_alternates.values():

        add_url(path, blog_alternates)

    # ARTÍCULOS PUBLICADOS

    posts = BlogPost.query.with_entities(
        BlogPost.slug_es,
        BlogPost.slug_en,
        BlogPost.published_es,
        BlogPost.published_en
    ).filter(
        db.or_(
            BlogPost.published_es.is_(True),
            BlogPost.published_en.is_(True)
        )
    ).all()

    for post in posts:

        alternates = {}

        if post.published_es and post.slug_es:

            alternates["es"] = (
                f"/blog/{post.slug_es}"
            )

        if post.published_en and post.slug_en:

            alternates["en"] = (
                f"/en/blog/{post.slug_en}"
            )

        for path in alternates.values():

            add_url(path, alternates)

    xml = ET.tostring(
        root,
        encoding="utf-8",
        xml_declaration=True
    )

    response = Response(
        xml,
        mimetype="application/xml"
    )

    response.headers["Cache-Control"] = "no-cache"

    return response

@app.route('/<path:path>', methods=['GET'])
def serve_any_other_file(path):
    if not os.path.isfile(os.path.join(static_file_dir, path)):
        path = 'index.html'
    response = send_from_directory(static_file_dir, path)
    response.cache_control.max_age = 0  # avoid cache memory
    return response


@app.route('/stripe-webhook', methods=['POST'])
def stripe_webhook():
    # Obtiene el cuerpo crudo de la solicitud POST.
    # Es crucial que sea el cuerpo crudo, no 'request.json', para la verificación de firma.
    payload = request.get_data()

    # Obtiene la cabecera 'stripe-signature' que Stripe envía para verificar la autenticidad.
    sig_header = request.headers.get('stripe-signature')
    event = None  # Inicializa la variable del evento

    try:
        # CONSTRUYE EL OBJETO DE EVENTO DE STRIPE Y VERIFICA LA FIRMA DEL WEBHOOK.
        # Esto es CRÍTICO para la seguridad: asegura que la notificación es de Stripe
        # y no ha sido manipulada por un tercero malintencionado.
        event = stripe.Webhook.construct_event(
            payload, sig_header, Config.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        # Error al analizar el payload (cuerpo) de la solicitud.
        print(f"Webhook Error (Payload): {e}")
        return jsonify(success=False, error="Invalid payload"), 400
    except stripe.error.SignatureVerificationError as e:
        # Error al verificar la firma del webhook.
        print(f"Webhook Error (Signature): {e}")
        return jsonify(success=False, error="Invalid signature"), 400
    except Exception as e:
        # Otros errores inesperados durante el procesamiento inicial del webhook.
        print(f"Webhook Error (General): {e}")
        return jsonify(success=False, error="An unexpected error occurred"), 500

    # --- MANEJO DE EVENTOS ESPECÍFICOS ---
    # Procesamos solo el evento 'checkout.session.completed' que indica un pago exitoso.
    if event['type'] == 'checkout.session.completed':
        # El objeto de sesión de checkout de Stripe.
        session = event['data']['object']

        print(
            f"*** Webhook recibido: Checkout Session Completada para ID: {session.id} ***")

        # Extrae los datos relevantes de la sesión de Stripe.
        # Asegúrate de que estos campos existen antes de acceder a ellos.
        customer_email = session.customer_details.email if session.customer_details and session.customer_details.email else "Email no disponible"
        customer_name = session.customer_details.name if session.customer_details and session.customer_details.name else "Nombre no disponible"

        # Obtenemos la información del producto de nuestra configuración local.
        # En un sistema más complejo, el 'product_id' se pasaría como metadata en la sesión de Stripe.
        product_info = Config.PRODUCT_INFO.get("ebook_pack")
        product_name = product_info["name"] if product_info else "Producto Desconocido"

        amount_total = session.amount_total
        currency = session.currency
        payment_status = session.payment_status

        # --- GUARDA LA ORDEN EN TU BASE DE DATOS (PostgreSQL) ---
        try:
            new_order = Order(
                stripe_checkout_session_id=session.id,
                customer_email=customer_email,
                customer_name=customer_name,
                product_name=product_name,
                amount_total=amount_total,
                currency=currency,
                payment_status=payment_status,
                order_status='delivered'  # O 'pending_delivery' si el envío es asíncrono
            )
            db.session.add(new_order)
            db.session.commit()
            print(
                f"Orden {session.id} para {customer_email} guardada en la DB.")

            # --- LÓGICA DE ENVÍO DE EBOOK AQUÍ ---
            # Este es el lugar ideal para enviar el email con el eBook al cliente.
            # Puedes llamar a una función de un servicio de email (ej. SendGrid, Mailgun) aquí.
            print(f"¡Activando envío de eBook a {customer_email}!")
            # Ejemplo: send_ebook_email(customer_email, product_name) # <-- Crearías esta función en services/email_service.py

        except Exception as db_error:
            # Si algo falla al guardar en la DB, deshaz la transacción.
            db.session.rollback()
            print(f"ERROR: No se pudo guardar la orden en la DB: {db_error}")
            # Puedes loguear este error de forma más robusta o enviar una alerta a ti mismo.
            # Stripe reintentará enviar el webhook si no recibe un 200 OK.
            return jsonify(success=False, message="Internal server error processing order"), 500

    else:
        # Otros tipos de eventos de webhook que no estamos manejando explícitamente.
        print(
            f"Webhook recibido - Tipo de evento no manejado: {event['type']}")

    # Importante: siempre responde con un 200 OK a Stripe para confirmar que recibiste el webhook.
    return jsonify(success=True), 200

# --- FIN DEL ENDPOINT DE WEBHOOK ---




# this only runs if `$ python src/main.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3001))
    app.run(host='0.0.0.0', port=PORT, debug=True)