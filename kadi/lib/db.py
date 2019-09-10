from datetime import datetime

from sqlalchemy.schema import CheckConstraint, Index
from sqlalchemy.orm.properties import ColumnProperty, RelationshipProperty

from kadi.ext.db import db

class TimestampMixin:
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    last_modified = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    @staticmethod
    def before_update(mapper, connection, target):
        # Do not include changes to relationships for now.
        if db.session.is_modified(target, False):
            target.last_modified = datetime.utcnow()

db.event.listen(
    TimestampMixin,
    'before_update',
    TimestampMixin.before_update,
    propagate=True,
)

def update_object(obj, **kwargs):
    for key, value in kwargs.items():
        if hasattr(obj, key):
            setattr(obj, key, value)

def generate_constraints(constraints):
    _constraints = []
    for col, constraint in constraints.items():
        for name, args in constraint.items():
            if name == 'length':
                _constraints.append(length_constraint(
                    col,
                    min=args.get('min'),
                    max=args.get('max'),
                ))
            elif name == 'values':
                _constraints.append(values_constraint(
                    col,
                    values=args,
                ))
            elif name == 'range':
                _constraints.append(range_constraint(
                    col,
                    min=args.get('min'),
                    max=args.get('max'),
                ))
    return tuple(_constraints)

def length_constraint(col, min=None, max=None):
    """Returns a CheckContraint instance for a column.

    :param col: String with the name of the column.
    :param min: Minimum length.
    :param max: Maximum length.
    :return: CheckContraint instance.
    """
    constraint = ''
    if min is not None:
        constraint += 'char_length({}) >= {}'.format(col, min)

    if max is not None:
        if min is not None:
            constraint += ' AND '
        constraint += 'char_length({}) <= {}'.format(col, max)

    return CheckConstraint(constraint, name='ck_{}_length'.format(col))

def values_constraint(col, values=None):
    values = values if values is not None else []
    values = ', '.join("'{}'".format(value) for value in values)

    return CheckConstraint(
        '{col} IN ({values})'.format(col=col, values=values),
        name='ck_{}_values'.format(col),
    )

def range_constraint(col, min=None, max=None):
    constraint = ''

    if min is not None:
        constraint += '{} >= {}'.format(col, min)

    if max is not None:
        if min is not None:
            constraint += ' AND '
        constraint += '{} <= {}'.format(col, max)

    return CheckConstraint(constraint, name='ck_{}_range'.format(col))

def composite_index(*cols):
    return Index('ix_' + '_'.join(cols), *cols)

def get_class_by_tablename(tablename):
    """Returns a class reference mapped to a table.

    :param tablename: String with the name of the table.
    :return: Class reference or None.
    """
    for model in db.Model._decl_class_registry.values():
        if (hasattr(model, '__tablename__')
                and model.__tablename__ == tablename):
            return model
    return None

def get_class_of_relationship(model, attr):
    return getattr(model, attr).property.mapper.class_

def is_column(model, attr):
    return isinstance(getattr(model, attr).property, ColumnProperty)

def is_relationship(model, attr):
    return isinstance(getattr(model, attr).property, RelationshipProperty)

def is_many_relationship(model, attr):
    if not is_relationship(model, attr):
        return False
    return getattr(model, attr).property.uselist

def get_column_type(model, attr):
    if is_column(model, attr):
        return getattr(model, attr).property.columns[0].type
    return None
