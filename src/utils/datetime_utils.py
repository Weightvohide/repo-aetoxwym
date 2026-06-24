from datetime import datetime


ISO_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def format_datetime_fields(record: dict, fields: list[str]) -> dict:
    """Format datetime fields in a record to ISO 8601 strings.

    Modifies the record in place and returns it for convenience.
    """
    for field in fields:
        value = record.get(field)
        if isinstance(value, datetime):
            record[field] = value.strftime(ISO_FORMAT)
    return record
