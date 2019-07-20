from celery.schedules import crontab

class BaseConfig():
    # Assets
    CLOSURE_EXTRA_ARGS = [
        '--language_in', 'ECMASCRIPT6',
        '--language_out', 'ECMASCRIPT6',
        '--compilation_level', 'SIMPLE_OPTIMIZATIONS',
    ]

    # Celery
    BROKER_URL = None
    BROKER_TRANSPORT_OPTIONS = {
        'max_retries': 3,
        'interval_start': 0,
        'interval_step': 0.2,
        'interval_max': 0.5,
    }

    CELERY_RESULT_BACKEND = None
    CELERY_REDIRECT_STDOUTS = False
    CELERY_TIMEZONE = 'Europe/Berlin'

    CELERYBEAT_SCHEDULE = {
        'clean-files-periodically': {
            'task': 'kadi.records.clean_files',
            'schedule': crontab(minute='*/30'),
        },
    }

    # CSRF
    WTF_CSRF_CHECK_DEFAULT = True

    # Elasticsearch
    ELASTICSEARCH_HOSTS = None

    # Flask
    SERVER_NAME = None
    SECRET_KEY = None
    MAX_CONTENT_LENGTH = None # Default: max(MAX_CHUNKSIZE, MAX_IMAGESIZE)
    USE_X_SENDFILE = False
    TESTING = False

    # Login
    REMEMBER_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_SECURE = False

    # Migrate
    MIGRATIONS_DIR = None # Default: <root_path>/migrations

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = None
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # WTForms
    WTF_CSRF_TIME_LIMIT = None

    # Kadi
    AUTH_PROVIDER_TYPES = {
        'local': 'kadi.modules.users.models.LocalIdentity',
        'ldap': 'kadi.modules.users.models.LDAPIdentity',
        'shib': 'kadi.modules.users.models.ShibIdentity',
    }
    AUTH_PROVIDERS = []

    SYSTEM_ROLES = {
        'admin': {
            'group': ['create', 'read', 'update', 'delete', 'members', 'link'],
            'user': ['read'],
            'collection': ['create', 'read', 'update', 'delete', 'permissions',
                           'link'],
            'record': ['create', 'read', 'update', 'delete', 'permissions',
                       'link',],
        },
        'member': {
            'group': ['create'],
            'user': ['read'],
            'collection': ['create'],
            'record': ['create'],
        },
        'guest': {},
    }

    STORAGE_PATH = None # Default: <instance_path>/storage
    MAX_FILESIZE = 1 * 1000 * 1000 * 1000 # 1 GB
    MAX_CHUNKSIZE = 10 * 1000 * 1000 # 10 MB
    MAX_RECORDSIZE = None # Unlimited

    IMAGE_PATH = None # Default: <instance_path>/images
    MAX_IMAGESIZE = 10 * 1000 * 1000 # 10 MB
    IMAGE_MIMETYPES = ['image/jpeg', 'image/png']

    PREVIEW_MIMETYPES = {
        'image': ['image/jpeg', 'image/png'],
        'archive': [
            'application/zip', 'application/gzip', 'application/x-tar',
            'application/x-bzip2',
        ]
    }

    FILES_MAX_AGE = {
        'inactive': 12 * 60,
        'uploading': 12 * 60,
        'temporary': 24 * 60,
    }

    RESULTS_PER_PAGE = 10

    SMTP_HOST = None
    SMTP_PORT = None
    SMTP_USERNAME = None
    SMTP_PASSWORD = None
    SMTP_USE_TLS = False
    SMTP_TIMEOUT = 30

    MAIL_FROM_DEFAULT = None
    MAIL_ADMINS = []

class ProductionConfig(BaseConfig):
    # Flask
    USE_X_SENDFILE = True

    # Login
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True

class DevelopmentConfig(BaseConfig):
    # Celery
    BROKER_URL = 'amqp://kadi:kadi@localhost:5672/kadi'
    CELERY_RESULT_BACKEND = 'rpc://'

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = 'postgresql://kadi:kadi@localhost/kadi'

    # Elasticsearch
    ELASTICSEARCH_HOSTS = 'http://localhost:9200'

    # Flask
    SECRET_KEY = 's3cr3t'

    # Kadi
    AUTH_PROVIDERS = [
        {
            'type': 'local',
            'title': 'Login with credentials',
            'allow_registration': True,
            'email_confirmation_required': False,
            'default_system_role': 'member',
        }
    ]

    SMTP_HOST = 'localhost'
    SMTP_PORT = 8025

    MAIL_FROM_DEFAULT = 'no-reply@localhost'

class TestingConfig(BaseConfig):
    # CSRF
    WTF_CSRF_CHECK_DEFAULT = False

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = \
        'postgresql://kadi_test:kadi_test@localhost/kadi_test'

    # Flask
    SECRET_KEY = 's3cr3t'
    TESTING = True

configs = {
    'production': ProductionConfig,
    'development': DevelopmentConfig,
    'testing': TestingConfig,
}
