"""Exercise the frozen record handoff with all three real implementations."""
import io
import json
import unittest

from contracts.record import RecordError
from src.part1.provider import make_record
from src.part2.consumer import read_value
from src.part3.archive import encode_line


class RecordHandoffTests(unittest.TestCase):
    def test_multiple_records_survive_json_lines_transport(self):
        records = [
            make_record("first", "บรรทัดแรก\nsecond line"),
            make_record("second", ""),
        ]
        records[0]["source"] = {"tags": ["demo", "fixture"], "version": 2}
        stream = io.StringIO("".join(encode_line(record) for record in records))
        decoded = [json.loads(line) for line in stream]
        self.assertEqual(decoded, records)
        self.assertEqual([read_value(record) for record in decoded],
                         ["บรรทัดแรก\nsecond line", ""])

    def test_consumer_reports_corruption_at_the_transport_boundary(self):
        original = make_record("third", "accepted")
        received = json.loads(encode_line(original))
        received["value"] = None
        with self.assertRaises(RecordError) as caught:
            read_value(received)
        self.assertEqual(caught.exception.field, "value")
