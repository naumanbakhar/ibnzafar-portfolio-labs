import os
from urllib.parse import urlparse, unquote
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.getenv('DJANGO_DEBUG','1') == '1'
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY') or ('local-development-only-ibnzafar-do-not-use-in-production' if DEBUG else '')
if not SECRET_KEY: raise RuntimeError('Set DJANGO_SECRET_KEY for production.')
ALLOWED_HOSTS = os.getenv('DJANGO_ALLOWED_HOSTS','localhost,127.0.0.1').split(',')
CSRF_TRUSTED_ORIGINS = [v for v in os.getenv('DJANGO_CSRF_ORIGINS','').split(',') if v]
INSTALLED_APPS = ['django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','rest_framework','labs']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='config.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION='config.wsgi.application'
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
if os.getenv('DB_HOST'):
    DATABASES={'default':{'ENGINE':'django.db.backends.postgresql','HOST':os.environ['DB_HOST'],'PORT':os.getenv('DB_PORT','5432'),'NAME':os.getenv('DB_NAME','ibnzafar'),'USER':os.getenv('DB_USER','ibnzafar'),'PASSWORD':os.environ['DB_PASSWORD']}}
AUTH_PASSWORD_VALIDATORS=[{'NAME':'django.contrib.auth.password_validation.'+x} for x in ['UserAttributeSimilarityValidator','MinimumLengthValidator','CommonPasswordValidator','NumericPasswordValidator']]
LANGUAGE_CODE='en-us'
TIME_ZONE='Asia/Karachi'
USE_I18N=True
USE_TZ=True
STATIC_URL='/static/'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
REST_FRAMEWORK={'DEFAULT_AUTHENTICATION_CLASSES':['rest_framework.authentication.SessionAuthentication'],'DEFAULT_PERMISSION_CLASSES':['rest_framework.permissions.IsAuthenticated'],'DEFAULT_RENDERER_CLASSES':['rest_framework.renderers.JSONRenderer'],'DEFAULT_THROTTLE_CLASSES':['rest_framework.throttling.UserRateThrottle'],'DEFAULT_THROTTLE_RATES':{'user':'300/min'}}
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SECURE=not DEBUG
CSRF_COOKIE_SECURE=not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_REFERRER_POLICY='same-origin'
X_FRAME_OPTIONS='DENY'
SECURE_SSL_REDIRECT=not DEBUG
if not DEBUG and os.getenv('TRUST_HTTPS_PROXY')=='1': SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')

# Render's external hostname and reverse-proxy TLS.
RENDER_HOST = os.getenv('RENDER_EXTERNAL_HOSTNAME')
if RENDER_HOST:
    ALLOWED_HOSTS = [RENDER_HOST, 'localhost', '127.0.0.1']
    CSRF_TRUSTED_ORIGINS = ['https://' + RENDER_HOST]
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_HSTS_SECONDS = 3600
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    if DEBUG:
        raise RuntimeError('Disable debug before deploying to Render.')
if os.getenv('DATABASE_URL'):
    db = urlparse(os.environ['DATABASE_URL'])
    if db.scheme not in ('postgres', 'postgresql') or not db.hostname:
        raise RuntimeError('A PostgreSQL DATABASE_URL is required.')
    DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql',
        'NAME': unquote(db.path.lstrip('/')), 'USER': unquote(db.username or ''),
        'PASSWORD': unquote(db.password or ''), 'HOST': db.hostname,
        'PORT': db.port or 5432, 'CONN_MAX_AGE': 60}}
PREVIEW_PASSWORD = os.getenv('PREVIEW_PASSWORD', '')
PREVIEW_USERNAME = os.getenv('PREVIEW_USERNAME', 'ibnzafar')
if RENDER_HOST and (len(PREVIEW_PASSWORD) < 24 or not os.getenv('DATABASE_URL')):
    raise RuntimeError('Private preview requires a strong password and PostgreSQL.')
if PREVIEW_PASSWORD:
    MIDDLEWARE.insert(1, 'config.preview.PrivatePreviewMiddleware')
