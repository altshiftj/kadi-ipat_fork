from celery.schedules import crontab

class BaseConfig():
    # Assets
    CLOSURE_EXTRA_ARGS = [
        '--language_in', 'ECMASCRIPT6',
        '--language_out', 'ECMASCRIPT6',
        '--compilation_level', 'SIMPLE_OPTIMIZATIONS',
    ]

    # Celery
    BROKER_TRANSPORT_OPTIONS = {
        'max_retries': 3,
        'interval_start': 0,
        'interval_step': 0.2,
        'interval_max': 0.5,
    }

    CELERY_REDIRECT_STDOUTS = False
    CELERY_TIMEZONE = 'Europe/Berlin'

    CELERYBEAT_SCHEDULE = {
        'clean-files-periodically': {
            'task': 'kadi.records.clean_files',
            'schedule': crontab(minute='*/30'),
        },
    }

    CELERY_ANNOTATIONS = {
        'kadi.records.create_archive': {
            'soft_time_limit': 12 * 60 * 60,
        },
        'kadi.records.merge_chunks': {
            'soft_time_limit': 12 * 60 * 60,
        },
    }

    # Login
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_REFRESH_EACH_REQUEST = True
    REMEMBER_COOKIE_DURATION = 7 * 24 * 60 * 60

    # SQLAlchemy
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # WTForms
    WTF_CSRF_TIME_LIMIT = None

    # Kadi
    AUTH_PROVIDER_TYPES = {
        'local': {
            'provider': 'kadi.modules.accounts.providers.local.LocalProvider',
            'model': 'kadi.modules.accounts.models.LocalIdentity',
        },
        'ldap': {
            'provider': 'kadi.modules.accounts.providers.ldap.LDAPProvider',
            'model': 'kadi.modules.accounts.models.LDAPIdentity',
        },
        'shib': {
            'provider': 'kadi.modules.accounts.providers.shib.ShibProvider',
            'model': 'kadi.modules.accounts.models.ShibIdentity',
        }
    }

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

    MAX_FILESIZE = 1 * 1000 * 1000 * 1000 # 1 GB
    MAX_CHUNKSIZE = 10 * 1000 * 1000 # 10 MB
    MAX_RECORDSIZE = None # Unlimited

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
        'inactive': 12 * 60 * 60,
        'uploading': 12 * 60 * 60,
        'temporary': CELERY_ANNOTATIONS
            ['kadi.records.create_archive']['soft_time_limit'] + 12 * 60 * 60,
        'processing': CELERY_ANNOTATIONS
            ['kadi.records.merge_chunks']['soft_time_limit'] + 12 * 60 * 60,
    }

    RESULTS_PER_PAGE = 10

    SMTP_HOST = None
    SMTP_PORT = None
    SMTP_USERNAME = None
    SMTP_PASSWORD = None
    SMTP_USE_TLS = False
    SMTP_TIMEOUT = 30

    MAIL_FROM_DEFAULT = None
    MAIL_ADMINS = None

class ProductionConfig(BaseConfig):
    # Flask
    USE_X_SENDFILE = True

    # Login
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = None

class DevelopmentConfig(BaseConfig):
    # Celery
    BROKER_URL = 'amqp://kadi:kadi@localhost:5672/kadi'
    CELERY_RESULT_BACKEND = 'rpc://'

    # Flask
    SECRET_KEY = 's3cr3t'

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = 'postgresql://kadi:kadi@localhost:5432/kadi'

    # Kadi
    AUTH_PROVIDERS = [
        {
            'type': 'local',
            'allow_registration': True,
        }
    ]

    SMTP_HOST = 'localhost'
    SMTP_PORT = 8025

    MAIL_FROM_DEFAULT = 'no-reply@localhost'

class TestingConfig(BaseConfig):
    # Flask
    SECRET_KEY = 's3cr3t'
    TESTING = True

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = \
        'postgresql://kadi_test:kadi_test@localhost:5432/kadi_test'

configs = {
    'production': ProductionConfig,
    'development': DevelopmentConfig,
    'testing': TestingConfig,
}
