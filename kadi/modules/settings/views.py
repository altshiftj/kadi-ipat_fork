from datetime import datetime
from os import urandom

from flask import (
    flash,
    render_template,
    request,
)
from flask_login import current_user, login_required

from .blueprint import bp
from .forms import ChangePasswordForm, EditProfileForm, NewAccessTokenForm
from kadi.api.tokens import create_access_token
from kadi.ext.db import db
from kadi.lib.auth import new_access_token
from kadi.lib.exceptions import KadiFilesizeError
from kadi.lib.flask import url_for
from kadi.modules.notifications.mails import send_email_confirmation_mail
from kadi.modules.users.users import delete_image, save_image

@bp.route('', methods=['GET', 'POST'])
@login_required
def edit_profile():
    identity = current_user.identity
    form = EditProfileForm(obj=identity)

    if request.form.get('confirm') is not None and identity.type == 'local':
        token = identity.get_email_confirmation_token()
        if send_email_confirmation_mail(identity.title, identity.email, token):
            flash('A confirmation email has been sent', 'success')
        else:
            flash('Could not send confirmation email', 'danger')

    elif form.validate():
        if form.remove_image.data:
            delete_image(current_user)
        elif form.image.data:
            if current_user.image_name:
                delete_image(current_user)
            save_image(current_user, request.files[form.image.name])

        if identity.type == 'local':
            identity.displayname = form.displayname.data
            if identity.email != form.email.data:
                identity.email = form.email.data
                identity.is_email_confirmed = False

            db.session.add(identity)

        db.session.commit()
        flash('Changes saved successfully', 'success')

    return render_template(
        'settings/edit_profile.html',
        title='Profile',
        form=form,
        identity=identity,
    )

@bp.route('/password', methods=['GET', 'POST'])
@login_required
def change_password():
    identity = current_user.identity
    if identity.type != 'local':
        abort(404)

    form = ChangePasswordForm()
    if form.validate_on_submit():
        if identity.check_password(form.password.data):
            identity.set_password(form.new_password.data)
            db.session.add(identity)
            db.session.commit()
            flash('Password changed successfully', 'success')
        else:
            flash('Invalid password', 'danger')

    return render_template(
        'settings/change_password.html',
        title='Password',
        form=form,
    )

@bp.route('/access_tokens', methods=['GET', 'POST'])
@login_required
def access_tokens():
    token = None
    form = NewAccessTokenForm()

    if request.method == 'POST':
        if form.validate():
            expires_at = datetime.strptime(form.expires_at.data, '%B %d, %Y') \
                if form.expires_at.data else None

            token = new_access_token()

            access_token = create_access_token(
                name=form.name.data,
                expires_at=expires_at,
                token=token
            )
            flash('Access token created successfully', 'success')
        else:
            flash('Error creating access token', 'danger')

    return render_template(
        'settings/access_tokens.html',
        title='Access Tokens',
        form=form,
        token=token,
        js_resources={
            'get_access_tokens_endpoint': url_for('api.get_access_tokens'),
            'token': token,
        }
    )
