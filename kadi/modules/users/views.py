from flask import (
    abort,
    current_app,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
)
from flask_login import current_user, login_required, login_user, logout_user

from .blueprint import bp
from .forms import (
    get_login_form,
    get_login_forms,
    RegistrationForm,
    RequestPasswordResetForm,
    ResendConfirmationEmailForm,
    ResetPasswordForm,
)
from .models import LocalIdentity, User
from .users import email_confirmation_required, preview_image, register_user
from .util import registration_allowed
from kadi.ext.db import db
from kadi.lib.flask import url_for
from kadi.modules.errors.errors import json_error_response
from kadi.modules.notifications.mails import (
    send_email_confirmation_mail,
    send_password_reset_mail,
)
from kadi.modules.permissions.permissions import permission_required

@bp.before_app_request
def before_app_request():
    if current_user.is_authenticated:
        identity = current_user.identity
        if (not identity or identity.type not in
                current_app.config['AUTH_PROVIDERS']):
            logout_user()
            if g.is_api_call:
                abort(401)
            return redirect(url_for('main.index'))

        if (current_user.needs_email_confirmation()
                and request.endpoint not in [
                    'users.confirm_email',
                    'users.confirm_email_token',
                    'users.logout',
                    'static',
                ]):

            if g.is_api_call:
                abort(
                    json_error_response(
                        401,
                        description='Please confirm your email address',
                    )
                )
            return redirect(url_for('users.confirm_email'))

@bp.route('/login')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    providers = current_app.config['AUTH_PROVIDERS']
    forms = get_login_forms(providers)
    return render_template(
        'users/login.html',
        title='Login',
        providers=providers,
        forms=forms,
    )

@bp.route('/login/<provider>', methods=['POST'])
def login_with_provider(provider):
    if provider not in current_app.config['AUTH_PROVIDERS']:
        abort(404)

    form = get_login_form(provider)
    return _auth_handlers[provider](form)

def _login_local(form):
    if form.validate_on_submit():
        local_identity = LocalIdentity.query.filter_by(
            username=form.identifier.data,
        ).first()
        if (local_identity is None
                or not local_identity.check_password(form.password.data)):
            flash('Invalid credentials', 'danger')
            return redirect(url_for('users.login'))

        login_user(local_identity.user, form.remember_me.data)
        current_user.latest_identity_id = local_identity.id
        db.session.commit()
        return redirect(url_for('main.index'))
    return redirect(url_for('users.login'))

def _login_ldap(form):
    if form.validate_on_submit():
        pass
    return redirect(url_for('users.login'))

def _login_shib(form):
    if form.validate_on_submit():
        pass
    return redirect(url_for('users.login'))

_auth_handlers = {
    'local': _login_local,
    'ldap': _login_ldap,
    'shib': _login_shib,
}

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if not registration_allowed():
        abort(404)

    form = RegistrationForm()
    if request.method == 'POST':
        if form.validate():
            register_user(
                username=form.username.data,
                email=form.email.data,
                password=form.password.data,
            )
            flash('You are now a registered user', 'success')

            if email_confirmation_required():
                return redirect(url_for('users.confirm_email'))

            return redirect(url_for('users.login'))
        flash('Error registering user', 'danger')
    return render_template(
        'users/register.html',
        title='Register',
        form=form,
    )

@bp.route('/confirm_email', methods=['GET', 'POST'])
@login_required
def confirm_email():
    if not current_user.needs_email_confirmation():
        return redirect(url_for('main.index'))

    identity = current_user.identity
    email = identity.email

    form = ResendConfirmationEmailForm(prev_email=email)
    if form.validate_on_submit():
        token = identity.get_email_confirmation_token(email=form.email.data)
        send_email_confirmation_mail(identity.title, email, token)
        flash('A confirmation email has been sent', 'success')

    return render_template(
        'users/confirm_email.html',
        title='Email confirmation',
        form=form,
        email=email,
    )

@bp.route('/confirm_email/<token>')
def confirm_email_token(token):
    payload = LocalIdentity.verify_email_confirmation_token(token)
    if not payload:
        flash('Token invalid or expired', 'danger')
        return redirect(url_for('main.index'))

    identity = LocalIdentity.query.get(payload['id'])
    email = payload['email']

    if identity and not identity.is_email_confirmed:
        identity.is_email_confirmed = True
        identity.email = payload['email']

        db.session.add(identity)
        db.session.commit()
        flash('Email confirmation successful', 'success')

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
            if send_password_reset_mail(identity.title, identity.email, token):
                flash('A password reset email has been sent', 'success')
            else:
                flash('Could not send password rest email', 'danger')
        return redirect(url_for('users.login'))

    return render_template(
        'users/request_password_reset.html',
        title='Password reset request',
        form=form,
    )

@bp.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    payload = LocalIdentity.verify_password_reset_token(token)
    if not payload:
        flash('Token invalid or expired', 'danger')
        return redirect(url_for('main.index'))

    identity = LocalIdentity.query.get(payload['id'])
    form = ResetPasswordForm()

    if form.validate_on_submit():
        identity.set_password(form.password.data)
        db.session.add(identity)
        db.session.commit()
        flash('Password successfully changed', 'success')
        return redirect(url_for('users.login'))

    return render_template(
        'users/reset_password.html',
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
    identities = user.identities.all()

    return render_template(
        'users/view_user.html',
        user=user,
        identities=identities,
    )

@bp.route('/users/<int:id>/image')
@permission_required('read', 'user', 'id')
def user_image(id):
    user = User.query.get_or_404(id)

    if user.image_name:
        return preview_image(user)
    abort(404)
