# Use flasks version as it will check if python-dotenv is actually installed.
from flask.cli import load_dotenv

from kadi.app import create_app
from kadi.ext.celery import celery

# This allows us to use the same dotenv files as for flask. FLASK_ENV set as
# environment variable will still take precedence.
load_dotenv()

# This initializes celery as well with the application config.
app = create_app()

# Manually push an application context to use in all background tasks.
app.app_context().push()
