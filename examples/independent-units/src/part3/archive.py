import json

from contracts.record import validate_record


def encode_line(record: dict) -> str:
    validate_record(record)
    return json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n"
