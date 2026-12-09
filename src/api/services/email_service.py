import os
import requests 
from mailersend import emails 
from dotenv import load_dotenv
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape, StrictUndefined
from html import escape
from urllib.parse import quote

load_dotenv()

# --- Obtener variables de entorno ---
MAILERSEND_API_KEY = os.getenv("MAILERSEND_API_KEY")
MAILERSEND_SENDER_EMAIL = os.getenv("MAILERSEND_SENDER_EMAIL")
MAILERSEND_SENDER_NAME = os.getenv("MAILERSEND_SENDER_NAME")
YOUR_RECEIVING_EMAIL = os.getenv("YOUR_RECEIVING_EMAIL")
MAILERSEND_TEMPLATE_DOWNLOAD_ES = os.getenv("MAILERSEND_TEMPLATE_DOWNLOAD_ES")
MAILERSEND_TEMPLATE_DOWNLOAD_EN = os.getenv("MAILERSEND_TEMPLATE_DOWNLOAD_EN")
MAILERLITE_API_KEY = os.getenv("MAILERLITE_API_KEY")
MAILERLITE_GROUP_ES = os.getenv("MAILERLITE_GROUP_ES")
MAILERLITE_GROUP_EN = os.getenv("MAILERLITE_GROUP_EN")
MAILERLITE_DEFAULT_GROUP_ID = os.getenv("MAILERLITE_DEFAULT_GROUP_ID")
MAILERLITE_EVENT_GROUP_ID = "163787617687569474" 
MAILERLITE_GROUP_YOGA_PORTRAIT = os.getenv("MAILERLITE_GROUP_YOGA_PORTRAIT")
MAILERLITE_GROUP_ES_IR = os.getenv("MAILERLITE_GROUP_ES_IR")    
MAILERLITE_GROUP_EN_IR = os.getenv("MAILERLITE_GROUP_EN_IR")

def send_admin_notification(subject, title, data):

    api_key = os.getenv("MAILERSEND_API_KEY")
    sender_email = os.getenv("MAILERSEND_SENDER_EMAIL")
    sender_name = os.getenv(
        "MAILERSEND_SENDER_NAME",
        "The Women's Ground"
    )
    recipient = os.getenv("YOUR_RECEIVING_EMAIL")

    if not all([api_key, sender_email, recipient]):
        print("ERROR: Configuración de notificaciones incompleta.")
        return False

    rows = ""

    for label, value in data.items():

        safe_label = escape(str(label))
        safe_value = escape(
            str(value if value is not None else "—")
        ).replace("\n", "<br>")

        rows += f"""
            <tr>
                <td style="padding:12px 0;
                           border-bottom:1px solid #eadde3;
                           color:#40333b;">
                    {safe_label}
                </td>

                <td align="right"
                    style="padding:12px 0 12px 15px;
                           border-bottom:1px solid #eadde3;
                           color:#790d3d;
                           font-weight:bold;">
                    {safe_value}
                </td>
            </tr>
        """

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="color-scheme" content="light">
        <meta name="supported-color-schemes" content="light">
    </head>

    <body bgcolor="#ffffff"
          style="background-color:#ffffff;
                 margin:0;padding:20px;
                 font-family:Arial,sans-serif;">

        <table role="presentation"
               width="100%"
               cellspacing="0"
               cellpadding="0">

            <tr>
                <td align="center">

                    <table role="presentation"
                           width="100%"
                           bgcolor="#fce5ed"
                           style="max-width:600px;
                                  background-color:#fce5ed;
                                  background-image:linear-gradient(
                                    #fce5ed,#fce5ed
                                  );
                                  border-radius:12px;">

                        <tr>
                            <td align="center"
                                style="padding:30px;">

                                <img
                                    src="https://res.cloudinary.com/dd7qiramb/image/upload/v1796307294/The_Women_s_Ground_6_tywnxg.png"
                                    width="160"
                                    alt="The Women's Ground"
                                />

                                <h1 style="color:#b10e58;
                                           font-family:Georgia;
                                           font-size:28px;">
                                    {escape(title)}
                                </h1>

                            </td>
                        </tr>

                        <tr>
                            <td bgcolor="#fff5f8"
                                style="padding:25px;
                                       background-color:#fff5f8;
                                       background-image:linear-gradient(
                                         #fff5f8,#fff5f8
                                       );">

                                <table width="100%"
                                       cellspacing="0"
                                       cellpadding="0">
                                    {rows}
                                </table>

                            </td>
                        </tr>

                        <tr>
                            <td align="center"
                                style="padding:25px;
                                       color:#b10e58;
                                       font-weight:bold;">

                                Play. Move. Create.

                            </td>
                        </tr>

                    </table>

                </td>
            </tr>

        </table>

    </body>
    </html>
    """

    try:

        response = requests.post(
            "https://api.mailersend.com/v1/email",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            json={
                "from": {
                    "email": sender_email,
                    "name": sender_name
                },
                "to": [
                    {"email": recipient}
                ],
                "subject": subject,
                "html": html_content,
                "settings": {
                    "track_clicks": False,
                    "track_opens": False,
                    "track_content": False
                }
            },
            timeout=15
        )

        if response.status_code == 202:
            print("Notificación al administrador aceptada.")
            return True

        print(
            "ERROR: MailerSend rechazó la notificación.",
            response.status_code
        )

        return False

    except Exception as e:

        print(
            "ERROR enviando notificación al administrador:",
            type(e).__name__
        )

        return False

# --- Funciones de envío de email al administrador ---

def send_admin_reservation_notification(data):

    return send_admin_notification(
        subject=f"Nueva reserva: {data.get('event_name')}",
        title="¡Tenemos una nueva reserva!",
        data={
            "Evento": data.get("event_name"),
            "Nombre": data.get("name"),
            "Email": data.get("email"),
            "Teléfono": data.get("phone"),
            "Participantes": data.get("participants_count")
        }
    )

def send_admin_info_request_notification(data):

    return send_admin_notification(
        subject=f"Nueva solicitud: {data.get('event_name')}",
        title="Nueva solicitud de información",
        data={
            "Evento": data.get("event_name"),
            "Nombre": data.get("name"),
            "Email": data.get("email"),
            "Teléfono": data.get("phone"),
            "Comentarios": data.get("comments")
        }
    )

# --- Funciones de contacto y MailerLite (tus funciones originales) ---

def send_contact_form_email(
    to_email,
    from_email,
    from_name,
    subject,
    template_data
):

    return send_admin_notification(
        subject=subject,
        title="¡Tenemos un nuevo mensaje!",
        data={
            "Nombre": (
                f"{template_data.get('first_name', '')} "
                f"{template_data.get('last_name', '')}"
            ),
            "Email": template_data.get("email"),
            "Mensaje": template_data.get("message"),
            "Idioma": template_data.get("language"),
            "Newsletter": (
                "Sí"
                if template_data.get("subscribe_to_newsletter")
                else "No"
            )
        }
    )

def send_ebook_download_email(to_email, download_link, language):
  
    mailersend_api_key = os.getenv("MAILERSEND_API_KEY")
    if not mailersend_api_key:
        print("ERROR: MAILERSEND_API_KEY no configurada. No se puede enviar el email de descarga.")
        return False
    
    template_id_es = os.getenv("MAILERSEND_TEMPLATE_DOWNLOAD_ES")
    template_id_en = os.getenv("MAILERSEND_TEMPLATE_DOWNLOAD_EN")
    
    template_id = template_id_es if language == 'es' else template_id_en
    
    if not template_id:
        print(f"ERROR: No se encontró la ID de la plantilla de Mailersend para el idioma {language}.")
        return False

    try:
        mailer = emails.NewEmail(mailersend_api_key)
        mail_body = {}

        mail_from = {
            "name": os.getenv("MAILERSEND_SENDER_NAME"),
            "email": os.getenv("MAILERSEND_SENDER_EMAIL"),
        }
        mailer.set_mail_from(mail_from, mail_body)
        
        recipients = [{"email": to_email}]
        mailer.set_mail_to(recipients, mail_body)

        mailer.set_template_id(template_id, mail_body)
        mailer.set_variables([{"email": to_email, "substitutions": [{"var": "download_link", "value": download_link}]}], mail_body)
        
        response = mailer.send(mail_body)
        
        print(f"DEBUG: Email de descarga enviado a {to_email}. Respuesta API: {response}")
        return True

    except Exception as e:
        print(f"ERROR al enviar email de descarga con MailerSend: {e}")
        return False

def add_subscriber_to_mailerlite(
    email, first_name, last_name, group_id=None
):
    api_key = os.getenv("MAILERLITE_API_KEY")

    if not api_key:
        print("ERROR: MAILERLITE_API_KEY no configurada.")
        return False

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    payload = {
        "email": email.strip().lower(),
        "fields": {
            "name": first_name,
            "last_name": last_name
        }
    }

    if group_id:
        payload["groups"] = [str(group_id)]

    try:
        response = requests.post(
            "https://connect.mailerlite.com/api/subscribers",
            headers=headers,
            json=payload,
            timeout=10
        )

        response.raise_for_status()

        print(
            f"[MAILERLITE] Contacto sincronizado. "
            f"Grupo: {group_id}. "
            f"Status: {response.status_code}",
            flush=True
        )

        return True

    except requests.exceptions.RequestException as e:

        status = (
            e.response.status_code
            if e.response is not None
            else "Sin respuesta"
        )

        print(
            f"[MAILERLITE] Error: {status}",
            flush=True
        )

        return False
        
def get_subscriber_id_by_email(email):
    mailerlite_api_key = os.getenv("MAILERLITE_API_KEY")
    if not mailerlite_api_key:
        return None

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {mailerlite_api_key}"
    }
    
    URL = f"https://connect.mailerlite.com/api/subscribers?filter[email]={email}"

    try:
        response = requests.get(URL, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        if data and 'data' in data and len(data['data']) > 0:
            subscriber_id = data['data'][0]['id']
            print(f"DEBUG: Subscriber ID for {email} found: {subscriber_id}")
            return subscriber_id
        else:
            print(f"DEBUG: No subscriber found with email: {email}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"ERROR al buscar suscriptor en MailerLite: {e}")
        return None
    except Exception as e:
        print(f"ERROR inesperado al buscar suscriptor: {e}")
        return None

def remove_subscriber_from_group(email, group_id):

    api_key = os.getenv("MAILERLITE_API_KEY")

    if not api_key or not group_id:
        return False

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    base_url = "https://connect.mailerlite.com/api"

    try:

        response = requests.get(
            f"{base_url}/subscribers/{quote(email, safe='')}",
            headers=headers,
            timeout=10
        )

        if response.status_code == 404:
            return True

        response.raise_for_status()

        subscriber_id = response.json()["data"]["id"]

        response = requests.delete(
            f"{base_url}/subscribers/{subscriber_id}/groups/{group_id}",
            headers=headers,
            timeout=10
        )

        if response.status_code in [200, 204, 404]:
            return True

        response.raise_for_status()

        return True

    except Exception as e:

        print(
            "ERROR eliminando contacto del grupo:",
            type(e).__name__
        )

        return False

def send_retreat_confirmation_email(to_email, template_data, language="es"):

    api_key = os.getenv("MAILERSEND_API_KEY")
    sender_email = os.getenv("MAILERSEND_SENDER_EMAIL")
    sender_name = os.getenv(
        "MAILERSEND_SENDER_NAME",
        "The Women's Ground"
    )

    if not api_key or not sender_email:
        print("ERROR: Configuración de MailerSend incompleta.")
        return False

    language = (language or "es").split("-")[0].lower()
    language = "en" if language == "en" else "es"

    try:

        # Localizar la carpeta de plantillas
        templates_dir = (
            Path(__file__).resolve().parent / "email_templates"
        )

        # Configurar Jinja2
        template_env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(["html", "xml"]),
            undefined=StrictUndefined
        )

        # Seleccionar la plantilla según el idioma
        template = template_env.get_template(
            f"retreat_confirmation_{language}.html"
        )

        # Sustituir las variables por los datos de la reserva
        html_content = template.render(**template_data)

        subject = (
            "¡Nos vamos de retiro! Tu plaza está confirmada"
            if language == "es"
            else "We're going on a retreat! Your spot is confirmed"
        )

        # Preparar el email
        payload = {
            "from": {
                "email": sender_email,
                "name": sender_name
            },
            "to": [
                {
                    "email": to_email
                }
            ],
            "subject": subject,
            "html": html_content,
            "settings": {
                "track_clicks": False,
                "track_opens": False,
                "track_content": False
            }
        }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        # Enviar mediante la API de MailerSend
        response = requests.post(
            "https://api.mailersend.com/v1/email",
            headers=headers,
            json=payload,
            timeout=15
        )

        if response.status_code == 202:
            print("Email de confirmación del retiro aceptado.")
            return True

        print(
            "ERROR: MailerSend rechazó el email. "
            f"Status: {response.status_code}"
        )

        print("Detalle del error:", response.text)

        return False

        return False

    except Exception as e:

        print(
            "ERROR al enviar confirmación del retiro:",
            type(e).__name__
        )
        print("Respuesta de MailerSend:", response.text)
        return False

def send_admin_retreat_notification(reservation):

    def money(amount):

        return (
            f"{(amount or 0) / 100:.2f} "
            f"{reservation.currency or 'EUR'}"
        )

    return send_admin_notification(
        subject=(
            "¡Nueva venta del retiro! - "
            f"{reservation.booking_reference}"
        ),
        title="¡Tenemos una nueva exploradora!",
        data={
            "Referencia": reservation.booking_reference,
            "Retiro": reservation.event.name,
            "Nombre": reservation.customer_name,
            "Email": reservation.customer_email,
            "Teléfono": reservation.phone,
            "Idioma": reservation.language,
            "Habitación": reservation.retreat_room.name,
            "Modalidad": reservation.payment_option.name,
            "Número de cuotas": reservation.installments,
            "Importe total": money(reservation.total_amount),
            "Importe abonado": money(reservation.amount_paid),
            "Importe pendiente": money(
                reservation.remaining_amount
            ),
            "Estado de reserva": reservation.status,
            "Estado de pago": reservation.payment_status
        }
    )