import json
import unittest
from pathlib import Path

from contracts.record import RecordError
from src.part2.consumer import read_value


class ContractTests(unittest.TestCase):
    def test_valid_record(self):
        fixture = json.loads(Path(__file__).with_name("fixture.json").read_bytes())
        self.assertEqual(read_value(fixture), fixture["value"])

    def test_invalid_record(self):
        with self.assertRaises(RecordError) as caught:
            read_value({"id": "sample"})
        self.assertEqual(caught.exception.field, "value")
