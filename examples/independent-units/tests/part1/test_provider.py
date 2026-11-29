import json
import unittest
from pathlib import Path

from contracts.record import RecordError
from src.part1.provider import make_record


class ContractTests(unittest.TestCase):
    def test_valid_record(self):
        fixture = json.loads(Path(__file__).with_name("fixture.json").read_bytes())
        self.assertEqual(make_record(fixture["id"], fixture["value"]), fixture)

    def test_invalid_record(self):
        with self.assertRaises(RecordError) as caught:
            make_record(7, "hello")
        self.assertEqual(caught.exception.field, "id")
