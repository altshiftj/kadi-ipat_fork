from time import time

from flask import current_app
from jwt import decode, encode
from jwt.exceptions import InvalidTokenError


def encode_jwt(payload, expires_in=None):
    if expires_in is not None:
        payload['exp'] = time() + expires_in

    return encode(
        payload,
        current_app.config['SECRET_KEY'],
        algorithm='HS256',
    ).decode('utf-8')


def decode_jwt(token):
    try:
        return decode(
            token,
            current_app.config['SECRET_KEY'],
            algorithm='HS256',
        )
    except InvalidTokenError:
        return None
