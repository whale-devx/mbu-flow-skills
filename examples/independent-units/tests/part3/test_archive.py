import json
import unittest
from pathlib import Path

from contracts.record import RecordError
from src.part3.archive import encode_line


class ContractTests(unittest.TestCase):
    def test_valid_record(self):
        fixture = json.loads(Path(__file__).with_name("fixture.json").read_bytes())
        fixture["value"] += "\nsecond line\u2028paragraph"
        fixture["measurements"] = [1.25, -3.5]
        line = encode_line(fixture)
        self.assertEqual(json.loads(line), fixture)
        self.assertTrue(line.endswith("\n"))
        self.assertEqual(line.count("\n"), 1)

    def test_nonfinite_extension_numbers_are_rejected_before_emitting_a_line(self):
        for number in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(number=number), self.assertRaises(ValueError):
                encode_line({"id": "sample", "value": "", "extra": {"samples": [number]}})

    def test_invalid_record(self):
        with self.assertRaises(RecordError) as caught:
            encode_line([])
        self.assertEqual(caught.exception.field, "record")
