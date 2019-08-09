from jinja2.filters import do_striptags

def strip(string):
    if string is not None:
        return string.strip()
    return string

def lower(string):
    if string is not None:
        return string.lower()
    return string

def strip_html(string):
    if string is not None:
        return do_striptags(string)
    return string
