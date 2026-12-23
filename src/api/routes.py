import os
import threading
from flask import Flask, request, jsonify, url_for, Blueprint, send_from_directory, current_app
from api.models import db, User, Subscriber, Admins, Contact, Order, EventParticipant, Event, InformationRequest, Reservation, RetreatDetails, Photo, RetreatRoom, RetreatPaymentOption, ReservationPayment, BlogPost, FreeResource, FreeResourceDownload
from datetime import datetime, timedelta
from api.utils import generate_sitemap, APIException
from flask_cors import CORS
from api.config import Config
import stripe
import cloudinary
import cloudinary.uploader
import cloudinary.api
import re
import calendar
import secrets
import hashlib
from itsdangerous import URLSafeTimedSerializer, BadData
from sqlalchemy import or_, and_, func

from api.services.email_service import (
    send_contact_form_email,
    add_subscriber_to_mailerlite,
    send_ebook_download_email,
    remove_subscriber_from_group,
    send_admin_reservation_notification,
    send_admin_info_request_notification,
    send_retreat_confirmation_email,
    send_admin_retreat_notification
)

from flask_jwt_extended import create_access_token
from flask_jwt_extended import get_jwt_identity
from flask_jwt_extended import jwt_required
from flask_jwt_extended import JWTManager

api = Blueprint('api', __name__)

# Allow CORS requests to this API
CORS(api)

# Carga las variables de entorno para los emails y grupos de MailerLite
YOUR_RECEIVING_EMAIL = os.getenv("YOUR_RECEIVING_EMAIL")
MAILERSEND_SENDER_EMAIL = os.getenv("MAILERSEND_SENDER_EMAIL")
MAILERSEND_SENDER_NAME = os.getenv("MAILERSEND_SENDER_NAME", "Victoria from The Women Ground")

# --- VARIABLES DE ENTORNO PARA GRUPOS DE IDIOMA ---
MAILERLITE_GROUP_ES = os.getenv("MAILERLITE_GROUP_ES")
MAILERLITE_GROUP_EN = os.getenv("MAILERLITE_GROUP_EN")
MAILERLITE_DEFAULT_GROUP_ID = os.getenv("MAILERLITE_DEFAULT_GROUP_ID")
MAILERLITE_GROUP_LM1_ES = os.getenv("MAILERLITE_GROUP_LM1_ES")
MAILERLITE_GROUP_LM1_EN = os.getenv("MAILERLITE_GROUP_LM1_EN")
MAILERLITE_GROUP_ES_IR = os.getenv("MAILERLITE_GROUP_ES_IR")
MAILERLITE_GROUP_EN_IR = os.getenv("MAILERLITE_GROUP_EN_IR")
# IDs para los nuevos grupos de compradores
MAILERLITE_GROUP_BUYER_ES = "159915664912417882"
MAILERLITE_GROUP_BUYER_EN = os.getenv("MAILERLITE_GROUP_BUYER_EN")
MAILERLITE_GROUP_YOGA_PORTRAIT = os.getenv("MAILERLITE_GROUP_YOGA_PORTRAIT")
WAITING_LIST_GROUP_ID = os.getenv("WAITING_LIST_GROUP_ID")

# --- NUEVA VARIABLE DE ENTORNO PARA LA WEBHOOK DE STRIPE ---
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

# Configura la clave secreta de Stripe al inicio
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

# --- Configuración de Cloudinary ---
cloudinary.config(
    cloud_name=os.getenv('CLOUD_NAME'),
    api_key=os.getenv('CLOUDINARY_API_KEY'),
    api_secret=os.getenv('CLOUDINARY_API_SECRET')
)


@api.route('/hello', methods=['POST', 'GET'])
def handle_hello():
    response_body = {
        "message": "Hello! I'm a message that came from the backend, check the network tab on the google inspector and you will see the GET request"
    }
    return jsonify(response_body), 200

@api.route("/adminlogin", methods=["POST"])
def admin_login():
    response_body = {}
    email = request.json.get("email", None)
    password = request.json.get("password", None)

    admin = db.session.execute(db.select(Admins).where(Admins.email == email)).scalar_one_or_none()

    if admin is None:
        return jsonify({"msg": "Email no registrado."}), 401
    
    if not admin.verify_password(password):
        return jsonify({"msg": "Contraseña incorrecta."}), 401
    
    access_token = create_access_token(identity={'admin_id': admin.id, 'email': admin.email})
    
    response_body['message'] = 'Admin logueado con éxito.'
    response_body['access_token'] = access_token
    response_body['data'] = admin.serialize()

    return jsonify(response_body), 200

@api.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    print("DEBUG: Entrando a create_checkout-session.")
    try:
        data = request.json
        price_id = data.get('price_id')
        customer_email = data.get('customer_email')
        customer_name = data.get('customer_name')
        event_id = data.get('event_id')  # Para distinguir los eventos del ebook

        if not all([price_id, customer_email]):
            print("ERROR: Faltan Price ID o Email del frontend.")
            return jsonify(error="Price ID or email missing"), 400

        checkout_metadata = {} # Inicializamos los metadatos
        success_path = "/success" # URL de éxito por defecto (para el ebook)

        # Lógica para manejar eventos
        if event_id:
            print(f"DEBUG: Solicitud de pago para evento con ID: {event_id}")
            event = db.session.get(Event, event_id)
            if not event:
                print(f"ERROR: Evento con ID {event_id} no encontrado.")
                return jsonify(error="Event not found"), 404
            
            # Validamos que el price_id coincida con el almacenado en el evento
            if not event.stripe_price_id or event.stripe_price_id != price_id:
                print(f"ERROR: Price ID {price_id} no autorizado para el evento {event_id}.")
                return jsonify(error="Unauthorized Price ID for this event"), 403
            
            checkout_metadata = {
                'event_id': event_id, 
                'customer_name': customer_name,
                'customer_email': customer_email # Añadimos el email a metadatos también
            }
            success_path = "/event-success" # <--- CAMBIO: URL de éxito para eventos
            print("DEBUG: La validación del evento fue exitosa.")

        # Lógica para manejar el ebook (se ejecuta si no hay event_id)
        else:
            print("DEBUG: Solicitud de pago para el ebook.")
            allowed_price_ids = [Config.STRIPE_PRICE_ID_ES, Config.STRIPE_PRICE_ID_EN]
            if price_id not in allowed_price_ids:
                print(f"ERROR: Price ID {price_id} no autorizado.")
                return jsonify(error="Unauthorized Price ID"), 403
            
            checkout_metadata = {
                'customer_name': customer_name,
                'customer_email': customer_email # Añadimos el email a metadatos también
            }
            # success_path ya es "/success" por defecto
            print("DEBUG: La validación del ebook fue exitosa.")

        print(f"DEBUG: Creando sesión de Stripe para Price ID: {price_id}, Email: {customer_email}, Nombre: {customer_name}")

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price': price_id,
                    'quantity': 1,
                },
            ],
            mode='payment',
            success_url=f"{Config.FRONTEND_URL}{success_path}?session_id={{CHECKOUT_SESSION_ID}}", # <--- URL dinámica
            cancel_url=f"{Config.FRONTEND_URL}/cancel",
            ui_mode='hosted',
            customer_email=customer_email,
            customer_creation='if_required',
            metadata=checkout_metadata,  # Usa los metadatos definidos condicionalmente
            allow_promotion_codes=True,
        )
        print(f"DEBUG: Sesión de Stripe creada, URL: {checkout_session.url}")
        return jsonify({'checkout_url': checkout_session.url}), 200

    except stripe.error.StripeError as e:
        print(f"ERROR STRIPE al crear sesión: {e}")
        return jsonify(error=str(e)), 400
    except Exception as e:
        print(f"ERROR GENERAL en /create-checkout-session: {e}")
        return jsonify(error="Ocurrió un error inesperado al procesar su solicitud de pago."), 500

@api.route('/get-session-data', methods=['GET'])
def get_session_data():
    session_id = request.args.get('session_id')
    if not session_id:
        return jsonify({'error': 'Session ID missing'}), 400

    try:
        session = stripe.checkout.Session.retrieve(session_id)
        
        customer_email = session.customer_details.get('email') if session.customer_details else None
        customer_name = session.customer_details.get('name') if session.customer_details else None

        if not customer_email:
            return jsonify({'error': 'Customer data not found in session'}), 404
        
        return jsonify({
            'email': customer_email,
            'name': customer_name
        }), 200
        
    except stripe.error.StripeError as e:
        print(f"ERROR STRIPE al obtener datos de la sesión: {e}")
        return jsonify(error="Error verifying payment session."), 500
    except Exception as e:
        print(f"ERROR GENERAL al intentar obtener datos de la sesión: {e}")
        return jsonify(error="An unexpected error occurred."), 500

@api.route('/download-ebook', methods=['GET'])
def download_ebook():
    session_id = request.args.get('session_id')
    if not session_id:
        return jsonify({'error': 'Session ID missing'}), 400

    print(f"DEBUG: Intentando descargar eBook para session_id: {session_id}")
    try:
        session = stripe.checkout.Session.retrieve(session_id, expand=['line_items'])

        if session.payment_status == 'paid' and session.status == 'complete':
            print(f"DEBUG: Sesión {session_id} verificada. Pago completado.")

            purchased_price_id = None
            if session.line_items and len(session.line_items.data) > 0:
                purchased_price_id = session.line_items.data[0].price.id

            ebook_filename = None
            if purchased_price_id == Config.STRIPE_PRICE_ID_ES:
                ebook_filename = 'Juega_a_Crear_Pack_ES.zip'
                print(f"DEBUG: Descarga solicitada para eBook en español: {ebook_filename}")
            elif purchased_price_id == Config.STRIPE_PRICE_ID_EN:
                ebook_filename = 'Play_and_Create_Pack.zip'
                print(f"DEBUG: Descarga solicitada para eBook en inglés: {ebook_filename}")
            else:
                print(f"ERROR: Price ID {purchased_price_id} no reconocido para la descarga.")
                return jsonify({'error': 'Product not recognized for download'}), 404

            downloads_dir = os.path.join(os.path.dirname(__file__), 'downloads')
            full_file_path = os.path.join(downloads_dir, ebook_filename)

            if not os.path.isfile(full_file_path):
                print(f"ERROR: Archivo no encontrado en la ruta: {full_file_path}")
                return jsonify(error="Ebook file not found on server"), 500

            print(f"DEBUG: Sirviendo el archivo: {ebook_filename}")
            return send_from_directory(
                directory=downloads_dir,
                path=ebook_filename,
                as_attachment=True,
                mimetype='application/zip'
            )
        else:
            print(f"ERROR: Sesión {session_id} no válida para descarga. Estado: {session.status}, Pago: {session.payment_status}")
            return jsonify(error="Payment not confirmed for this session"), 403

    except stripe.error.StripeError as e:
        print(f"ERROR STRIPE al verificar sesión para descarga: {e}")
        return jsonify(error="Error verifying payment session."), 500
    except Exception as e:
        print(f"ERROR GENERAL al intentar descargar eBook: {e}")
        return jsonify(error="An unexpected error occurred during download."), 500

def process_retreat_checkout_session(session):

    metadata = session.get("metadata") or {}

    reservation_id = int(metadata["reservation_id"])

    if session.get("payment_status") not in [
    "paid",
    "no_payment_required"
    ]:
        return

    if session.get("mode") != "payment":
        raise ValueError("Modalidad de pago no soportada")

    try:

        # Obtener y bloquear el evento durante la actualización
        event = Event.query.filter_by(
            id=int(metadata["event_id"])
        ).with_for_update().first()

        if not event:
            raise ValueError("Retiro no encontrado")

        # Obtener y bloquear la reserva
        reservation = Reservation.query.filter_by(
            id=reservation_id,
            event_id=event.id
        ).with_for_update().first()

        if not reservation:
            raise ValueError("Reserva no encontrada")

        if reservation.stripe_checkout_session_id != session["id"]:
            raise ValueError("La sesión no corresponde a la reserva")

        if reservation.installments != 1:
            raise ValueError("La reserva no es de pago único")

        # Evitar pagos duplicados
        existing_payment = ReservationPayment.query.filter_by(
            reservation_id=reservation.id,
            installment_number=1
        ).first()

        if existing_payment and existing_payment.status == "paid":
            return

        amount_paid = session.get("amount_total")
        currency = session.get("currency", "").upper()

        total_details = session.get("total_details") or {}
        discount_amount = total_details.get("amount_discount") or 0

        if amount_paid is None or amount_paid < 0:
            raise ValueError("Importe de pago inválido")

        if amount_paid + discount_amount != reservation.total_amount:
            raise ValueError("El importe no coincide con la reserva")

        reservation.total_amount = amount_paid

        if currency != reservation.currency.upper():
            raise ValueError("La moneda del pago no coincide")

        now = datetime.utcnow()

        # Registrar el pago
        payment = existing_payment or ReservationPayment(
            reservation_id=reservation.id,
            installment_number=1
        )

        payment.amount = amount_paid
        payment.currency = currency
        payment.status = "paid"
        payment.paid_at = now
        payment.due_date = reservation.created_at
        payment.stripe_payment_intent_id = session.get("payment_intent")

        db.session.add(payment)

        # Actualizar la reserva
        reservation.amount_paid = amount_paid
        reservation.payment_status = "paid"
        reservation.stripe_customer_id = session.get("customer")

        # Confirmar plaza sin duplicar participantes
        if reservation.status != "confirmed":

            if (
                reservation.status != "pending"
                or not reservation.expires_at
                or reservation.expires_at <= now
            ):
                raise ValueError(
                    "Reserva expirada o no disponible: requiere revisión"
                )

            reservation.status = "confirmed"
            reservation.confirmed_at = now
            reservation.expires_at = None

            event.current_participants += reservation.participants_count

        db.session.commit()

        print(
            f"Pago del retiro registrado. Reserva #{reservation.id}",
            flush=True
        )

    except Exception:
        db.session.rollback()
        raise

def calculate_retreat_installment_amounts(
    reservation,
    subscription_id,
    invoice,
    installment_dates
):

    installments = reservation.installments

    first_amount = invoice["amount_paid"]

    original_amount = invoice["subtotal"]

    subscription = stripe.Subscription.retrieve(
        subscription_id,
        expand=["discounts"]
    )

    discounts = subscription.get("discounts") or []

    invoice_discounts = (
        invoice.get("total_discount_amounts") or []
    )

    discount_amount = sum(
        item["amount"] for item in invoice_discounts
    )

    installment_amounts = [first_amount]

    # Sin descuento
    if not discount_amount:

        return installment_amounts + [
            original_amount
        ] * (installments - 1)

    # Descuento aplicado únicamente a la primera factura
    if not discounts:

        return installment_amounts + [
            original_amount
        ] * (installments - 1)

    # Checkout admite un único código promocional
    if len(discounts) != 1:
        raise ValueError(
            "Combinación de descuentos no soportada"
        )

    discount = discounts[0]

    coupon = discount.get("coupon")

    if isinstance(coupon, str):
        coupon = stripe.Coupon.retrieve(coupon)

    if not coupon:
        raise ValueError("Cupón no encontrado")

    duration = coupon.get("duration")

    discount_end = discount.get("end")

    for index in range(1, installments):

        apply_discount = False

        if duration == "forever":

            apply_discount = True

        elif duration == "repeating":

            if not discount_end:
                raise ValueError(
                    "Fecha de finalización del descuento no disponible"
                )

            end_date = datetime.utcfromtimestamp(
                discount_end
            )

            apply_discount = (
                installment_dates[index] < end_date
            )

        elif duration != "once":

            raise ValueError(
                "Duración del descuento desconocida"
            )

        amount = original_amount

        if apply_discount:

            amount = max(
                0,
                original_amount - discount_amount
            )

        installment_amounts.append(amount)

    return installment_amounts

def calculate_retreat_installment_dates(
    reservation,
    event,
    schedule
):

    phase = schedule.phases[0]

    first_payment_date = datetime.utcfromtimestamp(
        phase["start_date"]
    )

    installment_dates = [
        add_retreat_months(first_payment_date, index)
        for index in range(reservation.installments)
    ]

    payment_deadline = (
        event.date.date()
        - timedelta(days=RETREAT_PAYMENT_DEADLINE_DAYS)
    )

    if installment_dates[-1].date() > payment_deadline:
        raise ValueError(
            "La última cuota supera la fecha límite de pago"
        )

    return installment_dates

def create_retreat_pending_payments(
    reservation,
    installment_amounts,
    installment_dates
):

    if (
        len(installment_amounts) != reservation.installments
        or len(installment_dates) != reservation.installments
    ):
        raise ValueError("Calendario de cuotas incorrecto")

    for index in range(1, reservation.installments):

        installment_number = index + 1

        payment = ReservationPayment.query.filter_by(
            reservation_id=reservation.id,
            installment_number=installment_number
        ).first()

        if payment:
            continue

        payment = ReservationPayment(
            reservation_id=reservation.id,
            installment_number=installment_number,
            amount=installment_amounts[index],
            currency=reservation.currency,
            status="pending",
            due_date=installment_dates[index]
        )

        db.session.add(payment)

def process_retreat_installment_failure(invoice):

    if invoice.get("billing_reason") != "subscription_cycle":
        return

    parent = invoice.get("parent") or {}

    subscription_details = (
        parent.get("subscription_details") or {}
    )

    subscription_id = (
        subscription_details.get("subscription")
        or invoice.get("subscription")
    )

    if not subscription_id:
        return

    try:

        reservation = Reservation.query.filter_by(
            stripe_subscription_id=subscription_id
        ).with_for_update().first()

        if not reservation:
            return

        if reservation.status != "confirmed":
            return

        lines = (invoice.get("lines") or {}).get("data") or []

        if len(lines) != 1:
            raise ValueError(
                "Factura con estructura no prevista"
            )

        period_start = datetime.utcfromtimestamp(
            lines[0]["period"]["start"]
        )

        payments = ReservationPayment.query.filter_by(
            reservation_id=reservation.id
        ).all()

        matching_payments = [
            payment for payment in payments
            if payment.installment_number > 1
            and payment.due_date
            and payment.due_date.date() == period_start.date()
        ]

        if len(matching_payments) != 1:
            raise ValueError(
                "No se pudo identificar la cuota fallida"
            )

        payment = matching_payments[0]

        # No modificar una cuota que ya está pagada
        if payment.status == "paid":
            return

        payment.status = "failed"
        payment.stripe_invoice_id = invoice["id"]

        db.session.commit()

        current_app.logger.warning(
            "Fallo en cuota %s de la reserva #%s",
            payment.installment_number,
            reservation.id
        )

    except Exception:

        db.session.rollback()
        raise

def process_retreat_installment_payment(invoice):

    # La primera factura se procesa desde Checkout
    if invoice.get("billing_reason") != "subscription_cycle":
        return

    if invoice.get("status") != "paid":
        return

    # Recuperar la suscripción (API Basil)
    parent = invoice.get("parent") or {}

    subscription_details = (
        parent.get("subscription_details") or {}
    )

    subscription_id = (
        subscription_details.get("subscription")
        or invoice.get("subscription")
    )

    if not subscription_id:
        return

    invoice_id = invoice["id"]

    try:

        # Buscar y bloquear la reserva
        reservation = Reservation.query.filter_by(
            stripe_subscription_id=subscription_id
        ).with_for_update().first()

        if not reservation:

            subscription = stripe.Subscription.retrieve(
                subscription_id
            )

            metadata = subscription.get("metadata") or {}

            if metadata.get("purchase_type") == "retreat":
                raise ValueError(
                    "Suscripción del retiro aún no registrada"
                )

            return

        if reservation.status != "confirmed":
            raise ValueError("Reserva no confirmada")

        # Evitar procesar dos veces la misma factura
        existing_payment = ReservationPayment.query.filter_by(
            stripe_invoice_id=invoice_id
        ).first()

        if existing_payment and existing_payment.status == "paid":
            return

        # Identificar el período de facturación
        lines = (invoice.get("lines") or {}).get("data") or []

        if len(lines) != 1:
            raise ValueError(
                "Factura con estructura no prevista"
            )

        period_start = datetime.utcfromtimestamp(
            lines[0]["period"]["start"]
        )

        # Recuperar las cuotas de la reserva
        payments = ReservationPayment.query.filter_by(
            reservation_id=reservation.id
        ).order_by(
            ReservationPayment.installment_number.asc()
        ).all()

        if len(payments) != reservation.installments:
            raise ValueError("Calendario de pagos incompleto")

        # Identificar la cuota por su fecha
        matching_payments = [
            payment for payment in payments
            if payment.installment_number > 1
            and payment.due_date
            and payment.due_date.date() == period_start.date()
        ]

        if len(matching_payments) != 1:
            raise ValueError(
                "No se pudo identificar la cuota correspondiente"
            )

        payment = matching_payments[0]

        if payment.status == "paid":
            raise ValueError(
                "La cuota ya tiene otra factura pagada"
            )

        amount_paid = invoice.get("amount_paid")

        if amount_paid is None or amount_paid < 0:
            raise ValueError("Importe inválido")

        currency = invoice.get("currency", "").upper()

        if currency != reservation.currency.upper():
            raise ValueError("Moneda incorrecta")

        # Registrar el importe real de la factura
        payment.amount = amount_paid
        payment.status = "paid"
        payment.stripe_invoice_id = invoice_id

        payment.paid_at = datetime.utcfromtimestamp(
            invoice["status_transitions"]["paid_at"]
        )

        # Recalcular los importes de la reserva
        reservation.amount_paid = sum(
            item.amount for item in payments
            if item.status == "paid"
        )

        reservation.total_amount = sum(
            item.amount for item in payments
        )

        # Comprobar si todas las cuotas están pagadas
        all_paid = all(
            item.status == "paid"
            for item in payments
        )

        reservation.payment_status = (
            "paid" if all_paid else "partial"
        )

        db.session.commit()

        current_app.logger.info(
            "Cuota %s registrada. Reserva #%s",
            payment.installment_number,
            reservation.id
        )

    except Exception:

        db.session.rollback()
        raise

def process_retreat_subscription_checkout(session):

    metadata = session.get("metadata") or {}

    reservation_id = int(metadata["reservation_id"])

    subscription_id = session.get("subscription")
    invoice_id = session.get("invoice")

    if not subscription_id or not invoice_id:
        raise ValueError(
            "Falta la suscripción o la factura inicial"
        )

    if session.get("mode") != "subscription":
        raise ValueError("Modalidad de pago incorrecta")

    try:

        # Bloquear el evento
        event = Event.query.filter_by(
            id=int(metadata["event_id"])
        ).with_for_update().first()

        if not event:
            raise ValueError("Retiro no encontrado")

        # Bloquear la reserva
        reservation = Reservation.query.filter_by(
            id=reservation_id,
            event_id=event.id
        ).with_for_update().first()

        if not reservation:
            raise ValueError("Reserva no encontrada")

        if reservation.stripe_checkout_session_id != session["id"]:
            raise ValueError("Sesión incorrecta")

        if reservation.installments not in (2, 3):
            raise ValueError("Número de cuotas incorrecto")

        # Evitar duplicados
        existing_payment = ReservationPayment.query.filter_by(
            reservation_id=reservation.id,
            installment_number=1
        ).first()

        if existing_payment and existing_payment.status == "paid":
            return

        now = datetime.utcnow()

        if (
            reservation.status != "pending"
            or not reservation.expires_at
            or reservation.expires_at <= now
        ):
            raise ValueError(
                "Reserva expirada o no disponible"
            )

        # Recuperar la factura inicial
        invoice = stripe.Invoice.retrieve(invoice_id)

        if invoice.get("status") != "paid":
            raise ValueError("La factura inicial no está pagada")

        amount_paid = invoice.get("amount_paid")
        currency = invoice.get("currency", "").upper()

        if amount_paid is None or amount_paid < 0:
            raise ValueError("Importe inválido")

        if currency != reservation.currency.upper():
            raise ValueError("Moneda incorrecta")

        # Guardar la referencia de Stripe
        reservation.stripe_subscription_id = subscription_id
        reservation.stripe_customer_id = session.get("customer")

        # Programar la finalización automática
        schedule = configure_retreat_subscription(
            subscription_id,
            reservation
        )

        # Calcular las fechas de las cuotas
        installment_dates = calculate_retreat_installment_dates(
            reservation,
            event,
            schedule
        )

        # Calcular los importes de las cuotas
        installment_amounts = calculate_retreat_installment_amounts(
            reservation,
            subscription_id,
            invoice,
            installment_dates
        )

        # Actualizar el importe total con los descuentos
        reservation.total_amount = sum(installment_amounts)

        # Crear los registros de pagos pendientes
        create_retreat_pending_payments(
            reservation,
            installment_amounts,
            installment_dates
        )

        # Registrar la primera cuota
        payment = existing_payment or ReservationPayment(
            reservation_id=reservation.id,
            installment_number=1
        )

        payment.amount = amount_paid
        payment.currency = currency
        payment.status = "paid"
        payment.paid_at = datetime.utcfromtimestamp(
            invoice["status_transitions"]["paid_at"]
        )
        payment.due_date = installment_dates[0]
        payment.stripe_invoice_id = invoice_id

        db.session.add(payment)

        # Actualizar la reserva
        reservation.amount_paid = amount_paid
        reservation.payment_status = "partial"

        reservation.status = "confirmed"
        reservation.confirmed_at = now
        reservation.expires_at = None

        # Actualizar el número de participantes
        event.current_participants += (
            reservation.participants_count
        )

        db.session.commit()

        current_app.logger.info(
            "Primera cuota registrada. Reserva #%s",
            reservation_id
        )

    except Exception:

        db.session.rollback()
        raise

def process_checkout_session(app_instance, session):
    # CRÍTICO: Envuelve TODA la lógica en el contexto de la aplicación para acceder a DB y Config
    with app_instance.app_context():
        try:
            customer_email = session.get("customer_details", {}).get("email")
            
            # LÓGICA DE OBTENCIÓN DE NOMBRE: Prioriza metadata, luego details, luego un default.
            customer_name = session.get("metadata", {}).get("customer_name")
            if not customer_name:
                customer_name = session.get("customer_details", {}).get("name")
            if not customer_name:
                 customer_name = customer_email or "Cliente sin nombre (Stripe Fallo)"
            
            # El resto de variables
            amount_total = session.get("amount_total")
            currency = session.get("currency")
            payment_status = session.get("payment_status")
            # Asumiendo que has importado stripe
            # La estructura de line_items ya está expandida en el webhook
            price_id = session["line_items"]["data"][0]["price"]["id"]

            product_name = None 

            # --- Si es un evento ---
            event = Event.query.filter_by(stripe_price_id=price_id).first()
            if event:
                product_name = event.name 
                
                # 2. Guardar Reserva y Actualizar Participantes del Evento
                reservation = Reservation(
                    stripe_checkout_session_id=session["id"],
                    event_id=event.id,
                    customer_name=customer_name, 
                    customer_email=customer_email,
                    participants_count=session["metadata"].get("participants_count", 1),
                    amount_paid=amount_total,
                    currency=currency,
                    payment_status=payment_status,
                    status="confirmed"
                )
                db.session.add(reservation)
                event.current_participants += int(reservation.participants_count)
                
                # 3. Notificaciones y MailerLite (LÓGICA DINÁMICA)
                
                # Envío de email de notificación al ADMINISTRADOR (Problema inicial corregido)
                send_admin_reservation_notification({
                    "event_name": event.name,
                    "name": customer_name,
                    "email": customer_email,
                    "phone": session["metadata"].get("phone"),
                    "participants_count": reservation.participants_count
                })

                # LÓGICA DE MAILERLITE PARA EVENTOS (Restaurada)
                target_group_id = event.mailerlite_group_id 
                
                # Respaldo: Si el ID no está en la DB, usa el ID global de Yoga/Portrait
                if not target_group_id:
                    print("WARNING: mailerlite_group_id no encontrado en la DB para el evento. Usando grupo de respaldo (YOGA_PORTRAIT).")
                    # CRÍTICO: MAILERLITE_GROUP_YOGA_PORTRAIT debe estar disponible en este ámbito (importado de Config o dotenv)
                    # Asumiendo que es una variable global o de Config, usa la que corresponda en tu entorno
                    target_group_id = MAILERLITE_GROUP_YOGA_PORTRAIT 

                # Suscribir con el ID de grupo dinámico o de respaldo
                add_subscriber_to_mailerlite(
                    customer_email, 
                    customer_name.split(' ')[0] if customer_name else '', 
                    ' '.join(customer_name.split(' ')[1:]) if customer_name else '', 
                    target_group_id 
                )

            # --- Si es un ebook ---
            else:
                # 1. Obtener nombre del producto desde Config
                # Asumiendo que Config está disponible
                product_name = Config.PRODUCT_INFO[price_id]["name"] 
                
                # 2. Enviar email de descarga y gestionar MailerLite
                product_info = Config.PRODUCT_INFO[price_id]
                download_link = f"{Config.BACKEND_URL}/download/{price_id}"
                lang = "es" if price_id == Config.STRIPE_PRICE_ID_ES else "en"
                
                # Envío del email transaccional al CLIENTE
                send_ebook_download_email(customer_email, download_link, lang)

                # MAILERLITE - COMPRADORAS DE EBOOKS
                group_id = (
                    os.getenv("MAILERLITE_EBOOK_GROUP_ES", "").strip()
                    if lang == "es"
                    else os.getenv("MAILERLITE_EBOOK_GROUP_EN", "").strip()
                )

                if group_id:

                    mailerlite_added = add_subscriber_to_mailerlite(
                        email=customer_email,
                        first_name=customer_name.split(' ')[0] if customer_name else '',
                        last_name=' '.join(customer_name.split(' ')[1:]) if customer_name else '',
                        group_id=group_id
                    )

                    if mailerlite_added:
                        print(f"✅ Compradora de ebook añadida al grupo {lang.upper()}")
                    else:
                        print(f"❌ Error sincronizando compradora de ebook con MailerLite")

                else:
                    print(f"❌ Grupo de MailerLite para ebook {lang.upper()} no configurado")


            # --- Guardar Orden (Común a ambos) ---
            if product_name: 
                order = Order(
                    stripe_checkout_session_id=session["id"],
                    customer_email=customer_email,
                    customer_name=customer_name, 
                    product_name=product_name,
                    amount_total=amount_total,
                    currency=currency,
                    payment_status=payment_status,
                    order_status="pending_delivery"
                )
                db.session.add(order)
            
            # Commit de todas las transacciones pendientes
            db.session.commit()
            
            print(f"✅ Procesado correctamente checkout.session.completed para {customer_email} - Producto: {product_name}")

        except Exception as e:
            # En caso de cualquier fallo, revertimos la transacción de DB
            db.session.rollback() 
            print(f"❌ ERROR procesando checkout.session.completed en background: {e}")

@api.route('/retreats/current', methods=['GET'])
def get_current_retreat():

    event = Event.query.join(
        RetreatDetails,
        RetreatDetails.event_id == Event.id
    ).filter(
        Event.event_type == 'retiro',
        Event.is_active == True
    ).order_by(
        Event.date.asc()
    ).first()

    if not event:
        return jsonify({
            "message": "No hay ningún retiro activo"
        }), 404

    retreat = event.retreat_details

    rooms = RetreatRoom.query.filter_by(
        retreat_id=retreat.id,
        is_active=True
    ).order_by(
        RetreatRoom.priority_order.asc()
    ).all()

    return jsonify({
        "id": event.id,
        "name": event.name,
        "short_description": event.short_description,
        "long_description": event.long_description,
        "start_date": event.date.isoformat() if event.date else None,
        "end_date": retreat.end_date.isoformat() if retreat.end_date else None,
        "location": event.location,
        "max_participants": event.max_participants,
        "duration_days": retreat.duration_days,
        "nights": retreat.nights,
        "house_name": retreat.house_name,
        "house_description": retreat.house_description,
        "image_url": event.image_url,
        "rooms": [
            room.serialize() for room in rooms
        ]
    }), 200

# =====================================================
# RETREAT WELCOME FORM - SECURITY
# =====================================================

def hash_welcome_token(token):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def generate_welcome_token(reservation):

    token = secrets.token_urlsafe(32)

    reservation.welcome_token_hash = hash_welcome_token(token)

    reservation.welcome_token_expires_at = (
        datetime.utcnow() + timedelta(days=30)
    )

    return token

def remove_retreat_abandoned_contact(email):

    groups = [
        os.getenv("MAILERLITE_RETREAT_ABANDONED_GROUP_ID_ES"),
        os.getenv("MAILERLITE_RETREAT_ABANDONED_GROUP_ID_EN")
    ]

    results = []

    for group_id in groups:

        if group_id:

            removed = remove_subscriber_from_group(
                email,
                group_id
            )

            results.append(removed)

    return all(results)
def sync_retreat_abandoned_to_mailerlite(
    email,
    first_name,
    last_name,
    language
):
    try:

        group_id = os.getenv(
            "MAILERLITE_RETREAT_ABANDONED_GROUP_ID_EN"
            if language.startswith("en")
            else "MAILERLITE_RETREAT_ABANDONED_GROUP_ID_ES"
        )

        if not group_id:
            current_app.logger.warning(
                "[RETREAT] Grupo de abandono no configurado"
            )
            return False

        synced = add_subscriber_to_mailerlite(
            email,
            first_name,
            last_name,
            group_id
        )

        if synced:
            current_app.logger.info(
                "[RETREAT] Contacto añadido al grupo de recuperación"
            )

        return synced

    except Exception:
        current_app.logger.exception(
            "[RETREAT] Error sincronizando carrito abandonado"
        )
        return False

def sync_retreat_to_mailerlite(reservation_id):

    try:
        reservation = db.session.get(
            Reservation, reservation_id
        )

        if (
            not reservation
            or reservation.status != "confirmed"
            or not reservation.retreat_room_id
        ):
            return False

        language = (reservation.language or "es").lower()

        abandonment_removed = remove_retreat_abandoned_contact(
            reservation.customer_email
        )

        if not abandonment_removed:
            current_app.logger.warning(
                "Exclusión de cart abandonment pendiente. Reserva #%s",
                reservation_id
            )

        group_id = (
            Config.MAILERLITE_RETREAT_GROUP_ID_EN
            if language.startswith("en")
            else Config.MAILERLITE_RETREAT_GROUP_ID_ES
        )

        if not group_id:
            current_app.logger.error(
                "Grupo MailerLite del retiro no configurado"
            )
            return False

        name_parts = (
            reservation.customer_name or ""
        ).split(maxsplit=1)

        first_name = name_parts[0] if name_parts else ""
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        synced = add_subscriber_to_mailerlite(
            reservation.customer_email,
            first_name,
            last_name,
            group_id
        )

        if synced:
            current_app.logger.info(
                "MailerLite sincronizado. Reserva #%s",
                reservation_id
            )
        else:
            current_app.logger.warning(
                "MailerLite pendiente. Reserva #%s",
                reservation_id
            )

        return synced

    except Exception:
        current_app.logger.error(
            "Error de sincronización MailerLite. Reserva #%s",
            reservation_id
        )
        return False

def notify_admin_retreat_booking(reservation_id):

    try:

        reservation = Reservation.query.filter_by(
            id=reservation_id
        ).with_for_update().first()

        if not reservation:
            db.session.rollback()
            return False

        if reservation.status != "confirmed":
            db.session.rollback()
            return False

        if reservation.admin_notification_sent_at:
            db.session.rollback()
            return True

        sent = send_admin_retreat_notification(reservation)

        if sent:

            reservation.admin_notification_sent_at = (
                datetime.utcnow()
            )

            db.session.commit()

        else:

            db.session.rollback()

        return sent

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Error notificando nueva reserva al administrador"
        )

        return False

def send_retreat_booking_confirmation(reservation_id):

    try:

        # Bloquear la reserva para evitar envíos simultáneos
        reservation = Reservation.query.filter_by(
            id=reservation_id
        ).with_for_update().first()

        if (
            not reservation
            or reservation.status != "confirmed"
            or not reservation.retreat_room_id
        ):
            db.session.rollback()
            return False

        # No volver a enviar si ya se ha enviado
        if reservation.confirmation_email_sent_at:
            db.session.rollback()
            return True

        event = db.session.get(Event, reservation.event_id)
        retreat = event.retreat_details
        room = reservation.retreat_room
        payment_option = reservation.payment_option

        language = (reservation.language or "es").lower()
        language = "en" if language.startswith("en") else "es"

        # Formatear fechas
        def format_date(date):

            if not date:
                return ""

            return date.strftime("%d/%m/%Y")

        # Formatear importes
        def format_amount(amount):

            value = (amount or 0) / 100
            currency = (reservation.currency or "EUR").upper()

            formatted = f"{value:,.2f}"

            if language == "es":
                formatted = formatted.translate(
                    str.maketrans(",.", ".,")
                )

            symbol = "€" if currency == "EUR" else currency

            return f"{formatted} {symbol}"

        # Generar enlace privado de bienvenida
        token = generate_welcome_token(reservation)

        welcome_link = (
            f"{Config.FRONTEND_URL.rstrip('/')}"
            f"/retiro/bienvenida#token={token}"
        )

        print(f"[RETREAT EMAIL] Frontend URL: {Config.FRONTEND_URL}", flush=True)
       

        # Nombre de la modalidad de pago
        if reservation.installments == 1:

            payment_plan = (
                "Pago único"
                if language == "es"
                else "Single payment"
            )

        else:

            payment_plan = (
                f"{reservation.installments} cuotas mensuales"
                if language == "es"
                else f"{reservation.installments} monthly installments"
            )

        # Estado del pago
        if reservation.payment_status == "paid":

            payment_status = (
                "Pago completado"
                if language == "es"
                else "Payment completed"
            )

        else:

            payment_status = (
                "Reserva confirmada"
                if language == "es"
                else "Booking confirmed"
            )

        # Datos dinámicos de la plantilla
        template_data = {

            "first_name": reservation.customer_name.split()[0],

            "reservation_id": reservation.id,
            "booking_reference": reservation.booking_reference,

            "retreat_name": event.name,

            "location": event.location,

            "house_name": retreat.house_name,

            "start_date": format_date(event.date),

            "end_date": format_date(retreat.end_date),

            "room_name": room.name,

            "participants_count": reservation.participants_count,

            "payment_plan": payment_plan,

            "total_amount": format_amount(
                reservation.total_amount
            ),

            "amount_paid": format_amount(
                reservation.amount_paid
            ),

            "remaining_amount": format_amount(
                reservation.remaining_amount
            ),

            "payment_status": payment_status,

            "welcome_link": welcome_link
        }

        # Enviar email
        sent = send_retreat_confirmation_email(
            to_email=reservation.customer_email,
            template_data=template_data,
            language=language
        )

        if not sent:

            db.session.rollback()

            current_app.logger.error(
                "No se pudo enviar la confirmación de la reserva %s",
                reservation_id
            )

            return False

        # Guardar el token y registrar el envío
        reservation.confirmation_email_sent_at = datetime.utcnow()

        db.session.commit()

        current_app.logger.info(
            "Email de confirmación enviado para la reserva %s",
            reservation_id
        )

        return True

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Error preparando la confirmación de la reserva %s",
            reservation_id
        )

        return False

def retreat_browser_serializer():
    secret = os.environ.get("RETREAT_BROWSER_SECRET", "")
    if len(secret) < 32:
        raise RuntimeError("RETREAT_BROWSER_SECRET no configurado")
    return URLSafeTimedSerializer(secret, salt="retreat-browser-welcome-v1")


def create_retreat_browser_token(reservation):
    return "browser." + retreat_browser_serializer().dumps({
        "reservation_id": reservation.id,
        "session_id": reservation.stripe_checkout_session_id
    })


def get_reservation_by_welcome_token(token):

    if not isinstance(token, str):
        return None

    if not token or len(token) > 1024:
        return None

    if token.startswith("browser."):
        try:
            data = retreat_browser_serializer().loads(
                token[8:], max_age=86400
            )
            if not isinstance(data, dict) or not data.get("session_id"):
                return None
            return Reservation.query.filter_by(
                id=data["reservation_id"],
                stripe_checkout_session_id=data["session_id"],
                status="confirmed"
            ).filter(Reservation.retreat_room_id.isnot(None)).first()
        except (BadData, KeyError, TypeError, RuntimeError):
            return None

    if len(token) > 128:
        return None

    return Reservation.query.filter(
        Reservation.welcome_token_hash == hash_welcome_token(token),
        Reservation.welcome_token_expires_at > datetime.utcnow(),
        Reservation.status == "confirmed",
        Reservation.retreat_room_id.isnot(None)
    ).first()


# =====================================================
# RETREAT WELCOME FORM - GET
# =====================================================

@api.route('/retreats/welcome', methods=['GET'])
def get_retreat_welcome():

    token = request.headers.get("Authorization", "")

    if not token.startswith("Bearer "):
        return jsonify({"error": "Acceso no autorizado"}), 401

    token = token[7:].strip()

    reservation = get_reservation_by_welcome_token(token)

    if not reservation:
        return jsonify({
            "error": "El enlace no es válido o ha caducado"
        }), 401

    response = jsonify({

        "first_name": reservation.customer_name.split(" ")[0],

        "completed": reservation.welcome_completed_at is not None,

        "completed_at": (
            reservation.welcome_completed_at.isoformat()
            if reservation.welcome_completed_at else None
        ),

        "howDidYouHear": reservation.how_did_you_hear or "",
        "artisticExpression": reservation.artistic_expression or "",
        "whyInterested": reservation.why_interested or "",
        "comments": reservation.comments or "",

        "subscribeToNewsletter": bool(
            reservation.subscribe_to_newsletter
        ),

        "consentForImage": bool(
            reservation.consent_for_image
        ),

        "healthConsent": (
            reservation.health_consent_at is not None
            and reservation.health_consent_version
            == RETREAT_HEALTH_CONSENT_VERSION
        )

    })

    response.headers["Cache-Control"] = "no-store"

    return response, 200

# =====================================================
# RETREAT WELCOME FORM - SAVE
# =====================================================

@api.route('/retreats/welcome', methods=['POST'])
def save_retreat_welcome():

    token = request.headers.get("Authorization", "")

    if not token.startswith("Bearer "):
        return jsonify({"error": "Acceso no autorizado"}), 401

    token = token[7:].strip()

    reservation = get_reservation_by_welcome_token(token)

    if not reservation:
        return jsonify({
            "error": "El enlace no es válido o ha caducado"
        }), 401

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Datos inválidos"}), 400

    def get_text(key):
        value = payload.get(key, "")
        return value.strip() if isinstance(value, str) else ""

    # Respuestas generales

    how_did_you_hear = get_text("howDidYouHear")
    artistic_expression = get_text("artisticExpression")
    why_interested = get_text("whyInterested")

    # Alimentación, salud y comentarios

    dietary_preferences = get_text("dietaryPreferences")
    health_conditions = get_text("healthConditions")
    additional_comments = get_text("additionalComments")

    # Consentimientos

    health_consent = payload.get("healthConsent") is True
    consent_for_image = payload.get("consentForImage") is True
    subscribe_to_newsletter = (
        payload.get("subscribeToNewsletter") is True
    )

    # Validación de longitud

    if len(how_did_you_hear) > 255:
        return jsonify({
            "error": "La respuesta sobre cómo nos conociste es demasiado larga"
        }), 400

    text_fields = [
        artistic_expression,
        why_interested,
        dietary_preferences,
        health_conditions,
        additional_comments
    ]

    if any(len(value) > 3000 for value in text_fields):
        return jsonify({
            "error": "Alguna de las respuestas es demasiado larga"
        }), 400

    # Validación del consentimiento de salud

    if (
        dietary_preferences
        or health_conditions
        or additional_comments
    ) and not health_consent:

        return jsonify({
            "error": (
                "Para guardar información en el apartado de cuidados "
                "debes aceptar el consentimiento correspondiente"
            )
        }), 400

    # Unificar las respuestas en comments

    comments_sections = []

    if dietary_preferences:
        comments_sections.append(
            "RESTRICCIONES O PREFERENCIAS ALIMENTARIAS:\n"
            + dietary_preferences
        )

    if health_conditions:
        comments_sections.append(
            "CONDICIONES DE SALUD:\n"
            + health_conditions
        )

    if additional_comments:
        comments_sections.append(
            "COMENTARIOS ADICIONALES:\n"
            + additional_comments
        )

    try:

        now = datetime.utcnow()

        reservation.how_did_you_hear = how_did_you_hear
        reservation.artistic_expression = artistic_expression
        reservation.why_interested = why_interested

        reservation.comments = "\n\n".join(comments_sections)

        reservation.consent_for_image = consent_for_image

        reservation.subscribe_to_newsletter = (
            subscribe_to_newsletter
        )

        # Guardar consentimiento de salud

        if health_consent:

            if (
                not reservation.health_consent_at
                or reservation.health_consent_version
                != RETREAT_HEALTH_CONSENT_VERSION
            ):

                reservation.health_consent_at = now

                reservation.health_consent_version = (
                    RETREAT_HEALTH_CONSENT_VERSION
                )

        else:

            reservation.health_consent_at = None
            reservation.health_consent_version = None

        # Registrar la cumplimentación del formulario

        reservation.welcome_completed_at = now

        db.session.commit()

        return jsonify({
            "message": "Perfil guardado correctamente",
            "completed": True,
            "completed_at": now.isoformat()
        }), 200

    except Exception:

        db.session.rollback()

        return jsonify({
            "error": "No se pudo guardar el formulario"
        }), 500

# =====================================================
# RETREAT CONFIRMATION
# =====================================================

@api.route('/retreats/confirmation', methods=['GET'])
def get_retreat_confirmation():

    session_id = request.args.get("session_id", "").strip()

    if not session_id or not session_id.startswith("cs_"):
        return jsonify({
            "error": "Sesión de pago inválida"
        }), 400

    try:

        reservation = Reservation.query.filter_by(
            stripe_checkout_session_id=session_id
        ).first()

        if not reservation or not reservation.retreat_room_id:
            return jsonify({
                "error": "Reserva no encontrada"
            }), 404

        # El webhook todavía no ha confirmado la reserva
        if reservation.status != "confirmed":

            return jsonify({
                "status": reservation.status,
                "payment_status": reservation.payment_status
            }), 200

        event = db.session.get(Event, reservation.event_id)
        retreat = event.retreat_details
        room = reservation.retreat_room
        payment_option = reservation.payment_option

        return jsonify({

            "reservation_id": reservation.id,
            "booking_reference": reservation.booking_reference,

            "status": reservation.status,
            "payment_status": reservation.payment_status,   

            "event": {
                "name": event.name,
                "location": event.location,
                "start_date": (
                    event.date.isoformat()
                    if event.date else None
                ),
                "end_date": (
                    retreat.end_date.isoformat()
                    if retreat.end_date else None
                ),
                "duration_days": retreat.duration_days,
                "nights": retreat.nights,
                "house_name": retreat.house_name
            },

            "room": {
                "name": room.name,
                "name_en": room.name_en,
                "slug": room.slug,
                "image_url": room.image_url
            },

            "participants_count": reservation.participants_count,

            "payment": {
                "name": payment_option.name if payment_option else None,
                "name_en": payment_option.name_en if payment_option else None,
                "installments": reservation.installments,
                "total_amount": reservation.total_amount,
                "amount_paid": reservation.amount_paid,
                "remaining_amount": reservation.remaining_amount,
                "currency": reservation.currency
            },

            "confirmed_at": (
                reservation.confirmed_at.isoformat()
                if reservation.confirmed_at else None
            )

        }), 200

    except Exception:

        current_app.logger.exception(
            "Error consultando confirmación del retiro"
        )

        return jsonify({
            "error": "No se pudo consultar la reserva"
        }), 500

@api.route("/stripe-webhook", methods=["POST"])
def stripe_webhook():

    payload = request.get_data()
    sig_header = request.headers.get("Stripe-Signature")

    try:
        event = stripe.Webhook.construct_event(
            payload,
            sig_header,
            Config.STRIPE_WEBHOOK_SECRET
        )

    except Exception as e:
        return str(e), 400

    event_type = event["type"]

    if event_type == "checkout.session.completed":

        session = event["data"]["object"]
        metadata = session.get("metadata") or {}

        # =========================================
        # RETIROS
        # =========================================

        if metadata.get("purchase_type") == "retreat":

            try:

                if session.get("payment_status") not in [
                    "paid",
                    "no_payment_required"
                ]:
                    return jsonify({
                        "success": True,
                        "payment_pending": True
                    }), 200

                # Pago único
                if session.get("mode") == "payment":

                    process_retreat_checkout_session(session)

                # Pago fraccionado
                elif session.get("mode") == "subscription":

                    process_retreat_subscription_checkout(session)

                else:
                    raise ValueError(
                        "Modalidad de pago no soportada"
                    )

                reservation_id = int(
                    metadata["reservation_id"]
                )

                db.session.rollback()

                sync_retreat_to_mailerlite(
                    reservation_id
                )

                admin_notified = notify_admin_retreat_booking(
                    reservation_id
                )

                if not admin_notified:
                    current_app.logger.warning(
                        "Notificación al administrador pendiente. Reserva #%s",
                        reservation_id
                    )

                email_sent = send_retreat_booking_confirmation(
                    reservation_id
                )

                if not email_sent:
                    return jsonify({
                        "success": False,
                        "reservation_processed": True,
                        "error": "Email de confirmación pendiente"
                    }), 500

                return jsonify({
                    "success": True,
                    "purchase_type": "retreat",
                    "confirmation_email_sent": True
                }), 200

            except Exception:

                db.session.rollback()

                current_app.logger.exception(
                    "Error procesando pago del retiro"
                )

                return jsonify({
                    "error": "Error procesando reserva del retiro"
                }), 500

        # =========================================
        # FLUJO ORIGINAL: EBOOKS Y EVENTOS
        # =========================================

        checkout_session = stripe.checkout.Session.retrieve(
            session["id"],
            expand=["line_items"]
        )

        session["line_items"] = checkout_session["line_items"]

        app_instance = current_app._get_current_object()

        threading.Thread(
            target=process_checkout_session,
            args=(app_instance, session)
        ).start()

    elif event_type == "invoice.paid":

        invoice = event["data"]["object"]

        try:

            process_retreat_installment_payment(invoice)

        except Exception:

            db.session.rollback()

            current_app.logger.exception(
                "Error procesando cuota del retiro"
            )

            return jsonify({
                "error": "Error procesando cuota"
            }), 500

    elif event_type == "invoice.payment_failed":

        invoice = event["data"]["object"]

        try:

            process_retreat_installment_failure(invoice)

        except Exception:

            db.session.rollback()

            current_app.logger.exception(
                "Error procesando cuota fallida"
            )

            return jsonify({
                "error": "Error procesando cuota fallida"
            }), 500

    return jsonify({"success": True}), 200

# --- NUEVO ENDPOINT PARA GESTIONAR EL FORMULARIO DE LEAD MAGNET ---
@api.route('/lead-magnet-subscribe', methods=['POST'])
def handle_lead_magnet_subscribe():
    print("DEBUG: Entrando a handle_lead_magnet_subscribe.")
    try:
        data = request.json
        first_name = data.get('firstName')
        last_name = data.get('lastName')
        email = data.get('email')
        language = data.get('language') # e.g., 'es-ES', 'en', 'es'

        if not all([first_name, last_name, email, language]):
            return jsonify(error="Faltan campos obligatorios."), 400
        
        # 1. Guardar/Actualizar en la Base de Datos (DB)
        # -------------------------------------------------
        try:
            # Lógica para guardar/actualizar en DB (dejo el código anterior)
            existing_subscriber = Subscriber.query.filter_by(email=email).first()
            if existing_subscriber:
                existing_subscriber.first_name = first_name
                existing_subscriber.last_name = last_name
                db.session.commit()
                print(f"DEBUG: Email {email} ya suscrito en tu DB. Datos actualizados.")
            else:
                new_subscriber = Subscriber(
                    first_name=first_name,
                    last_name=last_name,
                    email=email
                )
                db.session.add(new_subscriber)
                db.session.commit()
                print(f"DEBUG: Nuevo suscriptor añadido a tu DB: {email}")
        except Exception as db_e:
            db.session.rollback()
            print(f"ERROR: Fallo al guardar suscriptor en la base de datos: {db_e}")
            # Continuamos, no queremos un fallo de DB que detenga la suscripción
            # Pero en producción, podrías querer manejar este error más seriamente.


        # 2. Lógica de Mapeo de Idiomas (Mejorado)
        # ----------------------------------------
        
        # Diccionario para mapear códigos de idioma principal a IDs de grupo de MailerLite
        LANGUAGE_MAPPING = {
            'es': MAILERLITE_GROUP_LM1_ES,
            'en': MAILERLITE_GROUP_LM1_EN,
            # Añade otros idiomas aquí si los tienes, e.g., 'fr': MAILERLITE_GROUP_LM1_FR
        }

        # Normalizar el idioma: toma solo el código principal (ej: 'es-ES' -> 'es')
        normalized_lang = language.split('-')[0].lower()
        
        # Buscar el ID de grupo
        target_group_id = LANGUAGE_MAPPING.get(normalized_lang)

        # 3. Aplicar Lógica de Respaldo (Fallback)
        # ----------------------------------------
        if not target_group_id:
            # Si el ID del grupo no se encontró, usamos la lista de respaldo (el grupo en español)
            print(f"ERROR: No se encontró un ID de grupo válido para el idioma '{language}'. Usando lista de respaldo: {FALLBACK_GROUP_ID}")
            target_group_id = FALLBACK_GROUP_ID
        else:
            print(f"DEBUG: Idioma '{language}' mapeado a grupo: {target_group_id}")


        # 4. Añadir a MailerLite
        # -------------------------
        mailerlite_added = add_subscriber_to_mailerlite(
            email=email,
            first_name=first_name,
            last_name=last_name,
            group_id=target_group_id
        )

        if not mailerlite_added:
            print(f"ERROR: Fallo al añadir suscriptor {email} en MailerLite.")
            # Aunque la DB lo tenga, la acción principal falló. Error 500 para el cliente.
            return jsonify(error="Error al suscribirte. Por favor, inténtalo de nuevo."), 500
        
        # Éxito
        return jsonify(message="¡Gracias por suscribirte! Revisa tu bandeja de entrada."), 200

    except Exception as e:
        print(f"ERROR GENERAL en /api/lead-magnet-subscribe: {e}")
        return jsonify(error="Ocurrió un error inesperado al procesar tu solicitud."), 500


@api.route('/waitlist-subscribe', methods=['POST'])
def handle_waitlist_subscribe():
    print("DEBUG: Entrando a handle_waitlist_subscribe.")
    try:
        data = request.json
        first_name = data.get('firstName')
        last_name = data.get('lastName')
        email = data.get('email')
        language = data.get('language') # e.g., 'es-ES', 'en', 'es'

        # *** Validación de Campos ***
        if not all([first_name, last_name, email]): 
            # El idioma no es crítico para la suscripción, pero sí para la UX
            return jsonify(error="Faltan campos obligatorios."), 400
        
        # 1. Guardar/Actualizar en la Base de Datos (DB) ✅
        # -------------------------------------------------
        try:
            existing_subscriber = Subscriber.query.filter_by(email=email).first()
            if existing_subscriber:
                # Actualiza los datos si el suscriptor ya existe
                existing_subscriber.first_name = first_name
                existing_subscriber.last_name = last_name
                # Si tu modelo tiene un campo para registrar que está en la lista de espera, 
                # lo actualizarías aquí: existing_subscriber.is_waitlist = True
                db.session.commit()
                print(f"DEBUG: Email {email} encontrado en DB. Datos actualizados.")
            else:
                # Crea un nuevo suscriptor
                new_subscriber = Subscriber(
                    first_name=first_name,
                    last_name=last_name,
                    email=email
                    # Si tu modelo tiene un campo para la lista de espera, 
                    # lo inicializarías aquí: is_waitlist=True
                )
                db.session.add(new_subscriber)
                db.session.commit()
                print(f"DEBUG: Nuevo suscriptor añadido a tu DB: {email}")
        except Exception as db_e:
            db.session.rollback()
            print(f"ERROR: Fallo al guardar suscriptor en la base de datos: {db_e}")
          
        target_group_id = WAITING_LIST_GROUP_ID # ¡Asegúrate de que esta variable esté cargada!

        print(f"DEBUG: Añadiendo suscriptor a la lista de espera de MailerLite con ID: {target_group_id}")


        # 3. Añadir a MailerLite
        # -------------------------
        mailerlite_added = add_subscriber_to_mailerlite(
            email=email,
            first_name=first_name,
            last_name=last_name,
            group_id=target_group_id, # <-- ID ÚNICO DE LA LISTA DE ESPERA
        )

        if not mailerlite_added:
            print(f"ERROR: Fallo al añadir suscriptor {email} a la lista de espera de MailerLite.")
            # Si MailerLite falla, devolvemos un error al cliente
            return jsonify(error="Error al suscribirte a la lista de espera. Por favor, inténtalo de nuevo."), 500
        
        # Éxito: Mensaje de lista de espera
        return jsonify(message="¡Estupendo! Estás en la lista de espera. Te avisaremos cuando el evento esté disponible."), 200

    except Exception as e:
        print(f"ERROR GENERAL en /api/waitlist-subscribe: {e}")
        return jsonify(error="Ocurrió un error inesperado al procesar tu solicitud."), 500

        
@api.route('/contact', methods=['POST'])
def handle_contact_form():
    print("DEBUG: Entrando a handle_contact_form.")
    try:
        data = request.json

        first_name = data.get('firstName')
        last_name = data.get('lastName')
        email = data.get('email')
        message_content = data.get('message')
        subscribe_to_newsletter = data.get('subscribeToNewsletter')
        language = data.get('language')

        if not all([first_name, last_name, email, message_content]):
            return jsonify(error="Faltan campos obligatorios."), 400

        try:
            full_name = f"{first_name} {last_name}"

            new_contact_message = Contact(
                name=full_name,
                email=email,
                message=message_content
            )
            db.session.add(new_contact_message)
            db.session.commit()
            print("DEBUG: Mensaje de contacto guardado en la base de datos exitosamente.")
        except Exception as db_save_e:
            db.session.rollback()
            print(f"ERROR: Fallo al guardar mensaje de contacto en la base de datos: {db_save_e}")
            
        email_data = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "message": message_content,
            "subscribe_to_newsletter": subscribe_to_newsletter,
            "language": language
        }
        #email_subject = f"Nuevo Contacto desde la Web ({language.upper() if language else 'N/A'}): {first_name} {last_name}"
        email_subject = "Nuevo Contacto desde la Web"

        email_sent = send_contact_form_email(
            to_email=YOUR_RECEIVING_EMAIL,
            from_email=MAILERSEND_SENDER_EMAIL,
            from_name=MAILERSEND_SENDER_NAME,
            subject=email_subject,
            template_data=email_data
        )

        if email_sent:
            print("DEBUG: Email de notificación de contacto enviado con éxito (vía MailerSend).")
        else:
            print("ERROR: Fallo al enviar email de notificación de contacto (vía MailerSend).")

        if subscribe_to_newsletter:
            print(f"DEBUG: Procesando suscripción a newsletter para {email} (Idioma: {language})...")
            
            target_group_id = None
            if language == 'es':
                target_group_id = MAILERLITE_GROUP_ES
            elif language == 'en':
                target_group_id = MAILERLITE_GROUP_EN
            else:
                print(f"WARNING: Idioma '{language}' no reconocido. Usando grupo por defecto si está configurado.")
                target_group_id = MAILERLITE_DEFAULT_GROUP_ID

            try:
                existing_subscriber = Subscriber.query.filter_by(email=email).first()
                if existing_subscriber:
                    existing_subscriber.first_name = first_name
                    existing_subscriber.last_name = last_name
                    db.session.commit()
                    print(f"DEBUG: Email {email} ya suscrito en tu DB. Datos actualizados.")
                else:
                    new_subscriber = Subscriber(
                        first_name=first_name,
                        last_name=last_name,
                        email=email
                    )
                    db.session.add(new_subscriber)
                    db.session.commit()
                    print(f"DEBUG: Nuevo suscriptor añadido a tu DB: {email}")

                if target_group_id:
                    mailerlite_added = add_subscriber_to_mailerlite(
                        email=email,
                        first_name=first_name,
                        last_name=last_name,
                        group_id=target_group_id
                    )

                    if mailerlite_added:
                        print(f"DEBUG: Suscriptor {email} añadido/actualizado en MailerLite al grupo {target_group_id}.")
                    else:
                        print(f"ERROR: Fallo al añadir/actualizar suscriptor {email} en MailerLite.")
                else:
                    print("WARNING: No se pudo determinar un ID de grupo de MailerLite válido. Suscriptor no añadido a MailerLite.")

            except Exception as db_e:
                db.session.rollback()
                print(f"ERROR: Fallo al gestionar suscriptor en DB o MailerLite para {email}: {db_e}")

        return jsonify(message="Mensaje recibido con éxito."), 200

    except Exception as e:
        print(f"ERROR GENERAL en /api/contact: {e}")
        return jsonify(error="Ocurrió un error inesperado al procesar tu mensaje."), 500


@api.route('/event-registration', methods=['POST'])
def handle_event_registration():
    print("DEBUG: Entrando a handle_event_registration.")
    try:
        data = request.json

        # Obtenemos los datos del formulario, incluyendo el nombre del evento
        full_name = data.get('fullName')
        email = data.get('email')
        event_name = data.get('eventName')
        how_did_you_hear = data.get('howDidYouHear', None)
        artistic_expression = data.get('artisticExpression', None)
        why_interested = data.get('whyInterested', None)
        comments = data.get('comments', None)
        language = data.get('language')
        image_consent = data.get('consentForImage', False)

        if not all([full_name, email, event_name]):
            print("ERROR: Missing required fields for event registration.")
            return jsonify(error="Missing required fields: fullName, email, eventName."), 400
        
        if not '@' in email or not '.' in email:
            print("ERROR: Invalid email format.")
            return jsonify(error="Invalid email format."), 400

        # --- CAMBIO CRÍTICO: BUSCAR EL EVENTO EXISTENTE ---
        # Buscamos el evento en la base de datos por su nombre
        event = Event.query.filter_by(name=event_name).first()
        
        if not event:
            print(f"ERROR: Event with name '{event_name}' not found.")
            return jsonify(error=f"Event '{event_name}' does not exist."), 404

        # Opcional: Validar si el evento ya está lleno
        if event.max_participants and event.current_participants >= event.max_participants:
            print(f"ERROR: Event '{event_name}' is already full.")
            return jsonify(error=f"Event '{event_name}' is already full."), 400
            
        # Opcional: Evitar registros duplicados para el mismo evento
        existing_participant = EventParticipant.query.filter_by(event_id=event.id, email=email).first()
        if existing_participant:
            print(f"ERROR: Email {email} is already registered for event '{event_name}'.")
            return jsonify(error="You are already registered for this event."), 409

        # --- CAMBIO CRÍTICO: CREAR UNA INSTANCIA DEL NUEVO MODELO ---
        # Creamos una nueva instancia del modelo EventParticipant, enlazándolo al evento encontrado
        new_participant = EventParticipant(
            event_id=event.id, # Enlazamos el participante al ID del evento
            name=full_name,
            email=email,
            how_did_you_hear=how_did_you_hear,
            artistic_expression=artistic_expression,
            why_interested=why_interested,
            comments=comments,
            image_conset=image_consent
        )

        db.session.add(new_participant)
        
        # Incrementamos el contador de participantes del evento
        event.current_participants += 1
        
        db.session.commit()
        
        print(f"DEBUG: New event participant saved to DB: {new_participant.name} for event ID {new_participant.event_id}.")
        print(f"DEBUG: Event '{event.name}' now has {event.current_participants} participants.")

        # La lógica de suscripción a MailerLite se mantiene igual
        if data.get('subscribeToNewsletter'):
            # ... (tu código para MailerLite va aquí, se mantiene casi idéntico) ...
            print(f"DEBUG: Procesando suscripción a newsletter desde registro de evento para {email} (Idioma: {language})...")
            
            target_group_id = None
            if language == 'es':
                target_group_id = MAILERLITE_GROUP_ES
            elif language == 'en':
                target_group_id = MAILERLITE_GROUP_EN
            else:
                print(f"WARNING: Idioma '{language}' no reconocido en registro de evento. Usando grupo por defecto si está configurado.")
                target_group_id = MAILERLITE_DEFAULT_GROUP_ID

            try:
                existing_subscriber = Subscriber.query.filter_by(email=email).first()
                if existing_subscriber:
                    existing_subscriber.first_name = full_name.split(' ')[0] if full_name else ''
                    existing_subscriber.last_name = ' '.join(full_name.split(' ')[1:]) if full_name else ''
                    db.session.commit()
                    print(f"DEBUG: Email {email} ya suscrito en tu DB desde registro de evento. Datos actualizados.")
                else:
                    new_subscriber = Subscriber(
                        first_name=full_name.split(' ')[0] if full_name else '',
                        last_name=' '.join(full_name.split(' ')[1:]) if full_name else '',
                        email=email
                    )
                    db.session.add(new_subscriber)
                    db.session.commit()
                    print(f"DEBUG: Nuevo suscriptor añadido a tu DB desde registro de evento: {email}")

                if target_group_id:
                    mailerlite_added = add_subscriber_to_mailerlite(
                        email=email,
                        first_name=full_name.split(' ')[0] if full_name else '',
                        last_name=' '.join(full_name.split(' ')[1:]) if full_name else '',
                        group_id=target_group_id
                    )

                    if mailerlite_added:
                        print(f"DEBUG: Suscriptor {email} añadido/actualizado en MailerLite al grupo {target_group_id} desde registro de evento.")
                    else:
                        print(f"ERROR: Fallo al añadir/actualizar suscriptor {email} en MailerLite desde registro de evento.")
                else:
                    print("WARNING: No se pudo determinar un ID de grupo de MailerLite válido para registro de evento. Suscriptor no añadido a MailerLite.")

            except Exception as db_e:
                db.session.rollback()
                print(f"ERROR: Fallo al gestionar suscriptor en DB o MailerLite desde registro de evento para {email}: {db_e}")

        return jsonify(message="Event registration successful!"), 201

    except Exception as e:
        db.session.rollback()
        print(f"ERROR GENERAL in /api/event-registration: {e}")
        return jsonify(error="An unexpected error occurred during registration."), 500


@api.route('/event', methods=['POST'])
@jwt_required()  # Requerir token JWT para esta ruta
def create_event():
    # Identificar al usuario que hizo la solicitud
    current_user_email = get_jwt_identity()

    # Verificar si el usuario es un administrador
    admin = Admins.query.filter_by(email=current_user_email).first()
    if not admin:
        return jsonify({"msg": "Admin privileges required"}), 403

    try:
        data = request.get_json()

        # Validación de campos obligatorios
        if not all(k in data for k in ('name', 'date', 'location')):
            return jsonify({"msg": "Missing required fields: name, date, location"}), 400

        # Validación de la fecha
        try:
            event_date = datetime.fromisoformat(data['date'])
        except ValueError:
            return jsonify({"msg": "Invalid date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}), 400
        
        # Opcional: Validar si el evento ya existe para evitar duplicados
        existing_event = Event.query.filter_by(name=data['name']).first()
        if existing_event:
            return jsonify({"msg": f"An event with the name '{data['name']}' already exists."}), 409

        # Crear una nueva instancia del modelo Event
        new_event = Event(
            name=data['name'],
            short_description=data.get('short_description'),
            long_description=data.get('long_description'),
            date=event_date,
            location=data['location'],
            max_participants=data.get('max_participants'),
            price_1=data.get('price_1'),
            price_2=data.get('price_2'),
            price_3=data.get('price_3'),
            price_4=data.get('price_4'),
            is_active=data.get('is_active', True),  # Por defecto activo
            image_url=data.get('image_url')
        )

        db.session.add(new_event)
        db.session.commit()

        return jsonify(new_event.serialize()), 201

    except Exception as e:
        db.session.rollback()
        print(f"Error creating event: {e}")
        return jsonify({"msg": "Internal server error"}), 500


@api.route('/events', methods=['GET']) # Se cambia a 'events' para diferenciarla de la ruta de admin.
def get_public_events():
    """api
    Ruta para que los clientes obtengan una lista de todos los eventos activos.
    """
    try:
        events = Event.query.filter_by(is_active=True).order_by(Event.priority_order.asc()).all()
        if not events:
            return jsonify({"msg": "No active events found"}), 404

        serialized_events = [event.serialize() for event in events]
        return jsonify(serialized_events), 200

    except Exception as e:
        print(f"Error retrieving public events: {e}")
        return jsonify({"msg": "Internal server error"}), 500

# ...
@api.route('/events/<int:event_id>', methods=['GET'])
def get_single_event(event_id):
    """
    Ruta para obtener un solo evento.
    """
    try:
        event = Event.query.get(event_id)
        if not event:
            return jsonify({"msg": "Event not found"}), 404

        return jsonify(event.serialize()), 200

    except Exception as e:
        print(f"Error retrieving event with id {event_id}: {e}")
        return jsonify({"msg": "Internal server error"}), 500



@api.route('/admin/events/<int:event_id>/photos', methods=['POST'])
@jwt_required()
def upload_photo(event_id):
    """
    Ruta para que un admin suba una foto a un evento específico.
    """
    try:
        # 1. Obtener la identidad (que es un diccionario)
        admin_identity = get_jwt_identity()
        # 2. Extraer el email del diccionario para la consulta
        admin_email = admin_identity.get('email')

        # Esto es lo que estaba fallando
        admin = Admins.query.filter_by(email=admin_email).first()
        if not admin:
            return jsonify({"msg": "Admin privileges required"}), 403

        event = Event.query.get(event_id)
        if not event:
            return jsonify({"msg": "Event not found"}), 404

        if 'file' not in request.files:
            return jsonify({"msg": "No se encontró el archivo"}), 400

        file_to_upload = request.files['file']

        if file_to_upload.filename == '':
            return jsonify({"msg": "No se seleccionó un archivo"}), 400

        # Subir el archivo a Cloudinary
        folder_name = f'event_photos/event_{event_id}'
        upload_result = cloudinary.uploader.upload(file_to_upload, folder=folder_name)
        photo_url = upload_result['secure_url']

        new_photo = Photo(event_id=event_id, url=photo_url)
        db.session.add(new_photo)
        db.session.commit()

        return jsonify({"msg": "Foto subida con éxito", "photo": new_photo.serialize()}), 201

    except Exception as e:
        db.session.rollback()
        print(f"Error al subir la foto: {e}")
        return jsonify({"msg": f"Error al subir la foto: {e}"}), 500
        

@api.route('/events/<int:event_id>/photos', methods=['GET'])
def get_event_photos(event_id):
    """
    Ruta pública para obtener todas las fotos de un evento específico.
    """
    try:
        event = Event.query.get(event_id)
        if not event:
            return jsonify({"msg": "Event not found"}), 404
        
        # Como ya configuramos la relación en el modelo, podemos acceder directamente
        # a las fotos del evento.
        photos = [photo.serialize() for photo in event.photos]
        
        return jsonify(photos), 200

    except Exception as e:
        print(f"Error retrieving photos for event {event_id}: {e}")
        return jsonify({"msg": "Internal server error"}), 500



@api.route('/admin/event/<int:event_id>', methods=['PUT'])
@jwt_required()
def update_event(event_id):
   
    try:
        # Verificar si el usuario es un administrador
        current_user_email = get_jwt_identity()
        admin = Admins.query.filter_by(email=current_user_email).first()
        if not admin:
            return jsonify({"msg": "Admin privileges required"}), 403

        # Buscar el evento por su ID
        event = Event.query.get(event_id)
        if not event:
            return jsonify({"msg": "Event not found"}), 404

        data = request.get_json()

        # Actualizar solo los campos que se envían en el JSON
        if 'name' in data:
            event.name = data['name']
        if 'short_description' in data:
            event.short_description = data['short_description']
        if 'long_description' in data:
            event.long_description = data['long_description']
        if 'date' in data:
            try:
                event.date = datetime.fromisoformat(data['date'])
            except ValueError:
                return jsonify({"msg": "Invalid date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}), 400
        if 'location' in data:
            event.location = data['location']
        if 'max_participants' in data:
            event.max_participants = data['max_participants']
        if 'price_1' in data:
            event.price_1 = data['price_1']
        if 'price_2' in data:
            event.price_2 = data['price_2']
        if 'price_3' in data:
            event.price_3 = data['price_3']
        if 'price_4' in data:
            event.price_4 = data['price_4']
        if 'is_active' in data:
            event.is_active = data['is_active']
        if 'image_url' in data:
            event.image_url = data['image_url']

        db.session.commit()

        return jsonify(event.serialize()), 200

    except Exception as e:
        db.session.rollback()
        print(f"Error updating event with id {event_id}: {e}")
        return jsonify({"msg": "Internal server error"}), 500


@api.route('/admin/event/<int:event_id>', methods=['DELETE'])
@jwt_required()
def delete_event(event_id):
    """
    Ruta para que los administradores eliminen un evento y sus participantes asociados.
    """
    try:
        # Verificar si el usuario es un administrador
        current_user_email = get_jwt_identity()
        admin = Admins.query.filter_by(email=current_user_email).first()
        if not admin:
            return jsonify({"msg": "Admin privileges required"}), 403

        # Buscar el evento por su ID
        event = Event.query.get(event_id)
        if not event:
            return jsonify({"msg": "Event not found"}), 404

        # Eliminar el evento
        # Con el borrado en cascada configurado en el modelo (si lo haces),
        # también se borrarán los participantes.
        # Si no lo tienes, deberías borrarlos manualmente primero.
        # Por ejemplo: EventParticipant.query.filter_by(event_id=event.id).delete()
        db.session.delete(event)
        db.session.commit()

        return jsonify({"msg": f"Event with ID {event_id} has been deleted."}), 200

    except Exception as e:
        db.session.rollback()
        print(f"Error deleting event with id {event_id}: {e}")
        return jsonify({"msg": "Internal server error"}), 500

# Asegúrate de que las siguientes importaciones están disponibles
# from tu_app import db
# from tu_app.models import Event, InformationRequest, Subscriber
# from .email_services import send_admin_info_request_notification, add_subscriber_to_mailerlite 
# Y las constantes de MailerLite deben estar accesibles aquí.

@api.route('/information-request', methods=['POST'])
def handle_information_request():
    payload = request.get_json()
    
    # 0. Validar campos obligatorios
    if not all([payload.get('event_id'), payload.get('name'), payload.get('email')]):
        return jsonify({"msg": "Faltan campos obligatorios (event_id, name, email)."}), 400
    
    try:
        event_id = payload['event_id']
        event = Event.query.get(event_id)
        if not event:
            return jsonify({"msg": "Evento no encontrado."}), 404

        # 1. Guardar el Lead (InformationRequest)
        new_request = InformationRequest(
            event_id=event_id,
            name=payload['name'],
            email=payload['email'],
            phone=payload.get('phone'),
            comments=payload.get('message'), # Usamos 'message' del frontend, mapeado a 'comments' en la DB
            is_read=False
        )
        
        db.session.add(new_request)
        db.session.commit()
        print(f"DEBUG: InformationRequest guardado para {payload['email']}")

        # 2. --- PROCESAR SUSCRIPCIÓN AUTOMÁTICA (Lógica integrada) ---
        
        full_name = payload['name'].strip()
        name_parts = full_name.split(maxsplit=1)
        
        first_name = name_parts[0] if name_parts else ''
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        email = payload['email']
        
        # NOTA: Definimos el idioma como 'es' por defecto, ya que el frontend no lo envía
        lead_language = 'es' 

        # A. Determinar el grupo de MailerLite
        target_group_id = None
        if lead_language == 'es':
            # Asume que MAILERLITE_GROUP_ES está accesible en este archivo
            target_group_id = MAILERLITE_GROUP_ES_IR 
        elif lead_language == 'en':
            target_group_id = MAILERLITE_GROUP_EN_IR
        else:
            target_group_id = MAILERLITE_GROUP_ES_IR

        try:
            # B. Gestión en la Base de Datos local
            existing_subscriber = Subscriber.query.filter_by(email=email).first()
            if existing_subscriber:
                existing_subscriber.first_name = first_name
                existing_subscriber.last_name = last_name
                db.session.commit()
                print(f"DEBUG: Email {email} ya suscrito en DB. Datos actualizados.")
            else:
                new_subscriber = Subscriber(
                    first_name=first_name,
                    last_name=last_name,
                    email=email
                )
                db.session.add(new_subscriber)
                db.session.commit()
                print(f"DEBUG: Nuevo suscriptor añadido a DB: {email}")

            # C. Gestión en MailerLite
            if target_group_id:
                # add_subscriber_to_mailerlite debe ser importada desde email_services
                mailerlite_added = add_subscriber_to_mailerlite(
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    group_id=target_group_id
                )
                if mailerlite_added:
                    print(f"DEBUG: Suscriptor {email} añadido/actualizado en MailerLite al grupo {target_group_id}.")
                else:
                    print(f"ERROR: Fallo al añadir/actualizar suscriptor {email} en MailerLite.")
            else:
                print("WARNING: ID de grupo de MailerLite no válido. Suscriptor no añadido a MailerLite.")

        except Exception as db_e:
            db.session.rollback()
            print(f"ERROR: Fallo al gestionar suscriptor en DB o MailerLite para {email}: {db_e}")

        # 3. ENVÍO DE EMAIL AL ADMINISTRADOR
        admin_notification_data = {
            'event_name': event.name,
            'name': full_name,
            'email': email,
            'phone': payload.get('phone'),
            'comments': payload.get('message') 
        }
        # send_admin_info_request_notification debe ser importada desde email_services
        send_admin_info_request_notification(admin_notification_data)
        
        return jsonify({"msg": "Solicitud de información y suscripción enviada con éxito!", "id": new_request.id}), 201

    except Exception as e:
        db.session.rollback()
        print(f"ERROR: Fallo en la ruta /information-request: {str(e)}")
        return jsonify({"msg": "Ocurrió un error al procesar la solicitud."}), 500


@api.route('/payment-failure', methods=['POST'])
def handle_payment_failure():
    """
    Registra una solicitud de información para un usuario que no completó un pago.
    Esto permite hacer seguimiento a leads que abandonaron el proceso de compra.
    """
    payload = request.get_json()
    if not payload:
        return jsonify({"msg": "No se recibió el cuerpo de la solicitud en formato JSON."}), 400

    required_fields = ['event_id', 'name', 'email']
    for field in required_fields:
        if field not in payload or not payload[field]:
            return jsonify({"msg": f"El campo '{field}' es obligatorio."}), 400
            
    try:
        # Se crea una nueva solicitud de información, reutilizando el modelo
        new_request = InformationRequest(
            event_id=payload['event_id'],
            name=payload['name'],
            email=payload['email'],
            # Opcionalmente, puedes añadir un comentario para diferenciar este tipo de solicitud
            comments=f"Posible lead: El usuario abandonó el proceso de pago para el evento ID {payload['event_id']}.",
            phone=payload.get('phone'),
            is_read=False
        )
        
        db.session.add(new_request)
        db.session.commit()
        
        return jsonify({"msg": "Fallo de pago registrado y lead capturado."}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Ocurrió un error al procesar el fallo de pago: {str(e)}"}), 500


@api.route('/reservation', methods=['POST'])
def handle_reservation():
    payload = request.get_json()
    # ... tu validación de campos ...
    
    try:
        event = Event.query.get(payload['event_id'])
        if not event:
            return jsonify({"msg": "Evento no encontrado."}), 404

        new_reservation = Reservation(
            event_id=payload['event_id'],
            name=payload['name'],
            email=payload['email'],
            phone=payload.get('phone'),
            participants_count=payload['participants_count'],
            status='pending'
        )
        
        db.session.add(new_reservation)
        db.session.commit()
        
        # --- ENVÍO DE EMAIL AL ADMINISTRADOR ---
        admin_notification_data = {
            'event_name': event.name,
            'name': payload['name'],
            'email': payload['email'],
            'phone': payload.get('phone'),
            'participants_count': payload['participants_count']
        }
        send_admin_reservation_notification(admin_notification_data)
        
        return jsonify({"msg": "Reserva registrada con éxito!", "id": new_reservation.id}), 201

    except Exception as e:
        db.session.rollback()
        print(f"ERROR: Fallo en la ruta /reservation: {str(e)}")
        return jsonify({"msg": "Ocurrió un error al procesar la reserva."}), 500


# =====================================================
# RETREAT REGISTRATION
# =====================================================

RETREAT_TERMS_VERSION = "1.0"
RETREAT_MARKETING_CONSENT_VERSION = "1.0"
RETREAT_HEALTH_CONSENT_VERSION = "1.0"
RETREAT_PAYMENT_DEADLINE_DAYS = 7


def add_retreat_months(date, months):
    month_index = date.month - 1 + months
    year = date.year + month_index // 12
    month = month_index % 12 + 1

    day = min(
        date.day,
        calendar.monthrange(year, month)[1]
    )

    return date.replace(
        year=year,
        month=month,
        day=day
    )

def configure_retreat_subscription(subscription_id, reservation):

    installments = reservation.installments

    if installments not in (2, 3):
        raise ValueError("Número de cuotas no válido")

    subscription = stripe.Subscription.retrieve(subscription_id)

    # Recuperar la programación si ya existe
    schedule_id = subscription.get("schedule")

    if schedule_id:

        schedule = stripe.SubscriptionSchedule.retrieve(
            schedule_id
        )

    else:

        schedule = stripe.SubscriptionSchedule.create(
            from_subscription=subscription_id,
            idempotency_key=f"retreat-schedule-{subscription_id}"
        )

    # Recuperar la fase actual
    phase = schedule.phases[0]

    items = [
        {
            "price": item["price"],
            "quantity": item.get("quantity") or 1
        }
        for item in phase["items"]
    ]

    phase_params = {
        "start_date": phase["start_date"],
        "iterations": installments,
        "items": items,
        "proration_behavior": "none"
    }

    # Conservar los descuentos existentes
    discounts = []

    for discount in phase.get("discounts") or []:

        if discount.get("discount"):
            discounts.append({
                "discount": discount["discount"]
            })

        elif discount.get("promotion_code"):
            discounts.append({
                "promotion_code": discount["promotion_code"]
            })

        elif discount.get("coupon"):
            discounts.append({
                "coupon": discount["coupon"]
            })

    if discounts:
        phase_params["discounts"] = discounts

    # Programar la finalización automática
    schedule = stripe.SubscriptionSchedule.modify(
        schedule.id,
        end_behavior="cancel",
        proration_behavior="none",
        phases=[phase_params],
        idempotency_key=(
            f"retreat-schedule-config-"
            f"{subscription_id}-{installments}"
        )
    )

    return schedule

def create_retreat_checkout_session(reservation, payment_option):

    frontend_url = Config.FRONTEND_URL.rstrip("/")
    print(
    f"[RETREAT CHECKOUT] Frontend URL: {frontend_url}",
    flush=True
)
    is_installment_plan = reservation.installments > 1
    metadata = {
        "purchase_type": "retreat",
        "reservation_id": str(reservation.id),
        "booking_reference": reservation.booking_reference,
        "event_id": str(reservation.event_id),
        "room_id": str(reservation.retreat_room_id),
        "payment_option_id": str(payment_option.id),
        "installments": str(reservation.installments),
        "total_amount": str(reservation.total_amount)
    }

    checkout_params = {
        "payment_method_types": ["card"],

        "line_items": [{
            "price": payment_option.stripe_price_id,
            "quantity": 1
        }],

        "mode": "subscription" if is_installment_plan else "payment",

        "customer_email": reservation.customer_email,

        "client_reference_id": str(reservation.id),

        "metadata": metadata,

        "success_url": (
            f"{frontend_url}/retiro/confirmacion"
            "?session_id={CHECKOUT_SESSION_ID}"
        ),

        "cancel_url": (
            f"{frontend_url}/retiro/room/"
            f"{reservation.retreat_room.slug}"
        ),

        "locale": reservation.language or "es",

        "allow_promotion_codes": True,
        "expires_at": int(datetime.now().timestamp()) + (35 * 60),

        
    }

    if is_installment_plan:

        checkout_params["subscription_data"] = {
            "metadata": metadata
        }

    else:

        checkout_params["payment_intent_data"] = {
            "metadata": metadata
        }

    return stripe.checkout.Session.create(
        **checkout_params,
        idempotency_key=f"retreat-checkout-{reservation.booking_reference}"
    )


@api.route('/retreats/reservations', methods=['POST'])
def create_retreat_reservation():

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Datos inválidos"}), 400

    def get_text(key):
        value = payload.get(key, "")
        return value.strip() if isinstance(value, str) else ""

    # -------------------------------------------------
    # 1. DATOS PERSONALES
    # -------------------------------------------------

    first_name = get_text("firstName")
    last_name = get_text("lastName")
    full_name = f"{first_name} {last_name}".strip()

    email = get_text("email").lower()
    confirm_email = get_text("confirmEmail").lower()

    phone = re.sub(r"[\s()-]", "", get_text("phone"))

    if not first_name or not last_name:
        return jsonify({
            "error": "Introduce tu nombre y apellidos"
        }), 400

    if len(full_name) > 120:
        return jsonify({
            "error": "El nombre es demasiado largo"
        }), 400

    if len(email) > 120 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        return jsonify({
            "error": "Introduce un email válido"
        }), 400

    if email != confirm_email:
        return jsonify({
            "error": "Los emails no coinciden"
        }), 400

    if not re.fullmatch(r"\+[1-9]\d{6,14}", phone):
        return jsonify({
            "error": "Introduce un teléfono válido con prefijo internacional"
        }), 400

    # -------------------------------------------------
    # 2. INFORMACIÓN ADICIONAL
    # -------------------------------------------------

    # -------------------------------------------------
    # 3. CONSENTIMIENTOS
    # -------------------------------------------------

    terms_accepted = payload.get("acceptTerms") is True
    marketing_consent = payload.get("marketingConsent") is True

    if not terms_accepted:
        return jsonify({
            "error": "Debes aceptar las condiciones de reserva"
        }), 400

    language = get_text("language") or "es"
    language = language.split("-")[0]

    if language not in ["es", "en"]:
        language = "es"

    # -------------------------------------------------
    # 4. VALIDAR RETIRO Y HABITACIÓN
    # -------------------------------------------------

    event_id = payload.get("eventId")
    room_id = payload.get("roomId")
    payment_option_id = payload.get("paymentOptionId")

    if not all(
        type(value) is int and value > 0
        for value in [event_id, room_id, payment_option_id]
    ):
        return jsonify({
            "error": "Selecciona un retiro, habitación y forma de pago"
        }), 400

    try:

        # Bloqueamos el evento durante la transacción
        # para evitar reservas simultáneas de la última plaza.

        event = Event.query.filter_by(
            id=event_id,
            event_type="retiro",
            is_active=True
        ).with_for_update().first()

        if not event:
            return jsonify({
                "error": "El retiro no está disponible"
            }), 404

        retreat = event.retreat_details

        if not retreat:
            return jsonify({
                "error": "El retiro no está configurado"
            }), 404

        room = RetreatRoom.query.filter_by(
            id=room_id,
            retreat_id=retreat.id,
            is_active=True
        ).with_for_update().first()

        if not room:
            return jsonify({
                "error": "La habitación no está disponible"
            }), 404

        payment_option = RetreatPaymentOption.query.filter_by(
            id=payment_option_id,
            room_id=room.id,
            is_active=True
        ).first()

        if not payment_option:
            return jsonify({
                "error": "La modalidad de pago no está disponible"
            }), 404

        if Config.RETREAT_CHECKOUT_ENABLED:

            if not payment_option.stripe_price_id:
                return jsonify({
                    "error": "La modalidad de pago todavía no está configurada"
                }), 503

            if (
                payment_option.installments > 1
                and os.getenv(
                    "RETREAT_INSTALLMENTS_ENABLED", "false"
                ).lower() != "true"
            ):
                return jsonify({
                    "error": "El pago fraccionado estará disponible próximamente"
                }), 503

        # -------------------------------------------------
        # 5. VALIDAR FECHA LÍMITE DE PAGO
        # -------------------------------------------------

        now = datetime.utcnow()

        payment_deadline = (
            event.date.date()
            - timedelta(days=RETREAT_PAYMENT_DEADLINE_DAYS)
        )

        last_payment_date = add_retreat_months(
            now.date(),
            (payment_option.installments - 1)
            * payment_option.interval_months
        )

        if last_payment_date > payment_deadline:
            return jsonify({
                "error": "Esta modalidad de pago ya no está disponible por la proximidad del retiro"
            }), 400

        # -------------------------------------------------
        # 6. COMPROBAR DISPONIBILIDAD
        # -------------------------------------------------

        active_reservations = Reservation.query.filter(
            Reservation.event_id == event.id,
            or_(
                Reservation.status == "confirmed",
                and_(
                    Reservation.status == "pending",
                    Reservation.expires_at > now
                )
            )
        )

        reserved_room_spots = active_reservations.filter(
            Reservation.retreat_room_id == room.id
        ).with_entities(
            func.coalesce(
                func.sum(Reservation.participants_count), 0
            )
        ).scalar()

        reserved_event_spots = active_reservations.with_entities(
            func.coalesce(
                func.sum(Reservation.participants_count), 0
            )
        ).scalar()

        if reserved_room_spots >= room.total_spots:

            print(
                f"ERROR 409: Habitación completa | "
                f"Plazas ocupadas: {reserved_room_spots}/{room.total_spots}",
                flush=True
            )

            return jsonify({
                "error": "Esta habitación está completa"
            }), 409

        if (
            event.max_participants is not None
            and reserved_event_spots >= event.max_participants
        ):

            print(
                f"ERROR 409: Retiro completo | "
                f"Plazas ocupadas: {reserved_event_spots}/{event.max_participants}",
                flush=True
            )

            return jsonify({
                "error": "El retiro está completo"
            }), 409

        # -------------------------------------------------
        # 7. EVITAR RESERVAS DUPLICADAS
        # -------------------------------------------------

        existing_reservation = active_reservations.filter(
            func.lower(Reservation.customer_email) == email
        ).first()

        if existing_reservation:

            print(
                f"ERROR 409: Reserva duplicada | "
                f"ID: {existing_reservation.id} | "
                f"Estado: {existing_reservation.status} | "
                f"Expiración: {existing_reservation.expires_at}",
                flush=True
            )

            return jsonify({
                "error": "Ya existe una reserva activa o pendiente con este email"
            }), 409

        # -------------------------------------------------
        # 8. CREAR RESERVA PENDIENTE
        # -------------------------------------------------

        reservation = Reservation(
            event_id=event.id,
            retreat_room_id=room.id,
            payment_option_id=payment_option.id,

            customer_name=full_name,
            customer_email=email,
            phone=phone,
            participants_count=1,

            total_amount=payment_option.total_price,
            amount_paid=0,
            currency=payment_option.currency,
            installments=payment_option.installments,

            payment_status="pending",
            status="pending",

            expires_at=now + timedelta(minutes=30),

            terms_accepted_at=now,
            terms_version=RETREAT_TERMS_VERSION,

            marketing_consent=marketing_consent,

            marketing_consent_at=(
                now if marketing_consent else None
            ),

            marketing_consent_version=(
                RETREAT_MARKETING_CONSENT_VERSION
                if marketing_consent else None
            ),

            language=language
        )

        db.session.add(reservation)
        db.session.flush()

        checkout_url = None

        # -------------------------------------------------
        # 9. CREAR SESIÓN DE STRIPE
        # -------------------------------------------------

        if Config.RETREAT_CHECKOUT_ENABLED:

            checkout_session = create_retreat_checkout_session(
                reservation,
                payment_option
            )

            reservation.stripe_checkout_session_id = (
                checkout_session.id
            )

            reservation.expires_at = datetime.utcfromtimestamp(
                checkout_session.expires_at
            )

            checkout_url = checkout_session.url

        browser_token = (
            create_retreat_browser_token(reservation)
            if checkout_url else None
        )

        response_data = {
            "browser_token": browser_token,
            "message": "Inscripción guardada correctamente",
            "reservation_id": reservation.id,
            "booking_reference": reservation.booking_reference,
            "status": reservation.status,
            "total_amount": reservation.total_amount,
            "currency": reservation.currency,
            "installments": reservation.installments,
            "expires_at": reservation.expires_at.isoformat() + "Z",
            "checkout_url": checkout_url
        }

        db.session.commit()

        # -------------------------------------------------
        # 10. RECUPERACIÓN DE CARRITOS ABANDONADOS
        # -------------------------------------------------

        if marketing_consent and checkout_url:

            sync_retreat_abandoned_to_mailerlite(
                email=email,
                first_name=first_name,
                last_name=last_name,
                language=language
            )

        response = jsonify(response_data)
        response.headers["Cache-Control"] = "no-store"
        return response, 201

    except Exception as e:
        db.session.rollback()

        print(
            "ERROR RETREAT RESERVATION:",
            type(e).__name__,
            str(e),
            flush=True
        )

        import traceback
        traceback.print_exc()

        return jsonify({
            "error": "No se pudo guardar la reserva"
        }), 500

def get_blog_path(language, slug):

    prefix = "/en/blog" if language == "en" else "/blog"

    return f"{prefix}/{slug}"

def serialize_blog_post(post, language, include_content=False):

    title = getattr(post, f"title_{language}")
    slug = getattr(post, f"slug_{language}")
    excerpt = getattr(post, f"excerpt_{language}")

    published_at = getattr(
        post,
        f"published_at_{language}"
    )

    alternate_language = "en" if language == "es" else "es"

    alternate_published = getattr(
        post,
        f"published_{alternate_language}"
    )

    alternate_slug = getattr(
        post,
        f"slug_{alternate_language}"
    )

    data = {
        "id": post.id,
        "language": language,

        "title": title,
        "slug": slug,
        "excerpt": excerpt,

        "author": post.author,
        "category": post.category,

        "image_url": post.image_url,
        "image_alt": getattr(
            post,
            f"image_alt_{language}"
        ) or title,

        "meta_title": getattr(
            post,
            f"meta_title_{language}"
        ) or title,

        "meta_description": getattr(
            post,
            f"meta_description_{language}"
        ) or excerpt,

        "published_at": (
            published_at.isoformat()
            if published_at else None
        ),

        "updated_at": (
            post.updated_at.isoformat()
            if post.updated_at else None
        ),

        "url_path": get_blog_path(language, slug),

        "alternate_language": alternate_language,

        "alternate_slug": (
            alternate_slug
            if alternate_published and alternate_slug
            else None
        ),

        "alternate_url_path": (
            get_blog_path(alternate_language, alternate_slug)
            if alternate_published and alternate_slug
            else None
        )
    }

    if include_content:
        data["content"] = getattr(
            post,
            f"content_{language}"
        )

    return data

@api.route("/blog/<language>", methods=["GET"])
def get_blog_posts(language):

    if language not in ["es", "en"]:

        return jsonify({
            "error": "Language not supported"
        }), 404

    published_column = getattr(
        BlogPost,
        f"published_{language}"
    )

    published_at_column = getattr(
        BlogPost,
        f"published_at_{language}"
    )

    slug_column = getattr(
        BlogPost,
        f"slug_{language}"
    )

    posts = BlogPost.query.filter(
        published_column.is_(True),
        slug_column.isnot(None)
    ).order_by(
        published_at_column.desc(),
        BlogPost.id.desc()
    ).all()

    return jsonify([
        serialize_blog_post(post, language)
        for post in posts
    ]), 200

@api.route("/blog/<language>/<slug>", methods=["GET"])
def get_blog_post(language, slug):

    if language not in ["es", "en"]:

        return jsonify({
            "error": "Language not supported"
        }), 404

    published_column = getattr(
        BlogPost,
        f"published_{language}"
    )

    slug_column = getattr(
        BlogPost,
        f"slug_{language}"
    )

    post = BlogPost.query.filter(
        published_column.is_(True),
        slug_column == slug
    ).first()

    if not post:

        return jsonify({
            "error": "Article not found"
        }), 404

    return jsonify(
        serialize_blog_post(
            post,
            language,
            include_content=True
        )
    ), 200


from api.free_resources import register_free_resource_routes

register_free_resource_routes(api)