from flask_wtf import FlaskForm
from wtforms import SubmitField
from wtforms.validators import DataRequired, Length

from kadi.lib.forms import LFTextAreaField

class FeedbackForm(FlaskForm):

    feedback = LFTextAreaField(
        'Feedback',
        validators=[
            DataRequired(),
            Length(max=10000),
        ],
    )

    submit = SubmitField('Submit feedback')
