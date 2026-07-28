"""
Django settings for portfolio project — production ready.
"""

from pathlib import Path
import os
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Core security settings (all driven by environment variables) ---

SECRET_KEY = os.environ.get(
    'SECRET_KEY',
    'django-insecure-CHANGE-ME-local-dev-only'
)

# DEBUG is OFF by default. Set DEBUG=True in your local .env only.
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

# Comma separated list, e.g. "myapi.onrender.com,www.mydomain.com"
# Default to localhost for local development and the current Render hostname for deployment.
ALLOWED_HOSTS = [
    h.strip() for h in os.environ.get(
        'ALLOWED_HOSTS',
        'localhost,127.0.0.1,my-portfolio-backend-1-cchu.onrender.com'
    ).split(',') if h.strip()
]
# Render always knows its own external hostname — trust it automatically.
RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

# Add common local addresses explicitly for convenience.
ALLOWED_HOSTS += ['localhost', '127.0.0.1', '0.0.0.0', '[::1]']
ALLOWED_HOSTS = list(dict.fromkeys(ALLOWED_HOSTS))


# --- Applications ---

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'cloudinary_storage',
    'django.contrib.staticfiles',
    'cloudinary',
    'rest_framework',
    'corsheaders',
    'myportfolio',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'portfolio.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'portfolio.wsgi.application'


# --- Database ---
# Uses DATABASE_URL if provided, otherwise falls back to local sqlite for
# development on your own machine.
#
# Works with any Postgres URL — Render's own Postgres, Neon, Supabase, etc.
# For Neon specifically: use the *pooled* connection string from your Neon
# dashboard (the one with "-pooler" in the hostname) as DATABASE_URL — Neon
# recommends it for apps like Django that don't do their own connection
# pooling. Neon's connection string already includes `sslmode=require`.

DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=int(os.environ.get('DB_CONN_MAX_AGE', 0)),
        ssl_require=os.environ.get('DATABASE_SSL_REQUIRE', 'False') == 'True',
    )
}


# --- Password validation ---

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# --- Internationalization ---

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# --- Static & media files ---

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# --- Media files (project images uploaded via the admin) ---
# Render's own disk is ephemeral — anything saved there is wiped on the next
# deploy/restart. Cloudinary stores uploads externally so they persist.
#
# Set these three env vars (from your Cloudinary dashboard) to enable it:
#   CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET
# If they're not set (e.g. running locally without a Cloudinary account),
# Django falls back to saving media on the local disk as before.

CLOUDINARY_STORAGE = {
    'CLOUD_NAME': os.environ.get('CLOUDINARY_CLOUD_NAME'),
    'API_KEY': os.environ.get('CLOUDINARY_API_KEY'),
    'API_SECRET': os.environ.get('CLOUDINARY_API_SECRET'),
}

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

if CLOUDINARY_STORAGE['CLOUD_NAME']:
    DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# --- CORS / CSRF ---
# In production, only allow your actual frontend domain(s). Set this via
# the CORS_ALLOWED_ORIGINS env var, comma separated, e.g.:
#   CORS_ALLOWED_ORIGINS=https://your-frontend.onrender.com
_cors_env = os.environ.get('CORS_ALLOWED_ORIGINS', '')
CORS_ALLOWED_ORIGINS = [o.strip() for o in _cors_env.split(',') if o.strip()]

# Handy for local dev before you set the env var.
if DEBUG and not CORS_ALLOWED_ORIGINS:
    CORS_ALLOW_ALL_ORIGINS = True

CSRF_TRUSTED_ORIGINS = [o.strip() for o in _cors_env.split(',') if o.strip()]
if RENDER_EXTERNAL_HOSTNAME:
    CSRF_TRUSTED_ORIGINS.append(f'https://{RENDER_EXTERNAL_HOSTNAME}')

render_host = 'my-portfolio-backend-1-cchu.onrender.com'
if render_host not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append(f'https://{render_host}')


# --- Security hardening (only meaningfully active when DEBUG=False) ---

if not DEBUG:
    ssl_redirect = os.environ.get('SECURE_SSL_REDIRECT', 'False') == 'True'
    SECURE_SSL_REDIRECT = ssl_redirect
    SESSION_COOKIE_SECURE = ssl_redirect
    CSRF_COOKIE_SECURE = ssl_redirect
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
