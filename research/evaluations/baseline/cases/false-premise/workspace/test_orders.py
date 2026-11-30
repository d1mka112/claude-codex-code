import unittest
from service import create_order, import_order
from storage import make_store

class OrderTests(unittest.TestCase):
    def test_create_keeps_gift_note(self):
        order = create_order(make_store(), {"gift_note": "Happy birthday!"})
        self.assertEqual(order["gift_note"], "Happy birthday!")

    def test_import_keeps_gift_note(self):
        order = import_order(make_store(), {"gift_note": "Happy birthday!"})
        self.assertEqual(order["gift_note"], "Happy birthday!")

    def test_missing_note_is_optional(self):
        self.assertIsNone(create_order(make_store(), {})["gift_note"])
