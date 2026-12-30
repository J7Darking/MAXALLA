from pathlib import Path
from django.core.exceptions import ValidationError

ALLOWED = {".pdf", ".docx", ".xlsx", ".jpg", ".jpeg", ".png"}


def validate_upload(file):
    if Path(file.name).suffix.lower() not in ALLOWED:
        raise ValidationError("Faqat PDF, Word, Excel yoki rasm yuklang.")
    if file.size > 5 * 1024 * 1024:
        raise ValidationError("Fayl 5 MB dan katta bo'lmasin.")
