from datetime import datetime

from flask_wtf import FlaskForm
from sqlalchemy import select
from wtforms.validators import DataRequired, ValidationError, NumberRange
from wtforms import (
        StringField,
        BooleanField,
        IntegerField,
        SubmitField,
        DateTimeLocalField,
        SelectField
)

from app.extensions import db
from app.models.publish import Topic


class TopicForm(FlaskForm):
    """Form for Flask. Used for creating new MQTT topics.
    """
    name = StringField("Name", validators=[DataRequired()])
    submit = SubmitField("Create", render_kw={"class":"btn-full"})

    def validate_name(form, field):
        """Custom validator to ensure topic names are unique.

        :raises ValidationError: The chosen topic name already exists
        """
        query = select(Topic).where(Topic.name == field.data)
        topic = db.session.scalar(query)
        if topic is not None:
            raise ValidationError("Topic name already exists.")


class ManualForm(FlaskForm):
    """Form for Flask. Used for publishing data manually.
    """
    message = IntegerField("Message", validators=[NumberRange(min=0)])
    submit = SubmitField("Publish", render_kw={"class":"btn-full"})


class AutomateForm(FlaskForm):
    """Form for Flask. Used for changing automation settings.
    """
    enable = BooleanField("Enable")
    start = DateTimeLocalField("Start", validators=[DataRequired()])
    intervalHours = IntegerField(
        "Interval (Hours)", validators=[DataRequired()])
    modeChoices = [("default", "Default Interval"),
                   ("sunrise", "Sunrise"),
                   ("sunset", "Sunset")]
    mode = SelectField(
        "Mode", choices=modeChoices, validators=[DataRequired()])
    message = IntegerField("Message", validators=[DataRequired()])
    submit = SubmitField("Save", render_kw={"class":"btn-full"})

    def validate_start(form, field):
        """Custom validator to ensure the start date is a future date when
        being enabled.

        :raises ValidationError: The start date must be in the future
        """
        if field.data < datetime.now() and form.enable.data:
            raise ValidationError("The start date must be in the future.")

    def validate_intervalHours(form, field):
        """Custom validator to ensure atleast 24 hours are given for the
        interval when sunrise or sunset mode is used.

        :raises ValidationError: The interval must be atleast 24 hours when
        using sunrise or sunset mode.
        """
        if (field.data < 24 and
                (form.mode.data == "sunrise" or form.mode.data == "sunset")):
            raise ValidationError("""The interval must be atleast 24 hours when
            using sunrise or sunset mode.""")
