
import os
from flask_admin import Admin, AdminIndexView, expose
from sqlalchemy.orm import configure_mappers
from .models import db, User, Order, Subscriber, Admins, Contact, EventParticipant, Event, InformationRequest, Reservation, RetreatDetails, Photo, RetreatRoom, RetreatPaymentOption, ReservationPayment
from flask_admin.contrib.sqla import ModelView
from flask_wtf import FlaskForm
from wtforms import FloatField, StringField, SelectField, IntegerField, DecimalField, BooleanField, TextAreaField
from wtforms_sqlalchemy.fields import QuerySelectField
from flask_login import current_user
from flask import abort, redirect, url_for
from api.config import Config
from decimal import Decimal
from wtforms.validators import InputRequired, NumberRange



class SecureAdminIndexView(AdminIndexView):
    @expose("/")
    def index(self):
        if not self.is_accessible():
            return self.inaccessible_callback("index")
        
        self._template = 'admin/index.html'
        return super().index()

    def is_accessible(self):
        return (
            current_user.is_authenticated
            and isinstance(current_user._get_current_object(), Admins)
            and current_user.is_active
        )

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('admin_login_page'))


class SecureModelView(ModelView):
    form_base_class = FlaskForm

    can_delete = True
    can_export = True
    export_types = ['csv']

    def is_accessible(self):
        return (
            current_user.is_authenticated
            and isinstance(current_user._get_current_object(), Admins)
            and current_user.is_active
        )

    def inaccessible_callback(self, name, **kwargs):
        abort(403)

class SecureUserView(SecureModelView):
    # Nunca mostrar el hash de contraseña
    column_exclude_list = ['_password']
    column_export_exclude_list = ['_password']
    form_excluded_columns = ['_password']

    # Evitar que se editen contraseñas desde Flask-Admin
    # hasta implementar un formulario específico.
    can_create = False

class ReadOnlyView(SecureModelView):
    can_create = False
    can_edit = False


class ReadStatusView(SecureModelView):
    can_create = False
    form_columns = ['is_read']


class EventView(SecureModelView):
    form_excluded_columns = [
        'participants',
        'reservations',
        'information_requests',
        'retreat_details',
        'photos'
    ]

    column_labels = {
        'name': 'Nombre (ES)',
        'name_en': 'Nombre (EN)',
        'short_description': 'Descripción corta (ES)',
        'short_description_en': 'Descripción corta (EN)',
        'long_description': 'Descripción larga (ES)',
        'long_description_en': 'Descripción larga (EN)',
        'location': 'Ubicación (ES)',
        'location_en': 'Ubicación (EN)'
    }

class RetreatDetailsView(SecureModelView):

    column_list = [
        'event',
        'house_name',
        'duration_days',
        'nights',
        'end_date'
    ]

    form_columns = [
        'event',
        'end_date',
        'duration_days',
        'nights',
        'house_name',
        'house_description',
        'house_address'
    ]

    column_labels = {
        'event': 'Evento',
        'end_date': 'Fecha de finalización',
        'duration_days': 'Duración en días',
        'nights': 'Número de noches',
        'house_name': 'Nombre del alojamiento',
        'house_description': 'Descripción del alojamiento',
        'house_address': 'Dirección del alojamiento'
    }

    form_extra_fields = {
        'event': QuerySelectField(
            'Evento',
            query_factory=lambda: db.session.query(Event).all(),
            get_label='name',
            allow_blank=False
        )
    }

    def on_model_change(self, form, model, is_created):
        model.event = form.event.data

class RetreatRoomView(SecureModelView):

    column_list = [
        'retreat',
        'name',
        'slug',
        'capacity',
        'room_count',
        'total_spots',
        'is_active',
        'priority_order'
    ]

    column_searchable_list = [
        'name',
        'slug'
    ]

    column_filters = [
        'is_active',
        'capacity',
        'private_bathroom'
    ]

    column_default_sort = ('priority_order', False)

    form_columns = [
        'retreat',
        'slug',
        'name',
        'name_en',
        'subtitle',
        'subtitle_en',
        'description',
        'description_en',
        'capacity',
        'room_count',
        'bed_type',
        'bed_type_en',
        'private_bathroom',
        'image_url',
        'second_image_url',
        'third_image_url',
        'is_active',
        'priority_order'
    ]

    column_labels = {
        'retreat': 'Retiro',
        'slug': 'Identificador URL',
        'name': 'Nombre (ES)',
        'name_en': 'Nombre (EN)',
        'subtitle': 'Subtítulo (ES)',
        'subtitle_en': 'Subtítulo (EN)',
        'description': 'Descripción (ES)',
        'description_en': 'Descripción (EN)',
        'capacity': 'Personas por habitación',
        'room_count': 'Número de habitaciones',
        'total_spots': 'Plazas totales',
        'bed_type': 'Tipo de cama (ES)',
        'bed_type_en': 'Tipo de cama (EN)',
        'private_bathroom': 'Baño privado',
        'image_url': 'Foto principal',
        'second_image_url': 'Segunda foto',
        'third_image_url': 'Tercera foto',
        'is_active': 'Visible',
        'priority_order': 'Orden'
    }

    form_choices = {
        'slug': [
            ('private', 'Habitación privada'),
            ('double', 'Habitación doble'),
            ('shared', 'Habitación compartida')
        ]
    }

    form_extra_fields = {
        'retreat': QuerySelectField(
            'Retiro',
            query_factory=lambda: db.session.query(
                RetreatDetails
            ).all(),
            get_label=lambda retreat: retreat.event.name,
            allow_blank=False
        )
    }


class RetreatPaymentOptionView(SecureModelView):

    column_list = [
        'room',
        'name',
        'installments',
        'total_price',
        'currency',
        'is_active'
    ]

    column_filters = [
        'room',
        'installments',
        'is_active'
    ]

    form_columns = [
        'room',
        'name',
        'name_en',
        'installments',
        'price_euros',
        'currency',
        'interval_months',
        'stripe_price_id',
        'checkout_url',
        'is_active'
    ]

    column_labels = {
        'room': 'Habitación',
        'name': 'Modalidad de pago (ES)',
        'name_en': 'Modalidad de pago (EN)',
        'installments': 'Número de cuotas',
        'total_price': 'Precio total',
        'currency': 'Moneda',
        'interval_months': 'Meses entre cuotas',
        'stripe_price_id': 'Stripe Price ID',
        'checkout_url': 'Enlace de pago',
        'is_active': 'Activo'
    }

    column_formatters = {
        'total_price': lambda v, c, m, p: (
            f'{m.total_price / 100:.2f} {m.currency}'
        )
    }

    form_extra_fields = {

        'price_euros': DecimalField(
            'Precio total en euros',
            places=2,
            validators=[
                InputRequired(),
                NumberRange(min=Decimal('0.01'))
            ]
        ),

        'installments': SelectField(
            'Número de cuotas',
            choices=[
                (1, 'Pago único'),
                (2, 'Dos cuotas'),
                (3, 'Tres cuotas')
            ],
            coerce=int
        ),

        'room': QuerySelectField(
            'Habitación',
            query_factory=lambda: db.session.query(
                RetreatRoom
            ).all(),
            get_label=lambda room: (
                f'{room.retreat.event.name} - {room.name}'
            ),
            allow_blank=False
        )
    }

    def on_form_prefill(self, form, id):
        model = self.get_one(id)

        form.price_euros.data = (
            Decimal(model.total_price) / Decimal(100)
        )

    def on_model_change(self, form, model, is_created):

        model.total_price = int(
            (form.price_euros.data * 100).quantize(
                Decimal('1')
            )
        )

class ReservationView(ReadOnlyView):

    can_create = False
    can_edit = False
    can_delete = True
    can_export = False

    action_disallowed_list = []

    can_view_details = True

    def on_model_delete(self, model):
        for payment in list(model.payments):
            db.session.delete(payment)

    # -------------------------------------------------
    # LISTADO GENERAL
    # -------------------------------------------------

    column_list = [
        'id',
        'customer_name',
        'customer_email',
        'event',
        'retreat_room',
        'participants_count',
        'total_amount',
        'amount_paid',
        'remaining_amount',
        'installments',
        'payment_status',
        'status',
        'created_at',
        "welcome_completed_at",
        'confirmation_email_sent_at',
        'booking_reference'
    ]

    # -------------------------------------------------
    # VISTA DETALLADA
    # -------------------------------------------------

    column_details_list = [

        # Datos personales
        'id',
        'customer_name',
        'customer_email',
        'phone',
        'language',

        # Información de la reserva
        'event',
        'retreat_room',
        'payment_option',
        'participants_count',
        'status',
        'created_at',
        'expires_at',
        'confirmed_at',
        'confirmation_email_sent_at',
        'booking_reference'

        # Información de pago
        'total_amount',
        'amount_paid',
        'remaining_amount',
        'currency',
        'installments',
        'payment_status',

        # Experiencia creativa
        'how_did_you_hear',
        'artistic_expression',
        'why_interested',
        'comments',

        # Consentimientos
        'subscribe_to_newsletter',
        'consent_for_image',
        'health_consent_at',
        'health_consent_version',
        'terms_accepted_at',
        'terms_version',

        # Referencias de Stripe
        'stripe_checkout_session_id',
        'stripe_customer_id',
        'stripe_subscription_id'
    ]

    # -------------------------------------------------
    # BÚSQUEDA Y FILTROS
    # -------------------------------------------------

    column_searchable_list = [
        'customer_name',
        'customer_email',
        'booking_reference'
    ]

    column_filters = [
        'event',
        'retreat_room',
        'payment_status',
        'status',
        'installments',
        'created_at'
    ]

    column_default_sort = ('created_at', True)

    # -------------------------------------------------
    # ETIQUETAS
    # -------------------------------------------------

    column_labels = {
        'id': 'ID de reserva',

        # Datos personales
        'customer_name': 'Nombre y apellidos',
        'customer_email': 'Email',
        'phone': 'Teléfono',
        'language': 'Idioma',

        # Reserva
        'booking_reference': 'Referencia de reserva',
        'event': 'Evento',
        'retreat_room': 'Habitación',
        'payment_option': 'Modalidad de pago',
        'participants_count': 'Participantes',
        'status': 'Estado de la reserva',
        'created_at': 'Fecha de reserva',
        'expires_at': 'Expiración del bloqueo de plaza',
        'confirmed_at': 'Fecha de confirmación',
        'confirmation_email_sent_at': 'Email de confirmación',

        # Pagos
        'total_amount': 'Importe total',
        'amount_paid': 'Importe pagado',
        'remaining_amount': 'Importe pendiente',
        'currency': 'Moneda',
        'installments': 'Número de cuotas',
        'payment_status': 'Estado del pago',

        # Experiencia creativa
        'how_did_you_hear': '¿Cómo nos conoció?',
        'artistic_expression': 'Expresiones artísticas',
        'why_interested': 'Motivación para participar',
        'comments': 'Preferencias alimentarias, salud y comentarios',
        "welcome_completed_at": "Formulario de bienvenida",

        # Consentimientos
        'subscribe_to_newsletter': 'Suscripción a newsletter',
        'consent_for_image': 'Consentimiento de imagen',
        'health_consent_at': 'Fecha de consentimiento de salud',
        'health_consent_version': 'Versión del consentimiento de salud',
        'terms_accepted_at': 'Fecha de aceptación de condiciones',
        'terms_version': 'Versión de las condiciones',

        # Stripe
        'stripe_checkout_session_id': 'Stripe Checkout Session',
        'stripe_customer_id': 'Stripe Customer ID',
        'stripe_subscription_id': 'Stripe Subscription ID'
    }

    # -------------------------------------------------
    # FORMATO DE IMPORTES
    # -------------------------------------------------

    column_formatters = {
        field: (
            lambda v, c, m, p, field=field:
            f'{getattr(m, field) / 100:.2f} {m.currency or "EUR"}'
            if getattr(m, field) is not None
            else '—'
        )
        for field in [
            'total_amount',
            'amount_paid',
            'remaining_amount'
        ]
    }

    column_formatters.update({
        'event': lambda v, c, m, p: (
            m.event.name if m.event else '—'
        ),
        'retreat_room': lambda v, c, m, p: (
            m.retreat_room.name if m.retreat_room else '—'
        ),
        'payment_option': lambda v, c, m, p: (
            m.payment_option.name if m.payment_option else '—'
        ),
        'welcome_completed_at': lambda v, c, m, p: (
            '✓ Completado' if m.welcome_completed_at else 'Pendiente'
        ),
        'confirmation_email_sent_at': lambda v, c, m, p: (
        '✓ Enviado' if m.confirmation_email_sent_at else 'Pendiente'
        )
    })

    column_formatters_detail = column_formatters.copy()

    column_formatters_detail.update({
        'welcome_completed_at': lambda v, c, m, p: (
            m.welcome_completed_at.strftime('%d/%m/%Y %H:%M')
            if m.welcome_completed_at
            else 'Pendiente'
        )
    })

    column_formatters_detail['confirmation_email_sent_at'] = (
    lambda v, c, m, p: (
        m.confirmation_email_sent_at.strftime('%d/%m/%Y %H:%M')
        if m.confirmation_email_sent_at
        else 'Pendiente de envío'
    )
    )

class ReservationPaymentView(ReadOnlyView):

    column_list = [
        'reservation',
        'installment_number',
        'amount',
        'currency',
        'status',
        'due_date',
        'paid_at'
    ]

    column_filters = [
        'status',
        'installment_number',
        'due_date',
        'paid_at'
    ]

    column_default_sort = ('due_date', False)

    column_labels = {
        'reservation': 'Reserva',
        'installment_number': 'Número de cuota',
        'amount': 'Importe',
        'currency': 'Moneda',
        'status': 'Estado',
        'due_date': 'Fecha de vencimiento',
        'paid_at': 'Fecha de pago'
    }

    column_formatters = {
        'amount': lambda v, c, m, p: (
            f'{m.amount / 100:.2f} {m.currency}'
        )
    }

class PhotoView(SecureModelView):
    form_columns = [
        'url',
        'event'
    ]

    form_extra_fields = {
        'event': QuerySelectField(
            'Evento',
            query_factory=lambda: db.session.query(Event).all(),
            get_label='name',
            allow_blank=False
        )
    }

    def on_model_change(self, form, model, is_created):
        model.event = form.event.data


def setup_admin(app):

    configure_mappers()

    app.config['FLASK_ADMIN_SWATCH'] = 'cerulean'

    admin = Admin(
        app,
        name='The Womens Ground Admin Panel',
        template_mode='bootstrap3',
        index_view=SecureAdminIndexView()
    )

    # USUARIOS

    admin.add_view(SecureUserView(
        User, db.session,
        name='Usuarios',
        category='Comunidad'
    ))

    admin.add_view(ReadOnlyView(
        Subscriber, db.session,
        name='Suscriptores',
        category='Comunidad'
    ))

    # COMUNICACIONES

    admin.add_view(ReadStatusView(
        Contact, db.session,
        name='Mensajes',
        category='Comunicaciones'
    ))

    admin.add_view(ReadStatusView(
        InformationRequest, db.session,
        name='Solicitudes de información',
        category='Comunicaciones'
    ))

    # EVENTOS

    admin.add_view(EventView(
        Event, db.session,
        name='Eventos',
        category='Eventos'
    ))

    admin.add_view(ReadStatusView(
        EventParticipant, db.session,
        name='Participantes',
        category='Eventos'
    ))

    admin.add_view(PhotoView(
        Photo, db.session,
        name='Fotografías',
        category='Eventos'
    ))

    # RETIROS

    admin.add_view(RetreatDetailsView(
        RetreatDetails, db.session,
        name='Detalles del retiro',
        category='Retiros'
    ))

    admin.add_view(RetreatRoomView(
        RetreatRoom, db.session,
        name='Habitaciones',
        category='Retiros'
    ))

    admin.add_view(RetreatPaymentOptionView(
        RetreatPaymentOption, db.session,
        name='Modalidades de pago',
        category='Retiros'
    ))

    # RESERVAS Y PAGOS

    admin.add_view(ReservationView(
        Reservation, db.session,
        name='Reservas',
        category='Ventas'
    ))

    admin.add_view(ReservationPaymentView(
        ReservationPayment, db.session,
        name='Cuotas',
        category='Ventas'
    ))

    admin.add_view(ReadOnlyView(
        Order, db.session,
        name='Pedidos',
        category='Ventas'
    ))

    
    