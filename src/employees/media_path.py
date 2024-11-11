import uuid


def employee_avatar_upload_path(instance, filename: str) -> str:
    ext = filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return f"employees/avatar/{filename}"
