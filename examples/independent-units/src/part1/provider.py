from contracts.record import validate_record


def make_record(identifier: str, value: str) -> dict:
    record = {"id": identifier, "value": value}
    validate_record(record)
    return record
