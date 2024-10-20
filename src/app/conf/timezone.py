from app.conf.environ import env

USE_TZ = env("USE_TZ", default=False)
TIME_ZONE = env("TIME_ZONE", default="Asia/Bishkek")
