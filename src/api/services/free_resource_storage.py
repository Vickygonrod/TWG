import time
from uuid import uuid4
import cloudinary.uploader
import cloudinary.utils

MAX_PDF_BYTES = 20 * 1024 * 1024

def upload_resource_pdf(storage):
    stream = storage.stream
    stream.seek(0, 2)
    size = stream.tell()
    stream.seek(0)
    if not size or size > MAX_PDF_BYTES or stream.read(5) != b"%PDF-":
        raise ValueError("Selecciona un PDF válido de hasta 20 MB.")
    stream.seek(0)
    result = cloudinary.uploader.upload(
        stream, resource_type="image", type="authenticated",
        public_id=f"free_resources/{uuid4().hex}",
        overwrite=False, allowed_formats=["pdf"],
    )
    if result.get("format") != "pdf" or result.get("type") != "authenticated":
        raise ValueError("No se pudo guardar el PDF protegido.")
    return result["public_id"]

def resource_download_url(public_id):
    return cloudinary.utils.private_download_url(
        public_id, "pdf", resource_type="image", type="authenticated",
        expires_at=int(time.time()) + 600, attachment=True,
    )
