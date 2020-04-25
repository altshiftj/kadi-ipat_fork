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


from flask import abort, flash, redirect, render_template, request
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.forms import field_to_dict
from kadi.lib.resources.views import add_links, add_roles
from kadi.lib.utils import create_pagination
from kadi.lib.web import paginated_request_data, url_for
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.permissions.core import (
    get_permitted_objects,
    permission_required,
)
from kadi.modules.records.models import Record

from .blueprint import bp
from .core import (
    create_group,
    delete_group as _delete_group,
    search_groups,
    update_group,
)
from .forms import AddMembersForm, EditGroupForm, LinkObjectsForm, NewGroupForm
from .models import Group
from .utils import delete_group_image, save_group_image


@bp.route('')
@login_required
def groups():
    """Group overview page.

    Allows users to search and filter for groups or create new ones.
    """
    page, per_page = paginated_request_data(page_max=100)

    query = request.args.get('query', '')
    sort = request.args.get('sort', '_score')

    query_params = {
        'page': page,
        'per_page': per_page,
        'query': query,
        'sort': sort,
    }

    groups = get_permitted_objects(current_user, 'read', 'group').active()

    groups, total_groups = search_groups(
        query,
        sort=sort,
        page=page,
        per_page=per_page,
        groups_query=groups,
        highlight=True,
    )

    pagination = create_pagination(total_groups, page, per_page)

    return render_template(
        'groups/groups.html',
        title='Groups',
        groups=groups,
        total_groups=total_groups,
        pagination=pagination,
        query_params=query_params,
    )


@bp.route('/new', methods=['GET', 'POST'])
@permission_required('create', 'group', None)
def new_group():
    """Page to create a new group."""
    form = NewGroupForm()

    if request.method == 'POST':
        if form.validate():
            group = create_group(
                title=form.title.data,
                identifier=form.identifier.data,
                description=form.description.data,
                visibility=form.visibility.data,
            )

            if group:
                if form.image.data:
                    save_group_image(group, request.files[form.image.name])

                db.session.commit()

                flash('Group created successfully.', 'success')
                return redirect(url_for('groups.view_group', id=group.id))

        flash('Error creating group.', 'danger')

    return render_template(
        'groups/new_group.html',
        title='New Group',
        form=form,
        js_resources={
            'title_field': field_to_dict(form.title),
        },
    )


@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@permission_required('update', 'group', 'id')
def edit_group(id):
    """Page to edit an existing group with the given ID.

    :param id: The ID of the group.
    """
    group = Group.query.get_active_or_404(id)
    form = EditGroupForm(group)

    if request.method == 'POST':
        if form.validate():
            if update_group(
                        group,
                        title=form.title.data,
                        identifier=form.identifier.data,
                        description=form.description.data,
                        visibility=form.visibility.data,
                    ):
                if form.remove_image.data:
                    delete_group_image(group)
                elif form.image.data:
                    if group.image_name:
                        delete_group_image(group)
                    save_group_image(group, request.files[form.image.name])

                db.session.commit()

                flash('Changes saved successfully.', 'success')
                return redirect(url_for('groups.view_group', id=group.id))

        flash('Error editing group.', 'danger')

    return render_template(
        'groups/edit_group.html',
        title='Edit',
        form=form,
        group=group,
        js_resources={
            'title_field': field_to_dict(form.title),
        },
    )


@bp.route('/<int:id>')
@permission_required('read', 'group', 'id')
def view_group(id):
    """Page to view the group with the given ID.

    :param id: The ID of the group.
    """
    group = Group.query.get_active_or_404(id)
    return render_template(
        'groups/view_group.html',
        group=group,
    )


@bp.route('/<int:id>/links', methods=['GET', 'POST'])
@permission_required('link', 'group', 'id')
def link_resources(id):
    """Page to link the group with the given ID to other resources.

    :param id: The ID of the group.
    """
    group = Group.query.get_active_or_404(id)

    form = LinkObjectsForm()
    if form.validate_on_submit():
        add_links(Record, group.records, form.records.data)
        add_links(Collection, group.collections, form.collections.data)
        db.session.commit()
        flash('Changes saved successfully.', 'success')

    return render_template(
        'groups/link_resources.html',
        title='Links',
        form=form,
        group=group,
    )


@bp.route('/<int:id>/members', methods=['GET', 'POST'])
@permission_required('members', 'group', 'id')
def manage_members(id):
    """Page to manage members of the group with the given ID.

    :param id: The ID of the group.
    """
    group = Group.query.get_active_or_404(id)

    form = AddMembersForm()
    if form.validate_on_submit():
        add_roles(User, form.users.data, group, form.role.data)
        flash('Changes saved successfully.', 'success')
        db.session.commit()

    return render_template(
        'groups/manage_members.html',
        title='Members',
        form=form,
        group=group,
        js_resources={
            'get_group_roles_endpoint': url_for('api.get_group_roles'),
        },
    )


@bp.route('/<int:id>/revisions')
@permission_required('read', 'group', 'id')
def view_revisions(id):
    """Page to view the revisions of the group with the given ID.

    :param id: The ID of the group.
    """
    group = Group.query.get_active_or_404(id)
    return render_template(
        'groups/view_revisions.html',
        title='Revisions',
        group=group,
    )


@bp.route('/<int:group_id>/revisions/<int:revision_id>')
@permission_required('read', 'group', 'group_id')
def view_revision(group_id, revision_id):
    """Page to view a specific revision of the group with the given ID.

    :param group_id: The ID of the group.
    :param revision_id: The ID of the group revision.
    """
    group = Group.query.get_active_or_404(group_id)
    revision = Group._revision_class.query.get_or_404(revision_id)

    if group.id != revision.group_id:
        abort(404)

    return render_template(
        'groups/view_revision.html',
        title='Revision',
        group=group,
        revision=revision,
    )


@bp.route('/<int:id>/delete', methods=['POST'])
@permission_required('delete', 'group', 'id')
def delete_group(id):
    """Convenience endpoint to delete an existing group.

    For use in an HTML form. Does basically the same as the corresponding API
    endpoint.

    :param id: The ID of the group.
    """
    group = Group.query.get_active_or_404(id)

    _delete_group(group)
    db.session.commit()

    flash('Group deleted successfully.', 'success')
    return redirect(url_for('groups.groups'))
