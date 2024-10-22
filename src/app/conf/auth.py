import base64

from app.conf.environ import env
from app.settings import SECRET_KEY

AUTH_USER_MODEL = "users.User"

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.BCryptPasswordHasher",
]

HOTP_KEY = base64.b32encode(SECRET_KEY.encode("utf-8"))
ACTIVATION_CODE_LENGTH = env("OTP_LENGTH", default=6)
ACTIVATION_CODE_ENABLED = env("ACTIVATION_CODE_ENABLED", default=False)
ACTIVATION_CODE_VALIDITY_PERIOD = env("ACTIVATION_CODE_VALIDITY_PERIOD", default=600)
ACTIVATION_CODE_REPEAT_TIMEOUT = env("ACTIVATION_CODE_REPEAT_TIMEOUT", default=500000)
