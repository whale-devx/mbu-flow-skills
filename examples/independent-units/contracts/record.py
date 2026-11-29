"""Frozen example contract for records exchanged by the three units."""


class RecordError(ValueError):
    def __init__(self, field: str):
        self.field = field
        super().__init__(f"Invalid record field: {field}")


def validate_record(record: object) -> None:
    """Require a mapping with string id and value fields. Allow extension fields."""
    if not isinstance(record, dict):
        raise RecordError("record")
    for field in ("id", "value"):
        if not isinstance(record.get(field), str):
            raise RecordError(field)
