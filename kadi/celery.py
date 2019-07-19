from flask.cli import load_dotenv

from kadi.app import create_app
from kadi.ext.celery import celery

# This allows us to use the same dotenv files as for flask. FLASK_ENV set as
# environment variable will still take precedence.
load_dotenv()

# Will initialize celery as well with the app configuration.
app = create_app()

# Manually push an application context to use in all background tasks.
app.app_context().push()
