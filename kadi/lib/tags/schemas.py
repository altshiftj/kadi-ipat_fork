from marshmallow.validate import Length

from .models import Tag
from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.schemas import KadiSchema, NonEmptyStr


class TagSchema(KadiSchema):
    """Schema to represent tags.

    See :class:`.Tag`.
    """

    name = NonEmptyStr(
        required=True,
        filters=[lower, normalize, strip],
        validate=[Length(max=Tag.Meta.constraints['name']['length']['max'])],
    )
