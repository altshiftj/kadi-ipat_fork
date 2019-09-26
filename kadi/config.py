import socket

from celery.schedules import crontab

import kadi.lib.constants as const


class BaseConfig:
    # Assets
    CLEANCSS_EXTRA_ARGS = ['--skip-rebase']

    # Celery
    BROKER_TRANSPORT_OPTIONS = {
        'max_retries': 3,
        'interval_start': 0,
        'interval_step': 0.2,
        'interval_max': 0.5,
    }

    CELERY_ANNOTATIONS = {
        'kadi.records.merge_chunks': {
            'soft_time_limit': const.ONE_HOUR,
        },
        'kadi.records.package_files': {
            'soft_time_limit': const.ONE_HOUR,
        },
        'kadi.plugins.run_calculation': {
            'soft_time_limit': const.ONE_DAY,
        },
    }

    CELERY_REDIRECT_STDOUTS = False

    CELERY_RESULT_BACKEND = 'rpc://'

    CELERY_TIMEZONE = 'Europe/Berlin'

    CELERYBEAT_SCHEDULE = {
        'clean-files-periodically': {
            'task': 'kadi.records.clean_files',
            'schedule': crontab(minute='*/30'),
        },
    }

    # Login
    REMEMBER_COOKIE_DURATION = const.ONE_WEEK

    REMEMBER_COOKIE_HTTPONLY = True

    REMEMBER_COOKIE_REFRESH_EACH_REQUEST = True

    # PluginEngine
    PLUGINENGINE_NAMESPACE = 'kadi.plugins'

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = None

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # WTForms
    WTF_CSRF_TIME_LIMIT = None

    # Kadi
    API_VERSIONS = ['1.0']

    AUTH_PROVIDER_TYPES = {
        'local': {
            'provider': 'kadi.modules.accounts.providers.LocalProvider',
            'identity': 'kadi.modules.accounts.models.LocalIdentity',
        },
        'ldap': {
            'provider': 'kadi.modules.accounts.providers.LDAPProvider',
            'identity': 'kadi.modules.accounts.models.LDAPIdentity',
        },
        'shib': {
            'provider': 'kadi.modules.accounts.providers.ShibProvider',
            'identity': 'kadi.modules.accounts.models.ShibIdentity',
        }
    }

    FILE_CHUNKSIZE = 10 * const.ONE_MB

    FILES_MAX_AGE = {
        'inactive': const.ONE_DAY,
        'uploading': const.ONE_DAY,
        'temporary': const.ONE_DAY,
        'record_deleted': const.ONE_WEEK,
    }

    IMAGE_MIMETYPES = ['image/jpeg', 'image/png']

    MAIL_ADMINS = []

    MAIL_LOG_ERRORS = False

    MAIL_NO_REPLY = 'no-reply@' + socket.getfqdn()

    MAX_FILESIZE = const.ONE_GB

    MAX_IMAGESIZE = 10 * const.ONE_MB

    MAX_RECORDSIZE = None

    MAX_USER_STORAGE = 10 * const.ONE_GB

    PREVIEW_MIMETYPES = {
        'image': ['image/jpeg', 'image/png'],
        'archive': ['application/zip', 'application/gzip', 'application/x-tar',
                    'application/x-bzip2'],
        'pdf': ['application/pdf'],
    }

    SMTP_HOST = None

    SMTP_PASSWORD = None

    SMTP_PORT = None

    SMTP_TIMEOUT = 60

    SMTP_USE_TLS = False

    SMTP_USERNAME = None

    SYSTEM_ROLES = {
        'admin': {
            'record': ['create', 'read', 'update', 'link', 'permissions',
                       'delete'],
            'collection': ['create', 'read', 'update', 'link', 'permissions',
                           'delete'],
            'group': ['create', 'read', 'update', 'link', 'members', 'delete'],
            'user': ['read'],
        },
        'member': {
            'record': ['create'],
            'collection': ['create'],
            'group': ['create'],
            'user': ['read'],
        },
        'guest': {},
    }


class ProductionConfig(BaseConfig):
    # Flask
    USE_X_SENDFILE = True

    # Login
    REMEMBER_COOKIE_SECURE = True

    SESSION_COOKIE_SECURE = True


class DevelopmentConfig(BaseConfig):
    # Celery
    BROKER_URL = 'amqp://kadi:kadi@localhost:5672/kadi'

    # Flask
    SECRET_KEY = 's3cr3t'

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = 'postgresql://kadi:kadi@localhost:5432/kadi'

    # Kadi
    AUTH_PROVIDERS = [{'type': 'local', 'allow_registration': True}]

    SMTP_HOST = 'localhost'

    SMTP_PORT = 8025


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
