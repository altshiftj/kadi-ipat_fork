from flask import abort, Blueprint, current_app, redirect, request, url_for
from flask_login import current_user, logout_user

from kadi.modules.errors.utils import json_error_response


bp = Blueprint('accounts', __name__, template_folder='templates')


@bp.before_app_request
def _before_app_request():
    if current_user.is_authenticated:
        is_api_call = request.path.startswith('/api')

        if (current_user.identity.type not in
                current_app.config['AUTH_PROVIDERS']):
            logout_user()

            if is_api_call:
                abort(401)

            return redirect(url_for('main.index'))

        excluded_endpoints = [
            'accounts.confirm_email',
            'accounts.confirm_email_token',
            'accounts.logout',
            'main.about',
            'main.help',
            'static',
        ]

        if (current_user.needs_email_confirmation
                and request.endpoint not in excluded_endpoints):
            if is_api_call:
                abort(json_error_response(
                    401,
                    description='Please confirm your email address.',
                ))

            return redirect(url_for('accounts.confirm_email'))


from . import views
