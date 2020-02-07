from marshmallow.validate import Length

from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.schemas import KadiSchema, NonEmptyStr

from .models import Tag


class TagSchema(KadiSchema):
    """Schema to represent tags.

    See :class:`.Tag`.
    """

    name = NonEmptyStr(
        required=True,
        filters=[lower, normalize, strip],
        validate=[Length(max=Tag.Meta.constraints['name']['length']['max'])],
    )
