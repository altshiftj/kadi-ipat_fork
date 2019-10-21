import re

from flask import Blueprint, g, request
from flask_login import login_required

from kadi.config import BaseConfig
from kadi.lib.flask import url_for


class ApiBlueprint(Blueprint):
    def route(self, rule, **options):
        def decorator(func):
            api_versions = BaseConfig.API_VERSIONS

            endpoint = options.pop('endpoint', func.__name__)
            versions = options.pop('v', api_versions)

            # Store all valid versions in the function object so we can easily
            # access them again later.
            func.versions = []

            for version in versions:
                if version not in api_versions:
                    continue

                func.versions.append(version)

                self.add_url_rule(
                    'v{}{}'.format(version, rule),
                    '{}_v{}'.format(endpoint, version.replace('.', '_')),
                    func,
                    **options,
                )

                if version == api_versions[-1]:
                    self.add_url_rule(rule, endpoint, func, **options)

            return func
        return decorator


api = ApiBlueprint('api', __name__)


@api.before_app_request
def before_app_request():
    g.internal_api_call = False
    g.api_version = None

    if request.path.startswith('/api'):
        if request.args.get('_internal') is not None:
            g.internal_api_call = True

        parts = request.path[1:].split('/')
        if len(parts) > 1 and re.match('^v[0-9]+.[0-9]+$', parts[1]):
            g.api_version = parts[1][1:]


import kadi.modules.accounts.api
import kadi.modules.collections.api
import kadi.modules.groups.api
import kadi.modules.main.api
import kadi.modules.notifications.api
import kadi.modules.permissions.api
import kadi.modules.records.api
import kadi.modules.settings.api
