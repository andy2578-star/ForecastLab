import unittest
from free_smoke import request_payload, validate_response

class SmokeTests(unittest.TestCase):
    def test_free_only(self):
        p = request_payload()
        self.assertEqual(p['model'], 'openrouter/free')
        self.assertEqual(p['provider']['max_price'], {'prompt':0, 'completion':0, 'request':0})
        self.assertNotIn('models', p)
    def test_success(self):
        self.assertAlmostEqual(validate_response({'usage':{'cost':0},'choices':[{'message':{'content':'0.1667'}}]}), .1667)
    def test_missing_cost(self):
        with self.assertRaises(ValueError): validate_response({'choices':[]})
    def test_paid_cost(self):
        with self.assertRaises(ValueError): validate_response({'usage':{'cost':.01},'choices':[]})
    def test_wrong_prediction(self):
        with self.assertRaises(ValueError): validate_response({'usage':{'cost':0},'choices':[{'message':{'content':'0.9'}}]})

if __name__ == '__main__': unittest.main()
