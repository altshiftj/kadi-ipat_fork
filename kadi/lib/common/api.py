from flask import abort, jsonify, render_template, request
from flask_login import current_user

from kadi.ext.db import db
from kadi.lib.common.objects import (
    add_object_link as _add_object_link,
    get_selected_objects as _get_selected_objects,
    remove_object_link as _remove_object_link,
)
from kadi.lib.exceptions import KadiPermissionError
from kadi.modules.errors.errors import json_error_response
from kadi.modules.permissions.permissions import (
    add_role as _add_role,
    has_permission,
    remove_role as _remove_role,
)
from kadi.modules.users.models import User

def get_selected_objects(model):
    page = request.args.get('page', 1, type=int)
    term = request.args.get('term', '')
    actions = request.args.getlist('action[]') or ['read']

    objects = _get_selected_objects(model, actions, term, page)

    results = {'results': []}
    for object in objects.items:
        results['results'].append({
            'id': object.id,
            'text': '@' + object.identifier,
            'body': render_template(
                'snippets/objects/select_object.html',
                title=object.title,
                identifier=object.identifier,
            )
        })

    results['pagination'] = {
        'more': objects.has_next
    }

    return jsonify(results), 200

def add_object_link(relationship, object):
    try:
        if _add_object_link(relationship, object):
            db.session.commit()
            return jsonify(), 201
        else:
            abort(json_error_response(409, description='Link already exists'))
    except KadiPermissionError as e:
        abort(json_error_response(403, description=str(e)))

def remove_object_link(relationship, object):
    try:
        if _remove_object_link(relationship, object):
            db.session.commit()
            return jsonify(), 204
        else:
            abort(json_error_response(404, description='Link does not exist'))
    except KadiPermissionError as e:
        abort(json_error_response(403, description=str(e)))

def add_role(subject, object, role):
    if subject == object.creator:
        abort(json_error_response(
            400,
            description="Cannot change the creator's role",
        ))

    try:
        if _add_role(subject, object.__tablename__, object.id, role):
            db.session.commit()
            return jsonify(), 201
        else:
            abort(json_error_response(409, description='Role already exists'))
    except ValueError as e:
        abort(json_error_response(400, description=str(e)))

def remove_role(subject, object):
    if subject == object.creator:
        abort(json_error_response(
            400,
            description="Cannot remove the creator's role",
        ))

    if _remove_role(subject, object.__tablename__, object.id):
        db.session.commit()
        return jsonify(), 204
    abort(json_error_response(404, description='Role does not exist'))

def change_role(subject, object, role):
    if subject == object.creator:
        abort(json_error_response(
            400,
            description="Cannot change the creator's role",
        ))

    error_code = 404
    if _remove_role(subject, object.__tablename__, object.id):
        if _add_role(subject, object.__tablename__, object.id, role):
            db.session.commit()
            return jsonify(), 200
        else:
            error_code = 400
    abort(json_error_response(error_code, description='Role does not exist'))
