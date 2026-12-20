import os
from flask_admin import Admin, AdminIndexView, expose
from sqlalchemy.orm import configure_mappers
from .models import db, User, Order, Subscriber, Admins, Contact, EventParticipant, Event, InformationRequest, Reservation, RetreatDetails, Photo, RetreatRoom, RetreatPaymentOption, ReservationPayment, BlogPost, FreeResource, FreeResourceDownload
from flask_admin.contrib.sqla import ModelView
from flask_wtf import FlaskForm 
from wtforms import FloatField, StringField, SelectField, IntegerField, DecimalField, BooleanField, TextAreaField, FileField
from wtforms_sqlalchemy.fields import QuerySelectField
from flask_login import current_user
from flask import abort, redirect, url_for, send_from_directory
from api.config import Config
from decimal import Decimal
from wtforms.validators import InputRequired, NumberRange
import re
from api.services.free_resource_storage import upload_resource_pdf
import unicodedata
from datetime import datetime
from pathlib import Path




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

def generate_blog_slug(title):

    title = unicodedata.normalize("NFKD", title)
    title = title.encode("ascii", "ignore").decode("ascii")
    title = title.lower().strip()

    slug = re.sub(r"[^a-z0-9]+", "-", title)

    return slug.strip("-")[:255].rstrip("-")

class BlogPostView(SecureModelView):


    extra_css = [
        '/admin/blog_posts/editor-assets/css/font-awesome.min.css',
        '/admin/blog_posts/editor-assets/easymde.min.css'
    ]

    extra_js = [
        '/admin/blog_posts/editor-assets/purify.min.js',
        '/admin/blog_posts/editor-assets/easymde.min.js',
        '/admin/blog_posts/editor-assets/blog-editor.js'
    ]

    @expose('/editor-assets/<path:filename>')
    def editor_assets(self, filename):

        editor_directory = (
            Path(__file__).resolve().parent / 'blog_editor'
        )

        return send_from_directory(
            str(editor_directory),
            filename
        )

    can_create = True
    can_edit = True
    can_delete = False
    can_view_details = True

    column_list = [
        'title_es',
        'title_en',
        'category',
        'published_es',
        'published_en',
        'created_at',
        'updated_at'
    ]

    column_searchable_list = [
        'title_es',
        'title_en',
        'slug_es',
        'slug_en'
    ]

    column_filters = [
        'category',
        'published_es',
        'published_en',
        'created_at'
    ]

    column_default_sort = ('created_at', True)

    form_columns = [

        # Información general
        'author',
        'category',
        'image_url',

        # Español
        'title_es',
        'excerpt_es',
        'content_es',
        'image_alt_es',
        'meta_title_es',
        'meta_description_es',
        'published_es',

        # Inglés
        'title_en',
        'excerpt_en',
        'content_en',
        'image_alt_en',
        'meta_title_en',
        'meta_description_en',
        'published_en'
    ]

    column_labels = {
        'author': 'Autora',
        'category': 'Categoría',
        'image_url': 'Imagen principal',

        'title_es': '🇪🇸 Título en español',
        'slug_es': 'Slug español',
        'excerpt_es': 'Resumen en español',
        'content_es': 'Artículo en español',
        'image_alt_es': 'Descripción de imagen en español',
        'meta_title_es': 'Título SEO en español',
        'meta_description_es': 'Meta descripción en español',
        'published_es': 'Publicado en español',
        'published_at_es': 'Fecha de publicación ES',

        'title_en': '🇬🇧 Título en inglés',
        'slug_en': 'Slug inglés',
        'excerpt_en': 'Resumen en inglés',
        'content_en': 'Artículo en inglés',
        'image_alt_en': 'Descripción de imagen en inglés',
        'meta_title_en': 'Título SEO en inglés',
        'meta_description_en': 'Meta descripción en inglés',
        'published_en': 'Publicado en inglés',
        'published_at_en': 'Fecha de publicación EN',

        'created_at': 'Fecha de creación',
        'updated_at': 'Última actualización'
    }

    form_choices = {
        'category': [
            ('creativity', 'Creatividad'),
            ('creative_wellbeing', 'Bienestar creativo'),
            ('creative_habits', 'Hábitos creativos'),
            ('journaling', 'Journaling'),
            ('play_movement', 'Juego y movimiento'),
            ('art_expression', 'Arte y expresión'),
            ('retreats', 'Retiros y experiencias')
        ]
    }

    form_widget_args = {
        'excerpt_es': {'rows': 4},
        'excerpt_en': {'rows': 4},
        'content_es': {'rows': 25},
        'content_en': {'rows': 25},
        'meta_description_es': {'rows': 3},
        'meta_description_en': {'rows': 3}
    }

    column_descriptions = {

        'image_url': 'URL de la imagen principal en Cloudinary.',

        'excerpt_es': 'Resumen que aparecerá en la tarjeta del artículo.',
        'excerpt_en': 'Resumen que aparecerá en la tarjeta del artículo.',

        'meta_title_es': 'Idealmente entre 50 y 60 caracteres.',
        'meta_title_en': 'Idealmente entre 50 y 60 caracteres.',

        'meta_description_es': 'Idealmente entre 140 y 160 caracteres.',
        'meta_description_en': 'Idealmente entre 140 y 160 caracteres.',

        'image_alt_es': 'Describe brevemente lo que aparece en la imagen.',
        'image_alt_en': 'Describe brevemente lo que aparece en la imagen.',

        'published_es': 'Marca esta opción cuando quieras publicar la versión en español.',
        'published_en': 'Marca esta opción cuando quieras publicar la versión en inglés.'
    }

    def on_model_change(self, form, model, is_created):

        for language in ['es', 'en']:

            title = getattr(model, f'title_{language}') or ''
            content = getattr(model, f'content_{language}') or ''
            published = getattr(model, f'published_{language}')
            published_at = getattr(model, f'published_at_{language}')
            slug = getattr(model, f'slug_{language}')

            title = title.strip()

            setattr(model, f'title_{language}', title or None)

            # Validar contenido antes de publicar
            if published and (not title or not content.strip()):
                raise ValueError(
                    f"Completa el título y el contenido en {language.upper()} antes de publicar."
                )

            # Generar slug mientras el artículo sea nuevo
            # o no se haya publicado anteriormente
            if not published_at or not slug:

                new_slug = None

                if title:

                    new_slug = generate_blog_slug(title)

                    if not new_slug:
                        raise ValueError(
                            f"No se pudo generar el slug en {language.upper()}."
                        )

                    slug_column = getattr(
                        BlogPost,
                        f'slug_{language}'
                    )

                    with db.session.no_autoflush:

                        query = BlogPost.query.filter(
                            slug_column == new_slug
                        )

                        if model.id is not None:

                            query = query.filter(
                                BlogPost.id != model.id
                            )

                        existing_post = query.first()

                    if existing_post:
                        raise ValueError(
                            f"El slug '{new_slug}' ya existe en {language.upper()}."
                        )

                setattr(
                    model,
                    f'slug_{language}',
                    new_slug
                )

            # Guardar fecha de primera publicación
            if published and not published_at:

                setattr(
                    model,
                    f'published_at_{language}',
                    datetime.utcnow()
                )

        model.updated_at = datetime.utcnow()

# Añadir después de SecureModelView.
class FreeResourceView(SecureModelView):
    can_delete = False  # Despublicar conserva las métricas.
    column_list = ["title", "title_en", "category", "is_published", "priority_order"]
    column_searchable_list = ["title", "title_en", "slug", "slug_en"]
    column_filters = ["category", "is_published"]
    column_default_sort = ("priority_order", False)
    form_columns = [
        "title", "slug", "description", "image_url", "pdf_es",
        "title_en", "slug_en", "description_en", "image_url_en", "pdf_en",
        "category", "seo_title", "seo_description",
        "seo_title_en", "seo_description_en", "is_published", "priority_order",
    ]
    form_extra_fields = {
        "pdf_es": FileField("PDF en español"),
        "pdf_en": FileField("PDF en inglés"),
    }
    column_labels = {
        "title": "Título ES", "slug": "Slug ES", "description": "Descripción ES",
        "image_url": "Portada ES (URL)", "title_en": "Título EN",
        "slug_en": "Slug EN", "description_en": "Descripción EN",
        "image_url_en": "Portada EN (URL)", "category": "Categoría",
        "is_published": "Publicado", "priority_order": "Orden",
    }
    form_choices = {"category": [
        ("guide", "Guía"), ("workbook", "Cuaderno"),
        ("exercise", "Ejercicio"), ("template", "Plantilla"),
        ("challenge", "Reto"), ("ebook", "Ebook"), ("other", "Otro"),
    ]}

    def on_model_change(self, form, model, is_created):
        for field in ("slug", "slug_en"):
            value = (getattr(model, field) or "").strip().lower()
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
                raise ValueError("Los slugs solo pueden contener letras sin tilde, números y guiones.")
            setattr(model, field, value)
        for field, attr in (("pdf_es", "file_path"), ("pdf_en", "file_path_en")):
            upload = getattr(form, field).data
            if upload and getattr(upload, "filename", ""):
                setattr(model, attr, upload_resource_pdf(upload))
        if model.is_published and not (model.file_path and model.file_path_en):
            raise ValueError("Sube ambos PDFs antes de publicar.")
        model.file_format = "PDF"

class FreeResourceDownloadView(SecureModelView):
    can_create = False
    can_edit = False
    can_delete = False
    column_list = ["resource", "email", "language", "newsletter_consent", "mailerlite_synced", "created_at"]
    column_filters = ["language", "newsletter_consent", "mailerlite_synced"]
    column_searchable_list = ["email"]
    column_default_sort = ("created_at", True)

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
    # BLOG

    admin.add_view(BlogPostView(
        BlogPost,
        db.session,
        name='Artículos',
        category='Blog',
        endpoint='blog_posts'
    ))

    
    admin.add_view(FreeResourceView(FreeResource, db.session, name="Recursos gratuitos"))
    admin.add_view(FreeResourceDownloadView(FreeResourceDownload, db.session, name="Solicitudes de recursos"))