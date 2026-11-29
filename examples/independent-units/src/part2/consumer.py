from contracts.record import validate_record


def read_value(record: dict) -> str:
    validate_record(record)
    return record["value"]
