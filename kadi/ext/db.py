from flask import abort
from flask_sqlalchemy import BaseQuery, SQLAlchemy
from sqlalchemy import MetaData


naming_convention = {
    'ix': 'ix_%(column_0_label)s',
    'uq': 'uq_%(table_name)s_%(column_0_name)s',
    'ck': 'ck_%(table_name)s_%(column_0_name)s',
    'fk': 'fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s',
    'pk': 'pk_%(table_name)s'
}


class KadiBaseQuery(BaseQuery):
    """Custom SQLAlchemy query class."""

    def get_active_or_404(self, ident, attr='state', value='active'):
        """Convenience method to get an active item or abort with 404.

        In this context active means having some state attribute set to a
        specific value.

        :param ident: The primary key value of the item.
        :param attr: (optional) The name of the state attribute.
        :param value: (optional) The value the state attribute needs for the
            item to be considered active.
        :return: The item or an error reponse with status code 404 if the item
            was not found or is inactive.
        """
        item = self.get(ident)
        if item:
            state = getattr(item, attr, None)
            if state is not None and state == value:
                return item

        abort(404)

    def active(self, attr='state', value='active'):
        """Shortcut to filter active rows for simple queries.

        In this context active means having some state attribute set to a
        specific value.

        :param attr: (optional) The name of the state attribute.
        :param value: (optional) The value the state attribute needs for the
            rows to be considered active.
        :return: The filtered query.
        """
        return self.filter_by(**{attr: value})


metadata = MetaData(naming_convention=naming_convention)
db = SQLAlchemy(metadata=metadata, query_class=KadiBaseQuery)
