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


from datetime import datetime

from flask import (
    abort,
    flash,
    redirect,
    render_template,
    request,
)
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.models import AccessToken
from kadi.lib.api.utils import get_access_token_scopes
from kadi.lib.db import update_object
from kadi.lib.flask import url_for
from kadi.modules.accounts.core import delete_user_image, save_user_image
from kadi.modules.accounts.providers import LocalProvider
from kadi.modules.notifications.mails import send_email_confirmation_mail
from kadi.modules.records.extras import (
    from_validated_extras,
    validate_formdata,
)

from .blueprint import bp
from .core import create_access_token
from .forms import (
    ChangePasswordForm,
    EditProfileForm,
    NewAccessTokenForm,
    NewTemplateForm,
)
from .models import MetadataTemplate


def _send_email_confirmation_mail(identity):
    token = identity.get_email_confirmation_token()
    if send_email_confirmation_mail(
                identity.email,
                identity.displayname,
                token,
            ):
        flash('A confirmation email has been sent.', 'success')
    else:
        flash('Could not send confirmation email.', 'danger')


@bp.route('', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Page for a user to edit their profile."""
    identity = current_user.identity
    form = EditProfileForm(current_user)

    if (request.form.get('confirm_email') is not None
            and identity.type == 'local'
            and not identity.email_confirmed):

        _send_email_confirmation_mail(identity)

    elif request.method == 'POST':
        if form.validate():
            update_object(
                current_user,
                about=form.about.data,
                email_is_private=not form.show_email.data,
            )
            identity.displayname = form.displayname.data

            if identity.type == 'local':
                if identity.email != form.email.data:
                    update_object(
                        identity,
                        email=form.email.data,
                        email_confirmed=False,
                    )

                    if LocalProvider.email_confirmation_required():
                        _send_email_confirmation_mail(identity)

            if form.remove_image.data:
                delete_user_image(current_user)
            elif form.image.data:
                if current_user.image_name:
                    delete_user_image(current_user)
                save_user_image(current_user, request.files[form.image.name])

            db.session.commit()
            flash('Changes saved successfully.', 'success')
            return redirect(url_for('settings.edit_profile'))

        flash('Error updating profile.', 'danger')

    return render_template(
        'settings/edit_profile.html',
        title='Profile',
        form=form,
        identity=identity,
    )


@bp.route('/password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Page for a local user to change their password."""
    identity = current_user.identity
    if identity.type != 'local':
        abort(404)

    form = ChangePasswordForm()
    if form.validate_on_submit():
        if identity.check_password(form.password.data):
            identity.set_password(form.new_password.data)
            db.session.commit()
            flash('Password changed successfully.', 'success')
        else:
            flash('Invalid password.', 'danger')

    return render_template(
        'settings/change_password.html',
        title='Password',
        form=form,
    )


@bp.route('/metadata_templates', methods=['GET', 'POST'])
@login_required
def manage_templates():
    """Page for a user to manage their extra record metadata templates."""
    current_template = request.form.get('current_template', None, type=int)
    validated_extras = validate_formdata(zip(
        request.form.getlist('extra_key'),
        request.form.getlist('extra_value'),
        request.form.getlist('extra_unit'),
        request.form.getlist('extra_type'),
    ))

    form = NewTemplateForm()

    if request.method == 'POST':
        if form.validate() and validated_extras.is_valid:
            if current_template is not None:
                template = MetadataTemplate.query.get(current_template)
                if template and template.creator == current_user:
                    update_object(
                        template,
                        name=form.name.data,
                        data=from_validated_extras(validated_extras.values),
                    )
                    db.session.commit()
                    flash('Template updated successfully.', 'success')
                    return redirect(url_for('settings.manage_templates'))

            else:
                template = MetadataTemplate.create(
                    creator=current_user,
                    name=form.name.data,
                    data=from_validated_extras(validated_extras.values),
                )
                db.session.commit()
                flash('Template created successfully.', 'success')
                return redirect(url_for('settings.manage_templates'))
        else:
            flash('Error creating template.', 'danger')

    return render_template(
        'settings/manage_templates.html',
        title='Templates',
        form=form,
        js_resources={
            'current_template': current_template,
            'extras': validated_extras.values,
        },
    )


@bp.route('/access_tokens', methods=['GET', 'POST'])
@login_required
def manage_tokens():
    """Page for a user to manage their API access tokens."""
    token = None
    form = NewAccessTokenForm()
    current_scopes = request.form.getlist('scopes')

    if request.method == 'POST':
        if form.validate():
            expires_at = (datetime.strptime(form.expires_at.data, '%B %d, %Y')
                          if form.expires_at.data else None)

            token = AccessToken.new_token()

            create_access_token(
                name=form.name.data,
                expires_at=expires_at,
                token=token,
                scopes=current_scopes,
            )
            db.session.commit()
            flash('Access token created successfully.', 'success')

            # Manually clear all fields, as redirecting would also clear the
            # new token value.
            form.name.data = ''
            form.expires_at.data = ''
            current_scopes = []
        else:
            flash('Error creating access token.', 'danger')

    return render_template(
        'settings/manage_tokens.html',
        title='Access Tokens',
        form=form,
        js_resources={
            'token': token,
            'current_scopes': current_scopes,
            'access_token_scopes': get_access_token_scopes(),
        },
    )


@bp.route('/trash')
@login_required
def manage_trash():
    """Page for a user to manage their deleted resources."""
    return render_template(
        'settings/manage_trash.html',
        title='Trash',
    )
