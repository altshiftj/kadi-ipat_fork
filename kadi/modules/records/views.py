from uuid import uuid4

from flask import (
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
)
from flask_login import current_user, login_required

from .blueprint import bp
from .files import (
    delete_chunks,
    delete_files as _delete_files,
    edit_files as _edit_files,
    download_file as _download_file,
    get_archive_contents,
    get_or_create_file,
    get_preview_type,
    preview_file as _preview_file,
    save_chunk,
    save_file,
)
from .forms import (
    AddPermissionsForm,
    ChunkMetaForm,
    EditFileForm,
    EditRecordForm,
    LinkObjectsForm,
    NewRecordForm,
)
from .models import File, Record
from .records import create_record, search_records
from .schemas import FileSchema
from kadi.ext.db import db
from kadi.lib.conversion import dict_to_extras, extras_to_dict
from kadi.lib.exceptions import KadiFilesizeError, KadiPermissionError
from kadi.lib.flask import request_args_to_dict, url_for
from kadi.lib.common.views import add_roles, add_object_links
from kadi.lib.schemas import load_or_400
from kadi.lib.util import create_pagination
from kadi.lib.validation import validate_extras
from kadi.modules.collections.models import Collection
from kadi.modules.errors.errors import json_error_response
from kadi.modules.groups.models import Group
from kadi.modules.permissions.models import Permission, Role
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    permission_required,
)
from kadi.modules.users.models import User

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
    keys = request.form.getlist('extra_key')
    values = request.form.getlist('extra_value')
    validated_extras = validate_extras(keys, values)

    if request.method == 'POST':
        if form.validate() and validated_extras.is_valid:
            record = create_record(
                identifier=form.identifier.data,
                title=form.title.data,
                description=form.description.data,
                visibility=form.visibility.data,
                extras=extras_to_dict(validated_extras.values),
            )

            db.session.commit()
            flash('Record created successfully', 'success')
            return redirect(url_for('records.manage_files', id=record.id))

        flash('Error creating record', 'danger')

    return render_template(
        'records/new_record.html',
        title='New Record',
        form=form,
        js_resources={
            'title': form.title.data or '',
            'extras': validated_extras.values,
        },
    )

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@permission_required('update', 'record', 'id')
def edit_record(id):
    record = Record.query.get_active_or_404(id)
    form = EditRecordForm(obj=record, record=record)
    extras = dict_to_extras(record.extras)

    if request.method == 'POST':
        keys = request.form.getlist('extra_key')
        values = request.form.getlist('extra_value')
        validated_extras = validate_extras(keys, values)
        extras = validated_extras.values

        if form.validate() and validated_extras.is_valid:
            record.title = form.title.data
            record.identifier = form.identifier.data
            record.description = form.description.data
            record.visibility = form.visibility.data
            record.extras = extras_to_dict(validated_extras.values)

            db.session.add(record)
            db.session.commit()

            flash('Changes saved successfully', 'success')
            return redirect(url_for('records.view_record', id=record.id))

        flash('Error editing record', 'danger')

    return render_template(
        'records/edit_record.html',
        title='Edit',
        form=form,
        record=record,
        js_resources={
            'title': form.title.data or '',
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
        flash('Changes saved successfully', 'success')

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
        flash('Changes saved successfully', 'success')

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
            'max_filesize': current_app.config['MAX_FILESIZE'],
            'base_url': request.base_url,
            'get_files_endpoint': url_for(
                'api.get_files',
                id=record.id,
                _internal=True,
            )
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
        }
    )

@bp.route('/<int:record_id>/files/<uuid:file_id>/edit', methods=['GET', 'POST'])
@permission_required('update', 'record', 'record_id')
def edit_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    form = EditFileForm(obj=file)
    if form.validate_on_submit():
        file.name = form.name.data
        file.mimetype = form.mimetype.data
        file.description = form.description.data
        db.session.commit()
        flash('Changes saved successfully', 'success')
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

    _delete_files([file.id])
    flash('File deleted successfully', 'success')

    return redirect(url_for('records.view_record', id=record.id))

# (Most of) The view functions below should be API endpoints in the future.

@bp.route('/<int:id>/files/start')
@permission_required('update', 'record', 'id')
def start_upload(id):
    record = Record.query.get_active_or_404(id)

    return jsonify({
        'url': url_for('records.upload_file', id=record.id),
        'id': uuid.uuid4()
    }), 200

@bp.route('/<int:id>/files', methods=['POST'])
@permission_required('update', 'record', 'id')
def upload_file(id):
    record = Record.query.get_active_or_404(id)

    fsrc = request.files.get('file')
    form = ChunkMetaForm()
    if not fsrc or not form.validate():
        abort(json_error_response(400))

    total_size = record.active_files \
        .with_entities(db.func.sum(File.size)) \
        .scalar()

    # Even if the reported size is not correct the upload will fail eventually
    # because of the size mismatch, which is why this check should be enough.
    max_recordsize = current_app.config['MAX_RECORDSIZE']
    if max_recordsize and total_size + form.filesize.data > max_recordsize:
        abort(json_error_response(413))

    file = get_or_create_file(
        file_id=form.id.data,
        record=record,
        name=form.filename.data,
        size=form.filesize.data,
        chunk_count=form.chunkcount.data,
        state='uploading'
    )

    if file.state == 'uploading':
        try:
            save_chunk(file, form.chunkindex.data, fsrc)
        except (KadiFilesizeError, OSError) as e:
            _delete_files([file.id])
            abort(json_error_response(400))
    else:
        abort(json_error_response(400))

    return jsonify(), 200

@bp.route('/<int:record_id>/files/<uuid:file_id>/finish', methods=['POST'])
@permission_required('update', 'record', 'record_id')
def finish_upload(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_or_404(file_id)

    if file.record != record:
        abort(json_error_response(404))

    if file.state == 'uploading' and file.chunks.count() == file.chunk_count:
        try:
            save_file(file)
        except (KadiFilesizeError, OSError) as e:
            _delete_files([file.id])
            abort(json_error_response(400))
    else:
        abort(json_error_response(400))

    delete_chunks(file)

    schema = FileSchema(record, only=('id', 'name', 'mimetype', 'size'))
    file = schema.dump(file).data

    return jsonify({'file': file}), 200

@bp.route('/<int:record_id>/files/<uuid:file_id>/download')
@permission_required('read', 'record', 'record_id')
def download_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_or_404(file_id)

    if file.state not in ['active', 'temporary'] or file.record != record:
        abort(404)

    return _download_file(file)

@bp.route('/<int:record_id>/files/<uuid:file_id>/preview')
@permission_required('read', 'record', 'record_id')
def preview_file(record_id, file_id):
    record = Record.query.get_active_or_404(record_id)
    file = File.query.get_active_or_404(file_id)

    if file.record != record:
        abort(404)

    preview_type = get_preview_type(file)
    if preview_type == 'image':
        return _preview_file(file)
    abort(404)

@bp.route('/<int:id>/files/delete', methods=['POST'])
@permission_required('update', 'record', 'id')
def delete_files(id):
    record = Record.query.get_active_or_404(id)

    schema = FileSchema(record, many=True, only=('id',))
    data = load_or_400(schema, request.get_json())
    ids = [file['id'] for file in data]

    files = record.files.filter(File.state != 'deleted', File.id.in_(ids))
    _delete_files([file.id for file in files])

    return jsonify(), 200

@bp.route('/<int:id>/files', methods=['PATCH'])
@permission_required('update', 'record', 'id')
def edit_files(id):
    record = Record.query.get_active_or_404(id)

    schema = FileSchema(
        record, many=True, only=('id', 'name', 'mimetype', 'size'))
    data, errors = schema.load(request.get_json())
    if errors:
        files = record.active_files.all()
        return jsonify(errors), 400
    else:
        files = _edit_files(record, data)

    return jsonify({'files': schema.dump(files).data}), 200
