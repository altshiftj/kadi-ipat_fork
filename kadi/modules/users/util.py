from flask import current_app

def get_provider_config(provider):
    return current_app.config['AUTH_PROVIDERS'].get(provider)

def registration_allowed():
    config = get_provider_config('local')
    return config and config.get('allow_registration')

def email_confirmation_required():
    config = get_provider_config('local')
    return config and config.get('email_confirmation_required')
