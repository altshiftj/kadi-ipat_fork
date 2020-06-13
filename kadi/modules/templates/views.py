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
from flask import abort
from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask_login import login_required

from .blueprint import bp
from .core import create_template
from .core import delete_template as _delete_template
from .core import update_template
from .forms import AddPermissionsForm
from .forms import EditExtrasTemplateForm
from .forms import EditRecordTemplateForm
from .forms import NewExtrasTemplateForm
from .forms import NewRecordTemplateForm
from .models import Template
from kadi.ext.db import db
from kadi.lib.resources.views import add_roles
from kadi.lib.web import url_for
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import permission_required
from kadi.modules.records.extras import parse_extra_formdata


@bp.route("")
@login_required
def templates():
    """Template overview page.

    Allows users to filter for templates or create new ones.
    """
    return render_template(
        "templates/templates.html",
        title="Templates",
        js_resources={"get_templates_endpoint": url_for("api.get_templates")},
    )


@bp.route("/new/<type>", methods=["GET", "POST"])
@permission_required("create", "template", None)
def new_template(type):
    """Page to create a new template of different types."""
    if type == "record":
        return _new_record_template()
    if type == "extras":
        return _new_extras_template()

    abort(404)


def _new_record_template():
    form = NewRecordTemplateForm()
    extra_metadata = []

    if request.method == "POST":
        parsed_extras = parse_extra_formdata()
        extra_metadata = parsed_extras.formdata

        if form.validate() and parsed_extras.is_valid:
            data = {
                "title": form.title.data,
                "identifier": form.identifier.data,
                "type": form.type.data,
                "description": form.description.data,
                "tags": form.tags.data,
                "extras": parsed_extras.values,
            }

            template = create_template(name=form.name.data, data=data, type="record")
            db.session.commit()

            flash("Template created successfully.", "success")
            return redirect(url_for("templates.view_template", id=template.id))

        flash("Error creating template.", "danger")

    return render_template(
        "templates/new_template.html",
        title="New record template",
        type="record",
        form=form,
        js_resources={"extras": extra_metadata},
    )


def _new_extras_template():
    form = NewExtrasTemplateForm()
    extra_metadata = []

    if request.method == "POST":
        parsed_extras = parse_extra_formdata()
        extra_metadata = parsed_extras.formdata

        if form.validate() and parsed_extras.is_valid:
            data = parsed_extras.values

            template = create_template(name=form.name.data, data=data, type="extras")
            db.session.commit()

            flash("Template created successfully.", "success")
            return redirect(url_for("templates.view_template", id=template.id))

        flash("Error creating template.", "danger")

    return render_template(
        "templates/new_template.html",
        title="New extras template",
        type="extras",
        form=form,
        js_resources={"extras": extra_metadata},
    )


@bp.route("/<int:id>/edit", methods=["GET", "POST"])
@permission_required("update", "template", "id")
def edit_template(id):
    """Page to edit an existing template of different types with the given ID.

    :param id: The ID of the template.
    """
    template = Template.query.get_or_404(id)

    if template.type == "record":
        return _edit_record_template(template)
    if template.type == "extras":
        return _edit_extras_template(template)

    abort(404)


def _edit_record_template(template):
    form = EditRecordTemplateForm(template)
    extra_metadata = template.data.get("extras", [])

    if request.method == "POST":
        parsed_extras = parse_extra_formdata()
        extra_metadata = parsed_extras.formdata

        if form.validate() and parsed_extras.is_valid:
            data = {
                "title": form.title.data,
                "identifier": form.identifier.data,
                "type": form.type.data,
                "description": form.description.data,
                "tags": form.tags.data,
                "extras": parsed_extras.values,
            }

            update_template(template, name=form.name.data, data=data)
            db.session.commit()

            flash("Changes saved successfully.", "success")
            return redirect(url_for("templates.view_template", id=template.id))

        flash("Error editing template.", "danger")

    return render_template(
        "templates/edit_template.html",
        title="Edit",
        template=template,
        form=form,
        js_resources={"extras": extra_metadata},
    )


def _edit_extras_template(template):
    form = EditExtrasTemplateForm(template)
    extra_metadata = template.data

    if request.method == "POST":
        parsed_extras = parse_extra_formdata()
        extra_metadata = parsed_extras.formdata

        if form.validate() and parsed_extras.is_valid:
            data = parsed_extras.values

            update_template(template, name=form.name.data, data=data)
            db.session.commit()

            flash("Changes saved successfully.", "success")
            return redirect(url_for("templates.view_template", id=template.id))

        flash("Error editing template.", "danger")

    return render_template(
        "templates/edit_template.html",
        title="Edit",
        template=template,
        form=form,
        js_resources={"extras": extra_metadata},
    )


@bp.route("/<int:id>")
@permission_required("read", "template", "id")
def view_template(id):
    """Page to view the template with the given ID.

    :param id: The ID of the template.
    """
    template = Template.query.get_or_404(id)
    return render_template("templates/view_template.html", template=template)


@bp.route("/<int:id>/permissions", methods=["GET", "POST"])
@permission_required("permissions", "template", "id")
def manage_permissions(id):
    """Page to manage access permissions of the template with the given ID.

    :param id: The ID of the template.
    """
    template = Template.query.get_or_404(id)

    form = AddPermissionsForm()
    if form.validate_on_submit():
        add_roles(User, form.users.data, template, form.role.data)
        add_roles(Group, form.groups.data, template, form.role.data)
        db.session.commit()
        flash("Changes saved successfully.", "success")

    return render_template(
        "templates/manage_permissions.html",
        title="Permissions",
        template=template,
        form=form,
        js_resources={"get_template_roles_endpoint": url_for("api.get_template_roles")},
    )


@bp.route("/<int:id>/delete", methods=["POST"])
@permission_required("delete", "template", "id")
def delete_template(id):
    """Convenience endpoint to delete an existing template.

    For use in an HTML form. Does basically the same as the corresponding API endpoint.

    :param id: The ID of the template.
    """
    template = Template.query.get_or_404(id)

    _delete_template(template)
    db.session.commit()

    flash("Template deleted successfully.", "success")
    return redirect(url_for("templates.templates"))
