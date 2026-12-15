import unittest
from readonly_forecast import select_question, payload, parse_response

class DryRunTests(unittest.TestCase):
    def test_select(self):
        q={"status":"open","type":"binary","title":"Test","resolution_criteria":"Criteria"}
        self.assertEqual(select_question({"results":[{"id":1,"question":q}]}),(1,q))
    def test_reject_closed(self):
        with self.assertRaises(ValueError):
            select_question({"results":[{"id":1,"question":{"status":"closed","type":"binary"}}]})
    def test_cost_guard(self):
        p=payload({"title":"Test"})
        self.assertEqual(p["model"],"openrouter/free")
        self.assertEqual(p["provider"]["max_price"],{"prompt":0,"completion":0,"request":0})
        self.assertNotIn("models",p)
    def test_parse(self):
        self.assertEqual(parse_response({"usage":{"cost":0},"choices":[{"message":{"content":"0.75"}}]}),.75)
    def test_reject_paid(self):
        with self.assertRaises(ValueError): parse_response({"usage":{"cost":.01}})
    def test_reject_missing_cost(self):
        with self.assertRaises(ValueError): parse_response({})
    def test_reject_bad_output(self):
        with self.assertRaises(ValueError): parse_response({"usage":{"cost":0},"choices":[{"message":{"content":"2"}}]})

    def test_labelled_probability(self):
        self.assertEqual(parse_response({"usage":{"cost":0},"choices":[{"message":{"content":"Probability: 0.62"}}]}),.62)
    def test_empty_answer(self):
        with self.assertRaisesRegex(ValueError,"Empty model answer"):
            parse_response({"usage":{"cost":0},"choices":[{"message":{"content":None}}]})
    def test_truncated_answer(self):
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            parse_response({"usage":{"cost":0},"choices":[{"finish_reason":"length","message":{"content":"0.5"}}]})
    def test_multiple_numbers(self):
        with self.assertRaises(ValueError):
            parse_response({"usage":{"cost":0},"choices":[{"message":{"content":"0.2 or 0.8"}}]})

if __name__=="__main__": unittest.main()
