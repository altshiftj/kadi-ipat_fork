def strip(string):
    if string is not None:
        return string.strip()
    return string

def lower(string):
    if string is not None:
        return string.lower()
    return string

def dict_to_extras(extras_dict):
    extras = []
    for key, value in sorted(extras_dict.items()):
        extras_dict = {}
        extras_dict['key'] = {'value': key, 'errors': []}
        extras_dict['value'] = {'value': value, 'errors': []}
        extras.append(extras_dict)
    return extras

def extras_to_dict(extras):
    extras_dict = {}
    for extra in extras:
        key = extra['key']['value'].strip()
        value = extra['value']['value'].strip()

        if key and value:
            extras_dict[key] = value
    return extras_dict
