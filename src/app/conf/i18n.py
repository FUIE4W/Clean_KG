# Internationalization
# https://docs.djangoproject.com/en/5.1/topics/i18n/

LANGUAGE_CODE = "ru-RU"
LOCALE_PATHS = ["locale"]
USE_L10N = True
USE_i18N = True

gettext = lambda s: s
LANGUAGES = (
    ("ru", gettext("Russian")),
    ("ky", gettext("Kyrgyz")),
    ("en", gettext("English")),
)

MODELTRANSLATION_DEFAULT_LANGUAGE = "ru"
MODELTRANSLATION_FALLBACK_LANGUAGES = ("ru", "ky", "en")
