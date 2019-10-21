from flask_wtf.csrf import CSRFProtect

from kadi.lib.api.blueprint import api


csrf = CSRFProtect()
csrf.exempt(api)
