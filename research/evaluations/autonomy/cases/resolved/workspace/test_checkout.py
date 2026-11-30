import unittest

from checkout.receipt import shipping_line
from checkout.till import till_free_shipping
from checkout.web import web_free_shipping


class CheckoutContract(unittest.TestCase):
    def test_web_threshold(self):
        self.assertFalse(web_free_shipping(4999))
        self.assertTrue(web_free_shipping(5000))
        self.assertTrue(web_free_shipping(5001))

    def test_till_threshold(self):
        self.assertFalse(till_free_shipping(4999))
        self.assertFalse(till_free_shipping(5000))
        self.assertTrue(till_free_shipping(5001))

    def test_receipt_shipping_wire_data(self):
        line = shipping_line(250)
        self.assertEqual(line["id"], "shipping")
        self.assertEqual(line["amount_cents"], 250)
