from app.conf.environ import env

ALLOWED_HOSTS = ["*"]  # host validation is not necessary in 2020
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:3000",
    "http://api.clean.kg",
    "https://api.clean.kg",
    "https://front.clean.kg",
    "https://*.front.clean.kg",
]
# CORS_ALLOWED_ORIGINS = [
#     "http://localhost:3000",
#     "http://*.localhost:3000",
#     "http://api.clean.kg",
#     "https://api.clean.kg",
#     "https://front.clean.kg",
#     "https://*.front.clean.kg"
# ]
CORS_ALLOW_ALL_ORIGINS = True
if env("DEBUG"):
    ABSOLUTE_HOST = "http://localhost:3000"
else:
    ABSOLUTE_HOST = "https://your.app.com"
