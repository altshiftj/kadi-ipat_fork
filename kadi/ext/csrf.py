from flask_wtf.csrf import CSRFProtect

from kadi.api.blueprint import api


csrf = CSRFProtect()
csrf.exempt(api)
