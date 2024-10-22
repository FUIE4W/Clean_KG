from app.conf.environ import env

NIKITA_URL = env("NIKITA_URL", default="http://smspro.nikita.kg/api/message")
NIKITA_LOGIN = env("NIKITA_LOGIN", default="")
NIKITA_PASSWORD = env("NIKITA_PASSWORD", default="")
NIKITA_SENDER = env("NIKITA_SENDER", default="clean.kg")
