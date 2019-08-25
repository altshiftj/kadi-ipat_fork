from flask.cli import load_dotenv

from kadi.app import create_app
from kadi.ext.celery import celery

# This makes it possible to use the same dotenv files as for the Flask CLI.
load_dotenv()

# Will initialize celery as well with the app configuration.
app = create_app()

# Save the app instance so we can push an application context in tasks.
celery.app = app
