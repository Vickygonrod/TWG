import os
import re
from flask import request, jsonify, current_app
from sqlalchemy import func
from api.models import db, FreeResource, FreeResourceDownload, Subscriber
from api.services.email_service import add_subscriber_to_mailerlite
from api.services.free_resource_storage import resource_download_url

def register_free_resource_routes(api):
    def language():
        return "en" if request.args.get("language", "es").lower().startswith("en") else "es"

    @api.get("/free-resources")
    def list_free_resources():
        rows = FreeResource.query.filter_by(is_published=True).order_by(
            FreeResource.priority_order, FreeResource.id
        ).all()
        return jsonify([row.serialize(language()) for row in rows])

    @api.get("/free-resources/<string:slug>")
    def get_free_resource(slug):
        lang = language()
        field = FreeResource.slug_en if lang == "en" else FreeResource.slug
        resource = FreeResource.query.filter(field == slug, FreeResource.is_published.is_(True)).first()
        if resource is None:
            return jsonify(error="resource_not_found"), 404
        return jsonify(resource.serialize(lang))

    @api.post("/free-resources/<int:resource_id>/download")
    def download_free_resource(resource_id):
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="invalid_form"), 400
        def string(key):
            value = data.get(key)
            return value.strip() if isinstance(value, str) else ""
        email = string("email").lower()
        first, last = string("firstName"), string("lastName")
        lang = string("language").lower().split("-")[0]
        if (lang not in ("es", "en") or not first or not last
                or len(first) > 120 or len(last) > 120 or len(email) > 120
                or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email)):
            return jsonify(error="invalid_form"), 400
        if data.get("privacyConsent") is not True:
            return jsonify(error="privacy_required"), 400
        opt_in = data.get("newsletterConsent") is True
        resource = db.session.get(FreeResource, resource_id)
        if not resource or not resource.is_published:
            return jsonify(error="resource_not_found"), 404
        pdf = resource.file_path_en if lang == "en" else resource.file_path
        if not pdf:
            return jsonify(error="resource_not_found"), 404
        try:
            url = resource_download_url(pdf)
            record = FreeResourceDownload(resource_id=resource.id, email=email,
                                          language=lang, newsletter_consent=opt_in)
            db.session.add(record)
            if opt_in:
                subscriber = Subscriber.query.filter(func.lower(Subscriber.email) == email).first()
                if not subscriber:
                    subscriber = Subscriber(email=email)
                    db.session.add(subscriber)
                subscriber.first_name, subscriber.last_name = first, last
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Error preparing resource download")
            return jsonify(error="download_failed"), 500
        # Fallo de marketing no bloquea la descarga solicitada.
        if opt_in:
            try:
                group = os.getenv(f"MAILERLITE_FREE_RESOURCES_GROUP_{lang.upper()}")
                if group and add_subscriber_to_mailerlite(
                    email=email, first_name=first, last_name=last, group_id=group
                ):
                    record.mailerlite_synced = True
                    db.session.commit()
                else:
                    current_app.logger.warning("Free resource MailerLite sync failed")
            except Exception:
                db.session.rollback()
                current_app.logger.exception("Free resource MailerLite sync failed")
        response = jsonify(download_url=url)
        response.headers["Cache-Control"] = "no-store"
        return response
