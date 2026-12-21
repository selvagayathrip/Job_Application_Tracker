
from marshmallow import (
    Schema,
    fields,
    validate,
    validates,
    ValidationError
)
from datetime import date


class ApplicationSchema(Schema):

    company = fields.String(
        required=True,
        validate=validate.Length(
            min=1,
            error="Company name cannot be empty"
        )
    )

    role = fields.String(
        required=True,
        validate=validate.Length(min=1)
    )

    user_id = fields.Integer(required=True)

    status = fields.String(
        required=False,
        validate=validate.OneOf([
            "APPLIED",
            "PHONE_SCREEN",
            "INTERVIEW",
            "OFFER",
            "REJECTED"
        ])
    )

    applied_date = fields.Date(
        required=False,
        allow_none=True
    )
    interview_at = fields.DateTime(
        required=False,
        allow_none=True
        )

    notes = fields.String(
        required=False,
        allow_none=True
    )
    @validates("company")
    def validate_company(self, value, **kwargs):  
        if not value.strip():
            raise ValidationError(
                "Company name cannot be empty"
                )


    @validates("applied_date")
    def validate_applied_date(self, value, **kwargs):
        if value and value > date.today():
            raise ValidationError(
                "Application date cannot be in the future"
            )
