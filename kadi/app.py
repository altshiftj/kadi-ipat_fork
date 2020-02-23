# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


import os

from flask import Flask
from flask_pluginengine import PluginFlaskMixin


class KadiFlask(PluginFlaskMixin, Flask):
    """Main application class."""


def create_app(flask_env=None):
    """Create a new Flask application object.

    :param flask_env: (optional) The environment the application should run in.
        One of ``'development'``, ``'production'`` or ``'testing'``. Defaults
        to ``'production'``.
    :return: The new application object.
    """
    app = KadiFlask(__name__, instance_relative_config=False)

    if flask_env is None:
        flask_env = os.environ.get('FLASK_ENV', 'production')

    _load_config(app, flask_env)
    _init_app(app)
    _init_extensions(app)
    _init_plugins(app)
    _init_celery(app)
    _register_blueprints(app)
    _setup_jinja(app)
    _setup_logging(app)
    _setup_shell_context(app)

    return app


def _load_config(app, flask_env):
    import kadi.lib.constants as const

    from .config import configs

    app.config.from_object(configs[flask_env])

    if os.environ.get('KADI_CONFIG_FILE'):
        app.config.from_envvar('KADI_CONFIG_FILE')

    # The configuration values set below depend on the application or other
    # configuration values, hence why they are set here.
    storage_path = os.path.join(app.instance_path, 'storage')
    app.config.setdefault('STORAGE_PATH', storage_path)

    uploads_path = os.path.join(app.instance_path, 'uploads')
    app.config.setdefault('UPLOADS_PATH', uploads_path)

    assets_path = os.path.join(app.root_path, 'assets')
    app.config.setdefault('ASSETS_PATH', assets_path)

    migrations_path = os.path.join(app.root_path, 'migrations')
    app.config.setdefault('MIGRATIONS_PATH', migrations_path)

    # Allow for the maximum content length to be at least the chunk size and
    # maximum image size plus some additional padding (1 MB).
    max_size = max(app.config['FILE_CHUNKSIZE'], app.config['MAX_IMAGESIZE'])
    app.config['MAX_CONTENT_LENGTH'] = max_size + const.ONE_MB


def _init_app(app):
    from kadi.lib.db import TimestampMixin
    from kadi.lib.revisions.core import setup_revisions
    from kadi.lib.search.elasticsearch import es
    from kadi.lib.search.core import SearchableMixin
    from kadi.modules.accounts.providers.core import init_auth_providers
    from kadi.modules.collections.models import Collection
    from kadi.modules.groups.models import Group
    from kadi.modules.records.models import File, Record

    init_auth_providers(app)
    es.init_app(app)

    TimestampMixin.register_timestamp_listener()

    if not app.testing:
        # Do not try to update the search index while testing.
        SearchableMixin.register_search_listeners()

    setup_revisions(Collection)
    setup_revisions(Group)
    setup_revisions(File)
    setup_revisions(Record)


def _init_extensions(app):
    from kadi.ext.csrf import csrf
    from kadi.ext.db import db
    from kadi.ext.login import login
    from kadi.ext.migrate import migrate
    from kadi.ext.plugin_engine import plugin_engine
    from kadi.ext.static_digest import static_digest
    from kadi.ext.talisman import talisman

    sentry_dsn = app.config['SENTRY_DSN']
    if sentry_dsn:
        import sentry_sdk
        from sentry_sdk.integrations.flask import FlaskIntegration
        sentry_sdk.init(dsn=sentry_dsn, integrations=[FlaskIntegration()])

    csrf.init_app(app)
    db.init_app(app)
    login.init_app(app)
    migrate.init_app(app, db, directory=app.config['MIGRATIONS_PATH'])
    plugin_engine.init_app(app)
    plugin_engine.load_plugins(app)
    static_digest.init_app(app)
    talisman.init_app(app, **app.config['FLASK_TALISMAN_OPTIONS'])


def _init_plugins(app):
    from pluggy import PluginManager

    from kadi.plugins import hookspecs

    plugin_manager = PluginManager('kadi')
    plugin_manager.add_hookspecs(hookspecs)

    for plugin in app.config['PLUGINS']:
        plugin_manager.load_setuptools_entrypoints('kadi_plugins', name=plugin)

    app.plugin_manager = plugin_manager


def _init_celery(app):
    # Note: This will initialize Celery for use in both the application and the
    # actual worker processes to start and execute tasks respectively.

    from kadi.ext.celery import celery
    from kadi.lib.plugins.tasks import _run_calculation_task
    from kadi.modules.notifications.tasks import _send_mail_task
    from kadi.modules.records.tasks import (
        _clean_files_task,
        _merge_chunks_task,
        _package_files_task,
    )

    celery.conf.update(app.config)

    TaskBase = celery.Task

    class ContextTask(TaskBase):
        """Wrapper for tasks to run inside their own application context.

        Wraps Celery's default Task class. Note that any pre- or postrun
        handlers might not necessarily run inside this application context as
        well.
        """
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return TaskBase.__call__(self, *args, **kwargs)

    celery.Task = ContextTask

    celery.tasks.register(_run_calculation_task)
    celery.tasks.register(_send_mail_task)
    celery.tasks.register(_clean_files_task)
    celery.tasks.register(_merge_chunks_task)
    celery.tasks.register(_package_files_task)


def _register_blueprints(app):
    from kadi.lib.api.blueprint import api as api_bp
    from kadi.modules.accounts.blueprint import bp as accounts_bp
    from kadi.modules.collections.blueprint import bp as collections_bp
    from kadi.modules.errors.blueprint import bp as errors_bp
    from kadi.modules.groups.blueprint import bp as groups_bp
    from kadi.modules.main.blueprint import bp as main_bp
    from kadi.modules.notifications.blueprint import bp as notifications_bp
    from kadi.modules.records.blueprint import bp as records_bp
    from kadi.modules.settings.blueprint import bp as settings_bp
    from kadi.modules.workflows.blueprint import bp as workflows_bp

    # Experimental features still in development.
    if app.env == 'development':
        import kadi.modules.workflows.api # pylint: disable=unused-import
        app.register_blueprint(workflows_bp, url_prefix='/workflows')

    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(accounts_bp)
    app.register_blueprint(collections_bp, url_prefix='/collections')
    app.register_blueprint(errors_bp)
    app.register_blueprint(groups_bp, url_prefix='/groups')
    app.register_blueprint(main_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(records_bp, url_prefix='/records')
    app.register_blueprint(settings_bp, url_prefix='/settings')

    # Register plugin blueprints.
    app.plugin_manager.hook.kadi_register_blueprints(app=app)


def _setup_jinja(app):
    from kadi.lib.flask import (
        contains_query_param,
        modify_query_params,
        static_url,
        url_for,
    )
    from kadi.lib.format import (
        durationformat,
        pluralize,
        pretty_type_name,
        timestamp,
    )
    from kadi.lib.forms import json_field
    from kadi.modules.accounts.providers import LocalProvider
    from kadi.modules.permissions.core import has_permission
    from kadi.plugins.utils import template_hook

    # Provide access to some useful builtins in the templates.
    builtins = [abs, bool, dict, filter, float, getattr, hasattr, int,
                isinstance, len, list, max, min, repr, setattr, sorted, str,
                sum, zip]

    for builtin in builtins:
        app.jinja_env.globals[builtin.__name__] = builtin

    app.jinja_env.globals.update({
        'contains_query_param': contains_query_param,
        'modify_query_params': modify_query_params,
        'static_url': static_url,
        'url_for': url_for,
        'registration_allowed': LocalProvider.registration_allowed,
        'has_permission': has_permission,
        'template_hook': template_hook,
        'json_field': json_field,
    })

    app.jinja_env.filters.update({
        'durationformat': durationformat,
        'pluralize': pluralize,
        'pretty_type_name': pretty_type_name,
        'timestamp': timestamp,
    })

    app.jinja_env.add_extension('kadi.lib.jinja.SnippetExtension')


def _setup_logging(app):
    import logging
    from logging.handlers import SMTPHandler

    from flask.logging import default_handler

    formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s'
                                  ' [in %(pathname)s:%(lineno)d]')

    # Flasks default handler is a StreamHandler writing to the stream specified
    # by the WSGI server or to stderr outside of a request.
    default_handler.setFormatter(formatter)
    app.logger.setLevel(logging.INFO)

    mail_error_logs = app.config['MAIL_ERROR_LOGS']
    if mail_error_logs:
        auth = None
        secure = None

        if app.config['SMTP_USERNAME'] and app.config['SMTP_PASSWORD']:
            auth = (app.config['SMTP_USERNAME'], app.config['SMTP_PASSWORD'])
            if app.config['SMTP_USE_TLS']:
                secure = ()

        mail_handler = SMTPHandler(
            mailhost=(app.config['SMTP_HOST'], app.config['SMTP_PORT']),
            fromaddr=app.config['MAIL_NO_REPLY'],
            toaddrs=mail_error_logs,
            subject='[Kadi4Mat] Error Log',
            credentials=auth,
            secure=secure,
        )
        mail_handler.setFormatter(formatter)
        mail_handler.setLevel(logging.ERROR)
        app.logger.addHandler(mail_handler)


def _setup_shell_context(app):
    from kadi.ext.db import db
    from kadi.lib.api.models import AccessToken, AccessTokenScope
    from kadi.lib.revisions.models import Revision
    from kadi.lib.search.elasticsearch import es
    from kadi.lib.tags.models import Tag
    from kadi.lib.tasks.models import Task
    from kadi.modules.accounts.models import (
        Identity,
        LDAPIdentity,
        LocalIdentity,
        ShibIdentity,
        User,
    )
    from kadi.modules.collections.models import Collection
    from kadi.modules.groups.models import Group
    from kadi.modules.notifications.models import Notification
    from kadi.modules.permissions.models import Permission, Role
    from kadi.modules.records.models import Chunk, File, Record, RecordLink
    from kadi.modules.settings.models import MetadataTemplate
    from kadi.modules.workflows.models import Workflow

    @app.shell_context_processor
    def _shell_context():
        # The listed objects will be automatically accessible when running
        # 'flask shell' or 'kadi shell' without having to import them.
        return {
            'db': db,
            'AccessToken': AccessToken,
            'AccessTokenScope': AccessTokenScope,
            'Revision': Revision,
            'es': es,
            'Tag': Tag,
            'Task': Task,
            'Identity': Identity,
            'LDAPIdentity': LDAPIdentity,
            'LocalIdentity': LocalIdentity,
            'ShibIdentity': ShibIdentity,
            'User': User,
            'Collection': Collection,
            'Group': Group,
            'Notification': Notification,
            'Permission': Permission,
            'Role': Role,
            'Chunk': Chunk,
            'File': File,
            'Record': Record,
            'RecordLink': RecordLink,
            'MetadataTemplate': MetadataTemplate,
            'Workflow': Workflow,
        }
