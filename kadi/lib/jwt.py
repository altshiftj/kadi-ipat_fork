from time import time

from flask import current_app
from jwt import decode, encode
from jwt.exceptions import InvalidTokenError


def encode_jwt(payload, expires_in=None):
    """Encode a given payload inside a JSON web token.

    :param payload: The payload to encode as dictionary.
    :param expires_in: (optional) The time in seconds that the token should
        expire in.
    :return: The encoded JWT as string.
    """
    if expires_in is not None:
        payload['exp'] = time() + expires_in

    return encode(
        payload,
        current_app.config['SECRET_KEY'],
        algorithm='HS256',
    ).decode('utf-8')


def decode_jwt(token):
    """Decode a given JSON web token.

    :param token: The token to decode as string.
    :return: The decoded payload dictionary or ``None`` if the token was
        invalid.
    """
    try:
        return decode(
            token,
            current_app.config['SECRET_KEY'],
            algorithm='HS256',
        )
    except InvalidTokenError:
        return None
