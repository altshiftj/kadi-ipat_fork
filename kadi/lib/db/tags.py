from marshmallow.validate import Length

from kadi.ext.db import db
from kadi.lib.db.utils import generate_constraints
from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.schemas import KadiSchema, NonEmptyStr
from kadi.lib.utils import SimpleReprMixin

class Tag(SimpleReprMixin, db.Model):

    class Meta():
        representation = ['id', 'name']

        constraints = {
            'name': {'length': {'max': 50}},
        }

    __tablename__ = 'tag'
    __table_args__ = generate_constraints(Meta.constraints)


    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    name = db.Column(
        db.Text,
        nullable=False,
    )

    records = db.relationship(
        'Record',
        secondary='record_tag',
        lazy='dynamic',
        back_populates='tags',
    )

    collections = db.relationship(
        'Collection',
        secondary='collection_tag',
        lazy='dynamic',
        back_populates='tags',
    )

    @classmethod
    def create(cls, name=None):
        tag = cls(name=name)
        db.session.add(tag)
        return tag

    @classmethod
    def tag_object(cls, obj, names):
        # Disable autoflush to create a single revision.
        with db.session.no_autoflush:
            to_remove = []
            for tag in obj.tags:
                if tag.name not in names:
                    obj.tags.remove(tag)

            for name in names:
                tag = cls.query.filter_by(name=name).first()
                if not tag:
                    tag = cls.create(name)

                if tag not in obj.tags:
                    obj.tags.append(tag)

        # Remove orphaned tags.
        cls.query.filter(
            db.and_(
                db.not_(Tag.records.any()),
                db.not_(Tag.collections.any()),
            )
        ).delete(synchronize_session='fetch')

class TagSchema(KadiSchema):

    name = NonEmptyStr(
        required=True,
        filters=[lower, normalize, strip],
        validate=[Length(max=Tag.Meta.constraints['name']['length']['max'])],
    )
