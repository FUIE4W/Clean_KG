from app.conf.environ import env

ALLOWED_HOSTS = ["*"]  # host validation is not necessary in 2020
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:3000",
    "http://api.v1.clean.kg",
    "https://api.v1.clean.kg",
    "https://clean.kg",
    "https://*.clean.kg",
]
# CORS_ALLOWED_ORIGINS = [
#     "http://localhost:3000",
#     "http://*.localhost:3000",
#     "http://api.v1.clean.kg",
#     "https://api.v1.clean.kg",
#     "https://clean.kg",
#     "https://*.clean.kg"
# ]
CORS_ALLOW_ALL_ORIGINS = True
if env("DEBUG"):
    ABSOLUTE_HOST = "http://localhost:3000"
else:
    ABSOLUTE_HOST = "https://your.app.com"
