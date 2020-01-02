from flask import abort
from flask_sqlalchemy import BaseQuery, SQLAlchemy
from sqlalchemy import MetaData


convention = {
    'ix': 'ix_%(column_0_label)s',
    'uq': 'uq_%(table_name)s_%(column_0_name)s',
    'ck': 'ck_%(table_name)s_%(column_0_name)s',
    'fk': 'fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s',
    'pk': 'pk_%(table_name)s'
}


class KadiBaseQuery(BaseQuery):
    def get_active_or_404(self, ident, key='state', value='active'):
        item = self.get(ident)
        if item:
            state = getattr(item, key, None)
            if state is not None and state == value:
                return item
        abort(404)

    def active(self, key='state', value='active'):
        """Shortcut to filter active rows for simple queries."""
        kwargs = {key: value}
        return self.filter_by(**kwargs)


metadata = MetaData(naming_convention=convention)
db = SQLAlchemy(metadata=metadata, query_class=KadiBaseQuery)
