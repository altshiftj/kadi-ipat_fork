from flask import Blueprint


bp = Blueprint('groups', __name__, template_folder='templates')


from . import views # pylint: disable=unused-import
