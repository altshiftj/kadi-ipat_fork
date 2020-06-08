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
from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask_login import current_user
from flask_login import login_required

from .blueprint import bp
from .forms import ManageTemplateForm
from .models import MetadataTemplate
from kadi.ext.db import db
from kadi.lib.db import update_object
from kadi.lib.web import url_for
from kadi.modules.records.extras import parse_extra_formdata


@bp.route("", methods=["GET", "POST"])
@login_required
def metadata_templates():
    """Page for a user to manage their extra record metadata templates."""
    form = ManageTemplateForm()
    extra_metadata = []
    current_template = request.args.get("current_template", None, type=int)

    if request.method == "POST":
        parsed_extras = parse_extra_formdata()
        extra_metadata = parsed_extras.formdata

        if form.validate() and parsed_extras.is_valid:
            if current_template is not None:
                template = MetadataTemplate.query.get(current_template)
                if template and template.creator == current_user:
                    update_object(
                        template, name=form.name.data, data=parsed_extras.values
                    )
                    db.session.commit()

                    flash("Template updated successfully.", "success")
                    return redirect(url_for("templates.metadata_templates"))

                flash("Error updating template.", "danger")
                return redirect(url_for("templates.metadata_templates"))

            template = MetadataTemplate.create(
                creator=current_user, name=form.name.data, data=parsed_extras.values
            )
            db.session.commit()

            flash("Template created successfully.", "success")
            return redirect(url_for("templates.metadata_templates"))

        flash("Error creating template.", "danger")

    return render_template(
        "templates/metadata_templates.html",
        title="Metadata templates",
        form=form,
        js_resources={"current_template": current_template, "extras": extra_metadata},
    )
