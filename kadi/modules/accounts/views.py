from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
)
from flask_login import current_user, login_required, login_user, logout_user

from .blueprint import bp
from .forms import (
    get_login_form,
    RegistrationForm,
    RequestPasswordResetForm,
    ResendConfirmationEmailForm,
    ResetPasswordForm,
)
from .models import LocalIdentity, User
from .providers.local import LocalProvider
from kadi.ext.db import db
from kadi.lib.auth.providers import auth
from kadi.lib.db import update_object
from kadi.lib.flask import url_for
from kadi.modules.errors.utils import json_error_response
from kadi.modules.notifications.mails import (
    send_email_confirmation_mail,
    send_password_reset_mail,
)
from kadi.modules.permissions.permissions import permission_required

@bp.before_app_request
def before_app_request():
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
            'static',
        ]

        if (not current_user.is_active
                and request.endpoint not in excluded_endpoints):
            if is_api_call:
                abort(
                    json_error_response(
                        401,
                        description='Please confirm your email address.',
                    )
                )
            return redirect(url_for('accounts.confirm_email'))

@bp.route('/login')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    forms = []
    for provider in current_app.config['AUTH_PROVIDERS']:
        form = get_login_form(provider)
        form._provider = provider
        forms.append(form)

    return render_template(
        'accounts/login.html',
        title='Login',
        forms=forms,
        js_resources={
            'selectors': ','.join(['#' + form.submit.id for form in forms]),
        }
    )

@bp.route('/login/<provider>', methods=['POST'])
def login_with_provider(provider):
    if provider not in current_app.config['AUTH_PROVIDERS']:
        abort(404)

    form = get_login_form(provider)

    if provider == 'local':
        return _login_local(form)
    elif provider == 'ldap':
        return _login_ldap(form)
    elif provider == 'shib':
        return _login_ldap(form)
    abort(404)

def _login_local(form):
    if form.validate_on_submit():
        user_info = auth.authenticate(
            'local',
            username=form.username.data,
            password=form.password.data,
        )

        if user_info.is_authenticated:
            identity = user_info.data

            login_user(identity.user, form.remember_me.data, force=True)
            current_user.identity = identity
            db.session.commit()

            return redirect(url_for('main.index'))

        flash('Invalid credentials.', 'danger')
        return redirect(url_for('accounts.login'))

    return redirect(url_for('accounts.login'))

def _login_ldap(form):
    if form.validate_on_submit():
        user_info = auth.authenticate(
            'ldap',
            username=form.username.data,
            password=form.password.data,
        )

        if user_info.is_authenticated:
            ldap_info = user_info.data

            identity = auth.register(
                'ldap',
                username=ldap_info.username,
                email=ldap_info.email,
                displayname='{} {}'.format(
                    ldap_info.firstname,
                    ldap_info.lastname,
                ),
            )

            login_user(identity.user, form.remember_me.data)
            current_user.identity = identity
            db.session.commit()

            return redirect(url_for('main.index'))

        flash('Invalid credentials.', 'danger')
        return redirect(url_for('accounts.login'))

    return redirect(url_for('accounts.login'))

def _login_shib(form):
    if form.validate_on_submit():
        pass
    return redirect(url_for('accounts.login'))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if not LocalProvider.registration_allowed():
        abort(404)

    form = RegistrationForm()
    if request.method == 'POST':
        if form.validate():
            identity = auth.register(
                'local',
                username=form.username.data,
                email=form.email.data,
                password=form.password.data,
            )

            if identity:
                db.session.commit()

                if LocalProvider.email_confirmation_required():
                    token = identity.get_email_confirmation_token()
                    if send_email_confirmation_mail(
                                identity.title,
                                identity.email,
                                token,
                            ):
                        flash('A confirmation email has been sent.', 'success')
                    else:
                        flash('Could not send confirmation email.', 'danger')
                else:
                    flash('You are now a registered user.', 'success')

                return redirect(url_for('accounts.login'))

        flash('Error registering user.', 'danger')

    return render_template(
        'accounts/register.html',
        title='Register',
        form=form,
    )

@bp.route('/confirm_email', methods=['GET', 'POST'])
@login_required
def confirm_email():
    if not LocalProvider.needs_email_confirmation(current_user):
        return redirect(url_for('main.index'))

    identity = current_user.identity
    email = identity.email

    form = ResendConfirmationEmailForm(prev_email=email)
    if form.validate_on_submit():
        email = form.email.data or email
        token = identity.get_email_confirmation_token(email=email)

        if send_email_confirmation_mail(identity.title, email, token):
            flash('A confirmation email has been sent.', 'success')
        else:
            flash('Could not send confirmation email.', 'danger')
        return redirect(url_for('accounts.confirm_email'))

    return render_template(
        'accounts/confirm_email.html',
        title='Email confirmation',
        form=form,
        email=email,
    )

@bp.route('/confirm_email/<token>')
def confirm_email_token(token):
    payload = LocalIdentity.verify_email_confirmation_token(token)
    if not payload:
        flash('Token invalid or expired.', 'danger')
        return redirect(url_for('main.index'))

    identity = LocalIdentity.query.get(payload['id'])

    if identity and not identity.email_confirmed:
        update_object(
            identity,
            email=payload['email'],
            email_confirmed=True,
        )
        db.session.commit()

        flash('Email confirmed successfully.', 'success')

    return redirect(url_for('main.index'))

@bp.route('/request_password_reset', methods=['GET', 'POST'])
def request_password_reset():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = RequestPasswordResetForm()
    if form.validate_on_submit():
        identity = LocalIdentity.query \
            .filter_by(username=form.username.data) \
            .first()

        if identity:
            token = identity.get_password_reset_token()
            if not send_password_reset_mail(
                        identity.title,
                        identity.email,
                        token,
                    ):
                flash('Could not send password reset email.', 'danger')
                return redirect(url_for('accounts.login'))

        flash('A password reset email has been sent.', 'success')
        return redirect(url_for('accounts.login'))

    return render_template(
        'accounts/request_password_reset.html',
        title='Password reset request',
        form=form,
    )

@bp.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    payload = LocalIdentity.verify_password_reset_token(token)
    if not payload:
        flash('Token invalid or expired.', 'danger')
        return redirect(url_for('main.index'))

    identity = LocalIdentity.query.get(payload['id'])
    form = ResetPasswordForm()

    if form.validate_on_submit():
        identity.set_password(form.password.data)
        db.session.commit()

        flash('Password changed successfully.', 'success')
        return redirect(url_for('accounts.login'))

    return render_template(
        'accounts/reset_password.html',
        title='Password reset',
        form=form,
    )

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@bp.route('/users/<int:id>')
@permission_required('read', 'user', 'id')
def view_user(id):
    user = User.query.get_or_404(id)
    return render_template(
        'accounts/view_user.html',
        user=user,
    )

@bp.route('/users/<int:id>/resources')
@permission_required('read', 'user', 'id')
def view_resources(id):
    user = User.query.get_or_404(id)
    return render_template(
        'accounts/view_resources.html',
        title='Resources',
        user=user,
    )
