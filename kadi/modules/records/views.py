from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
)
from flask_login import current_user, login_required

from .blueprint import bp
from .forms import (
    AddPermissionsForm,
    EditFileForm,
    EditRecordForm,
    LinkObjectsForm,
    NewRecordForm,
)
from .models import File, Record
from .records import create_record, search_records
from kadi.ext.db import db
from kadi.lib.conversion import strip_html
from kadi.lib.extras import (
    from_validated_extras,
    to_validated_extras,
    validate_extras,
)
from kadi.lib.db import update_object
from kadi.lib.flask import request_args_to_dict, url_for
from kadi.lib.common.views import add_roles, add_object_links
from kadi.lib.utils import create_pagination
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    permission_required,
)

@bp.route('')
@login_required
def records():
    args = request_args_to_dict(request.args, {
        'group': ([str], []),
        'mimetype': ([str], []),
        'sort': (str, 'relevance'),
        'query': (str, ''),
        'page': (int, 1),
        'group_limit': (int, 10),
        'mimetype_limit': (int, 10),
    })

    records = get_permitted_objects(current_user, 'read', 'record').active()

    groups = get_permitted_objects(current_user, 'read', 'group') \
        .active() \
        .order_by(Group.identifier)

    mimetypes = records \
        .join(Record.files) \
        .filter(File.state == 'active') \
        .distinct() \
        .order_by(File.mimetype) \
        .with_entities(File.mimetype)

    per_page = current_app.config['RESULTS_PER_PAGE']
    records, total_records = search_records(
        query=args['query'],
        groups=args['group'],
        mimetypes=args['mimetype'],
        sort=args['sort'],
        page=args['page'],
        per_page=per_page,
        records_query=records,
        groups_query=groups,
    )
    pagination = create_pagination(total_records, args['page'], per_page)

    if args['group_limit'] > 0:
        groups = groups.limit(args['group_limit'])
    else:
        args['group_limit'] = 0
    groups = [group.identifier for group in groups]

    if args['mimetype_limit'] > 0:
        mimetypes = mimetypes.limit(args['mimetype_limit'])
    else:
        args['mimetype_limit'] = 0
    mimetypes = [mimetype[0] for mimetype in mimetypes]

    return render_template(
        'records/records.html',
        title='Records',
        records=records,
        total_records=total_records,
        pages=pagination.pages,
        has_next=pagination.has_next,
        has_prev=pagination.has_prev,
        groups=groups,
        mimetypes=mimetypes,
        args=args,
    )

@bp.route('/new', methods=['GET', 'POST'])
@permission_required('create', 'record', None)
def new_record():
    form = NewRecordForm()

    validated_extras = validate_extras(zip(
        request.form.getlist('extra_key'),
        request.form.getlist('extra_value'),
        request.form.getlist('extra_unit'),
        request.form.getlist('extra_type'),
    ))

    if request.method == 'POST':
        if form.validate() and validated_extras.is_valid:
            rendered_md = request.form.get('rendered_md', '')

            record = create_record(
                identifier=form.identifier.data,
                title=form.title.data,
                description=form.description.data,
                plain_description=strip_html(rendered_md),
                visibility=form.visibility.data,
                extras=from_validated_extras(validated_extras.values),
            )
            db.session.commit()

            flash('Record created successfully.', 'success')
            return redirect(url_for('records.manage_files', id=record.id))

        flash('Error creating record.', 'danger')

    return render_template(
        'records/new_record.html',
        title='New Record',
        form=form,
        js_resources={
            'title': form.title.data or '',
            'description': form.description.data or '',
            'extras': validated_extras.values,
            'get_metadata_templates_endpoint': url_for(
                'api.get_metadata_templates',
            ),
        },
    )

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@permission_required('update', 'record', 'id')
def edit_record(id):
    record = Record.query.get_active_or_404(id)
    form = EditRecordForm(obj=record, record=record)

    extras = to_validated_extras(record.extras)

    if request.method == 'POST':
        validated_extras = validate_extras(zip(
            request.form.getlist('extra_key'),
            request.form.getlist('extra_value'),
            request.form.getlist('extra_unit'),
            request.form.getlist('extra_type'),
        ))

        extras = validated_extras.values

        if form.validate() and validated_extras.is_valid:
            rendered_md = request.form.get('rendered_md', '')

            update_object(
                record,
                title=form.title.data,
                identifier=form.identifier.data,
                description=form.description.data,
                plain_description=strip_html(rendered_md),
                visibility=form.visibility.data,
                extras=from_validated_extras(validated_extras.values),
            )
            db.session.commit()

            flash('Changes saved successfully.', 'success')
            return redirect(url_for('records.view_record', id=record.id))

        flash('Error editing record.', 'danger')

    return render_template(
        'records/edit_record.html',
        title='Edit',
        form=form,
        record=record,
        js_resources={
            'title': form.title.data,
            'description': form.description.data,
            'extras': extras,
        },
    )

@bp.route('/<int:id>')
@permission_required('read', 'record', 'id')
def view_record(id):
    record = Record.query.get_active_or_404(id)

    return render_template(
        'records/view_record.html',
        record=record,
        js_resources={
            'download_files_endpoint': url_for(
                'api.download_record_files',
                id=record.id,
            ),
            'get_files_endpoint': url_for(
                'api.get_files',
                id=record.id,
                _internal=True,
            ),
        },
    )

@bp.route('/<int:id>/links', methods=['GET', 'POST'])
@permission_required('link', 'record', 'id')
def link_objects(id):
    record = Record.query.get_active_or_404(id)

    form = LinkObjectsForm()
    if form.validate_on_submit():
        add_object_links(Group, record.groups, form.groups.data)
        add_object_links(Collection, record.collections, form.collections.data)
        db.session.commit()
        flash('Changes saved successfully.', 'success')

    return render_template(
        'records/link_objects.html',
        title='Links',
        form=form,
        record=record,
        js_resources={
            'select_collections_endpoint': url_for('api.select_collections'),
            'select_groups_endpoint': url_for('api.select_groups'),
        },
    )

@bp.route('/<int:id>/permissions', methods=['GET', 'POST'])
@permission_required('permissions', 'record', 'id')
def manage_permissions(id):
    record = Record.query.get_active_or_404(id)

    form = AddPermissionsForm()
    if form.validate_on_submit():
        add_roles(User, form.users.data, record, form.role.data)
        add_roles(Group, form.groups.data, record, form.role.data)
        db.session.commit()
        flash('Changes saved successfully.', 'success')

    return render_template(
        'records/manage_permissions.html',
        title='Permissions',
        form=form,
        record=record,
        js_resources={
            'select_users_endpoint': url_for('api.select_users'),
            'select_groups_endpoint': url_for('api.select_groups'),
            'get_record_roles_endpoint': url_for('api.get_record_roles'),
        },
    )

@bp.route('/<int:id>/files')
@permission_required('update', 'record', 'id')
def manage_files(id):
    record = Record.query.get_active_or_404(id)
    return render_template(
        'records/manage_files.html',
        title='Files',
        record=record,
        js_resources={
            'get_files_endpoint': url_for(
                'api.get_files',
                id=record.id,
                _internal=True,
            ),
            'new_file_endoint': url_for('api.new_file', id=record.id),
            'edit_files_endpoint': url_for('api.edit_files', id=record.id),
            'delete_files_endpoint': url_for('api.delete_files', id=record.id),
        },
    )

@bp.route('/<int:record_id>/files/<uuid:file_id>')
@permission_required('read', 'record', 'record_id')
def view_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    return render_template(
        'records/view_file.html',
        record=record,
        file=file,
        js_resources={
            'get_file_preview_endpoint': url_for(
                'api.get_file_preview',
                record_id=record.id,
                file_id=file.id,
            )
        },
    )

@bp.route('/<int:record_id>/files/<uuid:file_id>/edit',
          methods=['GET', 'POST'])
@permission_required('update', 'record', 'record_id')
def edit_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    form = EditFileForm(obj=file)
    if form.validate_on_submit():
        update_object(
            file,
            name=form.name.data,
            mimetype=form.mimetype.data,
            description=form.description.data,
        )
        db.session.commit()

        flash('Changes saved successfully.', 'success')
        return redirect(
            url_for(
                'records.view_file',
                record_id=record.id,
                file_id=file.id,
            )
        )

    return render_template(
        'records/edit_file.html',
        title='Edit',
        form=form,
        record=record,
        file=file,
    )

@bp.route('/<int:record_id>/files/<uuid:file_id>/delete', methods=['POST'])
@permission_required('update', 'record', 'record_id')
def delete_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    file.delete()
    db.session.commit()

    flash('File deleted successfully.', 'success')
    return redirect(url_for('records.view_record', id=record.id))
