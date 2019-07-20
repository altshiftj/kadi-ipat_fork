from flask import current_app

def get_provider_config(provider):
    return current_app.config['AUTH_PROVIDERS'].get(provider)

def get_default_system_role(provider):
    config = get_provider_config(provider)
    if config:
        return config.get('default_system_role')
    return None

def registration_allowed():
    config = get_provider_config('local')
    return config is not None and config.get('allow_registration', False)

def email_confirmation_required():
    config = get_provider_config('local')
    return (config is not None
        and config.get('email_confirmation_required', False))
