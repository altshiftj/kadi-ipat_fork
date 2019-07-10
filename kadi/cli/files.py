import shutil

import click
from flask import current_app
from flask.cli import with_appcontext

def _onerror(function, path, excinfo):
    print('Error deleting {}: {}'.format(path, str(excinfo[1])))

@click.group()
def files():
    """Utility commands for managing local files."""

@files.command()
@click.option('--i-am-sure', is_flag=True)
@with_appcontext
def clean(i_am_sure):
    """Remove all files in the configured storage paths."""

    storage_path = current_app.config['STORAGE_PATH']
    image_path = current_app.config['IMAGE_PATH']

    if not i_am_sure:
        print('Warning: This will remove all data in {} and {}. If you are' \
              ' sure you want to do this, use the flag --i-am-sure.' \
              .format(storage_path, image_path))
        return

    shutil.rmtree(storage_path, onerror=_onerror)
    shutil.rmtree(image_path, onerror=_onerror)
    print('Storage cleaned')
