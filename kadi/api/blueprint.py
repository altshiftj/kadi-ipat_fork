from flask import Blueprint

from kadi.config import BaseConfig

class ApiBlueprint(Blueprint):
    def route(self, rule, **options):
        def decorator(func):
            API_VERSIONS = BaseConfig.API_VERSIONS

            endpoint = options.pop('endpoint', func.__name__)
            versions = options.pop('v', API_VERSIONS)

            for version in versions:
                if version not in API_VERSIONS:
                    continue

                self.add_url_rule(
                    'v{}{}'.format(version, rule),
                    '{}_v{}'.format(endpoint, version.replace('.', '_')),
                    func,
                    **options,
                )

                if version == API_VERSIONS[-1]:
                    self.add_url_rule(rule, endpoint, func, **options)

            return func
        return decorator

api = ApiBlueprint('api', __name__)

import kadi.modules.accounts.api
import kadi.modules.collections.api
import kadi.modules.groups.api
import kadi.modules.main.api
import kadi.modules.notifications.api
import kadi.modules.permissions.api
import kadi.modules.records.api
import kadi.modules.settings.api
from . import views
