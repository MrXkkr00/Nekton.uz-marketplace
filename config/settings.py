import os
from pathlib import Path

import dj_database_url

from .env import load_env

BASE_DIR = Path(__file__).resolve().parent.parent
# .env is read by every entry point (manage.py, Passenger); real environment variables win.
load_env(os.environ.get("ENV_FILE", BASE_DIR / ".env"))


def env_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(int(default))).lower() in ("1", "true", "yes")


DEBUG = env_bool("DEBUG", False)
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or ("dev-insecure-key-change-me" if DEBUG else "")
if not SECRET_KEY:
    from django.core.exceptions import ImproperlyConfigured

    raise ImproperlyConfigured("Set DJANGO_SECRET_KEY when DEBUG=0")
ALLOWED_HOSTS = [h for h in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1,testserver").split(",") if h]
CSRF_TRUSTED_ORIGINS = [o for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "https://nekton.uz,https://www.nekton.uz").split(",") if o]

INSTALLED_APPS = [
    "unfold",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "core",
    "catalog",
    "importer",
    "customers",
    "orders",
    "pages",
    "cart",
    "tgbot",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "core.middleware.TelegramFrameMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.i18n",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

if os.environ.get("DATABASE_URL", "").startswith("mysql"):
    # Pure-Python MySQL driver: nothing to compile on shared hosting.
    import pymysql

    pymysql.install_as_MySQLdb()

DATABASES = {
    "default": dj_database_url.config(
        default=os.environ.get("DATABASE_URL", f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
        conn_max_age=60,
    )
}
if DATABASES["default"]["ENGINE"] == "django.db.backends.mysql":
    DATABASES["default"].setdefault("OPTIONS", {}).update({"charset": "utf8mb4", "init_command": "SET sql_mode='STRICT_TRANS_TABLES'"})
elif DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    # ahost cPanel runs PostgreSQL 13; Django 5.2 officially needs 14+ but works on 13.
    from django.db.backends.postgresql.features import DatabaseFeatures

    DatabaseFeatures.minimum_database_version = (13,)

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

LANGUAGE_CODE = "uz"
LANGUAGES = [("uz", "O'zbekcha"), ("ru", "Русский"), ("en", "English")]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
# Hashed file names (app.3f9c1a.css): a new deploy changes the URL, so Cloudflare and browsers
# can never serve an old CSS/JS file after an update.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.environ.get("MEDIA_ROOT", BASE_DIR / "media"))

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 90

CATALOG_SEED_ON_MIGRATE = env_bool("CATALOG_SEED_ON_MIGRATE", True)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_BOT_USERNAME = os.environ.get("TELEGRAM_BOT_USERNAME", "")
TELEGRAM_GROUP_ID = os.environ.get("TELEGRAM_GROUP_ID", "")
TELEGRAM_WEBHOOK_SECRET = os.environ.get("TELEGRAM_WEBHOOK_SECRET", "")
# Public https address of the site: Mini App buttons, webhook, admin links in Telegram messages.
SITE_URL = os.environ.get("SITE_URL", "https://nekton.uz").rstrip("/")
# Serve uploaded photos through Django (simple on cPanel; no public_html symlink needed).
SERVE_MEDIA = env_bool("SERVE_MEDIA", True)

if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    # Telegram Mini App opens the site inside an iframe-like webview on web clients
    SESSION_COOKIE_SAMESITE = "None"
    CSRF_COOKIE_SAMESITE = "None"

LOG_FILE = os.environ.get("LOG_FILE", "")
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
if LOG_FILE:
    try:
        Path(LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    LOGGING["handlers"]["file"] = {"class": "logging.handlers.RotatingFileHandler", "filename": LOG_FILE,
                                   "maxBytes": 2_000_000, "backupCount": 3, "encoding": "utf-8"}
    LOGGING["root"]["handlers"] = ["file"]

from django.urls import reverse_lazy  # noqa: E402


def _staff(request):
    return request.user.is_staff


def _superuser(request):
    return request.user.is_superuser


UNFOLD = {
    "SITE_TITLE": "Nekton.uz admin",
    "SITE_HEADER": "Nekton.uz",
    "SITE_SUBHEADER": "Boshqaruv paneli",
    "SITE_SYMBOL": "pets",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "BORDER_RADIUS": "8px",
    "DASHBOARD_CALLBACK": "core.admin_ui.dashboard_callback",
    # Brand teal (#0E4D64) as the primary colour instead of Unfold's default purple.
    "COLORS": {
        "primary": {
            "50": "#ecf8fb", "100": "#cfeef5", "200": "#a3dfec", "300": "#67c7dc", "400": "#2ea7c3",
            "500": "#178aa7", "600": "#126f88", "700": "#0e5a70", "800": "#0e4d64", "900": "#0c3f52",
            "950": "#062836",
        },
    },
    "SITE_DROPDOWN": [
        {"icon": "download", "title": "Mahsulotlar Excel (uz)", "link": "/admin/export/uz/"},
        {"icon": "download", "title": "Mahsulotlar Excel (ru)", "link": "/admin/export/ru/"},
        {"icon": "download", "title": "Mahsulotlar Excel (en)", "link": "/admin/export/en/"},
        {"icon": "open_in_new", "title": "Saytni ochish", "link": "/"},
    ],
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Asosiy",
                "items": [
                    {"title": "Bosh panel", "icon": "dashboard", "link": reverse_lazy("admin:index"), "permission": _staff},
                    {"title": "Statistika", "icon": "monitoring", "link": reverse_lazy("admin_stats"), "permission": _staff},
                ],
            },
            {
                "title": "Savdo",
                "separator": True,
                "items": [
                    {"title": "Buyurtmalar", "icon": "shopping_cart", "link": reverse_lazy("admin:orders_order_changelist"),
                     "badge": "core.admin_ui.new_orders_badge", "permission": _staff},
                    {"title": "Promokodlar", "icon": "sell", "link": reverse_lazy("admin:orders_promocode_changelist"),
                     "permission": _staff},
                ],
            },
            {
                "title": "Katalog",
                "separator": True,
                "items": [
                    {"title": "Mahsulotlar", "icon": "inventory_2", "link": reverse_lazy("admin:catalog_product_changelist"),
                     "permission": _staff},
                    {"title": "Guruhlar", "icon": "category", "link": reverse_lazy("admin:catalog_category_changelist"),
                     "permission": _staff},
                ],
            },
            {
                "title": "Mijozlar",
                "separator": True,
                "items": [
                    {"title": "Mijozlar", "icon": "group", "link": reverse_lazy("admin:customers_customer_changelist"),
                     "permission": _staff},
                ],
            },
            {
                "title": "Telegram bot",
                "separator": True,
                "items": [
                    {"title": "Reklama xabarlari", "icon": "campaign", "link": reverse_lazy("admin:tgbot_broadcast_changelist"),
                     "permission": _staff},
                ],
            },
            {
                "title": "Sozlamalar",
                "separator": True,
                "collapsible": True,
                "items": [
                    {"title": "Sayt sozlamalari", "icon": "tune", "link": reverse_lazy("admin:pages_sitesettings_changelist"),
                     "permission": _staff},
                    {"title": "Adminlar", "icon": "admin_panel_settings", "link": reverse_lazy("admin:auth_user_changelist"),
                     "permission": _superuser},
                    {"title": "Huquq guruhlari", "icon": "shield_person", "link": reverse_lazy("admin:auth_group_changelist"),
                     "permission": _superuser},
                ],
            },
        ],
    },
}
