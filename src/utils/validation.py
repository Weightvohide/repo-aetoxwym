from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class ValidationRule:
    """A single field validation rule.

    Args:
        field: Name of the field to validate.
        required: Whether the field must be present.
        field_type: Expected type(s) of the field value.
        min_length: Minimum length for strings/lists.
        min_value: Minimum value for numeric fields.
        custom: A callable that returns an error message or None.
    """
    field: str
    required: bool = True
    field_type: Optional[type | tuple] = None
    min_length: Optional[int] = None
    min_value: Optional[float] = None
    custom: Optional[Any] = None


def validate_fields(data: dict, rules: list[ValidationRule]) -> list[str]:
    """Validate data against a list of rules. Returns a list of error messages."""
    errors = []
    for rule in rules:
        value = data.get(rule.field)

        if rule.required and not value:
            errors.append(f"{rule.field} is required")
            continue

        if value is None:
            continue

        if rule.field_type and not isinstance(value, rule.field_type):
            type_name = (
                rule.field_type.__name__
                if isinstance(rule.field_type, type)
                else str(rule.field_type)
            )
            errors.append(f"{rule.field} must be a {type_name}")
            continue

        if rule.min_length is not None and hasattr(value, "__len__"):
            if len(value) < rule.min_length:
                errors.append(
                    f"{rule.field} must be at least {rule.min_length} characters"
                )
                continue

        if rule.min_value is not None and isinstance(value, (int, float)):
            if value <= rule.min_value:
                errors.append(f"{rule.field} must be greater than {rule.min_value}")
                continue

        if rule.custom:
            error = rule.custom(value)
            if error:
                errors.append(error)

    return errors
