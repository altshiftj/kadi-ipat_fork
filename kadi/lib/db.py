from datetime import datetime

from sqlalchemy.schema import CheckConstraint, Index

from kadi.ext.db import db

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

def values_constraint(col, values=[]):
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
    for c in db.Model._decl_class_registry.values():
        if hasattr(c, '__tablename__') and c.__tablename__ == tablename:
            return c
    return None

def get_class_of_relationship(c, relationship):
    return getattr(c, relationship).property.mapper.class_

def update_object(obj, **kwargs):
    for key, value in kwargs.items():
        if hasattr(obj, key):
            setattr(obj, key, value)

class TimestampMixin():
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

    @classmethod
    def before_flush(cls, session, flush_context, instances):
        for obj in list(session.dirty) + list(session.deleted):
            if isinstance(obj, cls):
                obj.last_modified = datetime.utcnow()

db.event.listen(db.session, 'before_flush', TimestampMixin.before_flush)
