from jinja2 import Markup
from markdown import markdown


def strip(string):
    if string is not None:
        string = string.strip()
    return string


def normalize(string):
    if string is not None:
        string = ' '.join(string.split())
    return string


def lower(string):
    if string is not None:
        string = string.lower()
    return string


def replace_newlines(string, old='\r\n', new='\n'):
    if string is not None:
        string = string.replace(old, new)
    return string


def strip_markdown(string):
    if string is not None:
        # First, escape the string to preserve manually entered HTML.
        string = Markup.escape(string)
        # Second, render markdown tags.
        string = markdown(string)
        # Third, strip resulting HTML tags, newlines and normalize whitespace.
        # May not strip all tags, since some allowed (i.e. rendered) tags are
        # not standard markdown and therefore not included in the library.
        string = Markup.striptags(string)
        # Finally, undo the first step by unescaping.
        string = Markup.unescape(string)
    return string


def to_primitive_type(value):
    if value is not None and not isinstance(value, (str, int, float, bool)):
        value = str(value)
    return value
