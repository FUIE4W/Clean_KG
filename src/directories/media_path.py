import uuid


def category_icon_upload_path(instance, filename: str) -> str:
    ext = filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return f"categories/icons/{filename}"
