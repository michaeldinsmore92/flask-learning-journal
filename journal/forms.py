"""The forms you fill in, with error messages written for people."""
import datetime

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    IntegerField,
    PasswordField,
    StringField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    InputRequired,
    Length,
    NumberRange,
    ValidationError,
)

from .text import split_tags


class WholeNumberField(IntegerField):
    """A number box that explains itself when someone types letters."""

    def process_formdata(self, valuelist):
        self.data = None
        if valuelist and valuelist[0].strip():
            try:
                self.data = int(valuelist[0])
            except ValueError:
                raise ValueError("Use a whole number, like 45.")


class EntryForm(FlaskForm):
    title = StringField(
        "Title",
        validators=[
            DataRequired("Give your entry a title."),
            Length(max=120, message="Keep the title under 120 characters."),
        ],
    )
    learned_on = DateField(
        "Date",
        default=datetime.date.today,
        validators=[DataRequired("Pick the date you learned this.")],
    )
    minutes = WholeNumberField(
        "Minutes spent",
        description="For example, 90 for an hour and a half.",
        validators=[
            InputRequired("Enter how many minutes you spent, like 45."),
            NumberRange(min=1, max=1440, message="Use a number from 1 to 1440."),
        ],
    )
    what_i_learned = TextAreaField(
        "What I learned",
        description="Markdown works here: **bold**, lists, links, and code.",
        validators=[DataRequired("Write a few words about what you learned.")],
    )
    resources = TextAreaField(
        "Resources to remember",
        description="Optional. Links, books, or videos. One per line is easiest.",
    )
    tags = StringField(
        "Tags",
        description="Optional. Separate tags with commas, like: python, flask.",
    )

    def validate_learned_on(self, field):
        if field.data and field.data > datetime.date.today():
            raise ValidationError("That date is in the future. Pick today or earlier.")

    def validate_tags(self, field):
        names = split_tags(field.data)
        if len(names) > 10:
            raise ValidationError("Use 10 tags or fewer.")


class LoginForm(FlaskForm):
    username = StringField(
        "Username", validators=[DataRequired("Enter your username.")]
    )
    password = PasswordField(
        "Password", validators=[DataRequired("Enter your password.")]
    )
    remember = BooleanField("Keep me logged in on this computer")


class ConfirmForm(FlaskForm):
    """An empty form. It only carries the security token for delete and log out."""
