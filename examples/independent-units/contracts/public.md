# Frozen record v1

A JSON object has string fields `id` and `value`. Consumers may receive additional
JSON fields. Invalid input raises `RecordError` with the offending field name.
The plan pins the [executable contract](record.py).
