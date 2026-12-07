import os
from dotenv import load_dotenv

load_dotenv() # Carga las variables de entorno

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY')
    STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET')
    FRONTEND_URL = os.getenv('FRONTEND_URL')
    BACKEND_URL = os.getenv('BACKEND_URL', 'http://127.0.0.1:5000')
    MAILERLITE_EVENT_GROUP_ID = os.getenv('MAILERLITE_EVENT_GROUP_ID')
    MAILERLITE_GROUP_YOGA_PORTRAIT = os.getenv("MAILERLITE_GROUP_YOGA_PORTRAIT")
    WAITING_LIST_GROUP_ID = os.getenv("WAITING_LIST_GROUP_ID")
    RETREAT_CHECKOUT_ENABLED = (os.getenv("RETREAT_CHECKOUT_ENABLED", "false").lower() == "true"
)
    MAILERLITE_DEFAULT_GROUP_ID = os.getenv("MAILERLITE_DEFAULT_GROUP_ID")
    MAILERLITE_GROUP_ES = os.getenv("MAILERLITE_GROUP_ES")
    MAILERLITE_GROUP_EN = os.getenv("MAILERLITE_GROUP_EN")

    MAILERLITE_RETREAT_GROUP_ID_ES = os.getenv("MAILERLITE_RETREAT_GROUP_ID_ES")
    MAILERLITE_RETREAT_GROUP_ID_EN = os.getenv("MAILERLITE_RETREAT_GROUP_ID_EN")
   

    STRIPE_PRICE_ID_ES = 'price_1UfPhLCdOcKHFOeVQUt8UprM'
    STRIPE_PRICE_ID_EN = 'price_1UfPiUCdOcKHFOeVyfWinkeT'


    PRODUCT_INFO = {
        'price_1UfPhLCdOcKHFOeVQUt8UprM': { # Usa el Price ID como clave
        'name': 'Juega a Crear Pack (Español)',
        'description': 'Pack de Ebooks en español',
        'file_path': 'files/Juega_a_Crear_Pack.zip' # Para la descarga
        },

        'price_1UfPiUCdOcKHFOeVyfWinkeT': { # Usa el Price ID como clave
        'name': 'Play and Create (English)',
        'description': 'eBook pack',
        'file_path': 'files/Play_and_Create_Pack.zip' # Para la descarga
        },
        }
    
