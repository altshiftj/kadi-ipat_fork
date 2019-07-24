import logging
import os
from collections import OrderedDict
from logging.handlers import SMTPHandler

from flask import abort, Flask
from flask.logging import default_handler

from .config import configs
from kadi.lib.util import import_class

def create_app(flask_env=None, config_file=None):
    app = Flask(__name__)

    if flask_env is None:
        flask_env = os.environ.get('FLASK_ENV', 'production')

    _load_config(app, flask_env, config_file)
    _init_extensions(app)
    _init_celery(app)
    _register_blueprints(app)
    _setup_jinja(app)
    _setup_logging(app)

    if not app.debug and not app.testing:
        # For uncaught exceptions abort with a generic HTTP 500 status code.
        app.register_error_handler(Exception, lambda _: abort(500))

    return app

def _set_default_config_value(app, key=None, value=None):
    if not app.config.get(key, None):
        app.config[key] = value

def _load_config(app, flask_env, config_file):
    app.config.from_object(configs[flask_env])

    if config_file:
        app.config.from_pyfile(config_file)
    if os.environ.get('KADI_CONFIG_FILE'):
        app.config.from_envvar('KADI_CONFIG_FILE')

    providers = OrderedDict()
    provider_types = app.config['AUTH_PROVIDER_TYPES']

    # Besides checking if the provider is valid, this makes it more
    # convenient to work with the provider configuration later on.
    for provider in app.config['AUTH_PROVIDERS']:
        provider_type = provider['type']
        if provider_type in provider_types:
            provider['class'] = import_class(provider_types[provider_type])
            providers[provider['type']] = provider

    app.config['AUTH_PROVIDERS'] = providers

    # The default configuration values below either need the current app
    # instance or are set depending on other configuration values.
    _set_default_config_value(
        app,
        key='STORAGE_PATH',
        value=os.path.join(app.instance_path, 'storage'),
    )
    _set_default_config_value(
        app,
        key='IMAGE_PATH',
        value=os.path.join(app.instance_path, 'images'),
    )
    _set_default_config_value(
        app,
        key='MIGRATIONS_DIR',
        value=os.path.join(app.root_path, 'migrations'),
    )

    # Allow for the maximum content length to be at least the maximum file/chunk
    # size plus some additional padding (1 MB).
    max_content_length = max(
        app.config['MAX_CHUNKSIZE'], app.config['MAX_IMAGESIZE']) + 1000 * 1000
    _set_default_config_value(
        app,
        key='MAX_CONTENT_LENGTH',
        value=max_content_length,
    )

def _init_extensions(app):
    from kadi.ext.assets import assets, register_bundles
    from kadi.ext.csrf import csrf
    from kadi.ext.db import db
    from kadi.ext.elasticsearch import es
    from kadi.ext.login import login
    from kadi.ext.migrate import migrate
    from kadi.ext.moment import moment

    assets.init_app(app)
    register_bundles(app, assets)

    csrf.init_app(app)
    db.init_app(app)
    es.init_app(app)
    login.init_app(app)
    migrate.init_app(app, db, directory=app.config['MIGRATIONS_DIR'])
    moment.init_app(app)

def _init_celery(app):
    from kadi.ext.celery import celery

    celery.conf.update(app.config)

    from kadi.modules.notifications.tasks import send_mail_task
    from kadi.modules.records.tasks import (
        clean_files_task,
        create_archive_task,
        merge_chunks_task,
    )

    celery.tasks.register(send_mail_task)
    celery.tasks.register(clean_files_task)
    celery.tasks.register(create_archive_task)
    celery.tasks.register(merge_chunks_task)

def _register_blueprints(app):
    from kadi.api.blueprint import api as api_bp
    from kadi.modules.collections.blueprint import bp as collections_bp
    from kadi.modules.errors.blueprint import bp as errors_bp
    from kadi.modules.groups.blueprint import bp as groups_bp
    from kadi.modules.main.blueprint import bp as main_bp
    from kadi.modules.notifications.blueprint import bp as notifications_bp
    from kadi.modules.records.blueprint import bp as records_bp
    from kadi.modules.settings.blueprint import bp as settings_bp
    from kadi.modules.users.blueprint import bp as users_bp

    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(collections_bp, url_prefix='/collections')
    app.register_blueprint(errors_bp)
    app.register_blueprint(groups_bp, url_prefix='/groups')
    app.register_blueprint(main_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(records_bp, url_prefix='/records')
    app.register_blueprint(settings_bp, url_prefix='/settings')
    app.register_blueprint(users_bp)

def _setup_jinja(app):
    # Provide access to some useful builtins in the templates.
    builtins = [abs, bool, dict, filter, float, getattr, hasattr, int,
                isinstance, len, list, max, min, repr, setattr, sorted, str,
                sum, zip]

    for builtin in builtins:
        app.jinja_env.globals[builtin.__name__] = builtin

    from kadi.lib.flask import modify_url_params, has_url_param, url_for
    from kadi.lib.util import pretty_type_name
    from kadi.modules.permissions.permissions import has_permission

    app.jinja_env.globals.update({
        'modify_url_params': modify_url_params,
        'has_url_param': has_url_param,
        'pretty_type_name': pretty_type_name,
        'url_for': url_for,
        'has_permission': has_permission,
    })

    from kadi.lib.jinja import pluralize

    app.jinja_env.filters.update({
        'pluralize': pluralize,
    })

    app.jinja_env.add_extension('kadi.lib.jinja.SnippetExtension')

def _setup_logging(app):
    formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s ' \
                                  '[in %(pathname)s:%(lineno)d]')

    # Flasks default handler is a StreamHandler writing to the stream specified
    # by the WSGI server or stderr outside of a request.
    default_handler.setFormatter(formatter)
    app.logger.setLevel(logging.INFO)

    if not app.debug and not app.testing and app.config['SMTP_HOST']:
        auth = None
        if app.config['SMTP_USERNAME'] or app.config['SMTP_PASSWORD']:
            auth = (app.config['SMTP_USERNAME'], app.config['SMTP_PASSWORD'])
        secure = None
        if app.config['SMTP_USE_TLS']:
            secure = ()
        mail_handler = SMTPHandler(
            mailhost=(app.config['SMTP_HOST'], app.config['SMTP_PORT']),
            fromaddr='error-report@' + app.config['SMTP_HOST'],
            toaddrs=app.config['MAIL_ADMINS'],
            subject='Kadi Error Report',
            credentials=auth,
            secure=secure,
        )
        mail_handler.setFormatter(formatter)
        mail_handler.setLevel(logging.ERROR)
        app.logger.addHandler(mail_handler)
