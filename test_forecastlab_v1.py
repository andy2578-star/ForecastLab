import unittest
from unittest.mock import patch
from datetime import datetime, timezone, timedelta
from forecastlab_v1 import (
    candidates, news_query, clean_news, fetch_news, make_payload,
    aggregate, brier, Budget, MAX_AI_CALLS, MAX_QUESTIONS
)
from readonly_forecast import parse_response

NOW=datetime(2026,12,15,12,tzinfo=timezone.utc)

def post(pid=1,status="open",kind="binary",close=None):
    return {"id":pid,"question":{"id":pid+100,"status":status,"type":kind,
        "title":"Will the UK economy grow?", "resolution_criteria":"Official release",
        "scheduled_close_time":(close or NOW+timedelta(days=1)).isoformat()}}

def response(content="0.7",cost=0):
    return {"usage":{"cost":cost},"choices":[{"message":{"content":content},"finish_reason":"stop"}]}

class EngineTests(unittest.TestCase):
    def test_select_open_binary(self):
        data={"results":[post(1),post(2,"closed"),post(3,kind="numeric"),post(4,close=NOW),post(5)]}
        self.assertEqual([p for p,q in candidates(data,NOW)],[1,5])

    def test_dedup_and_cap(self):
        data={"results":[post(1),post(1),post(2),post(3)]}
        self.assertEqual([p for p,q in candidates(data,NOW)],[1,2])
        self.assertEqual(MAX_QUESTIONS,2)

    def test_news_query(self):
        q=news_query("Will the Bank of England cut interest rates?")
        self.assertTrue(q.endswith("sourcelang:english"))
        self.assertNotIn("Will",q)
        self.assertIsNone(news_query("Will it?"))

    def test_news_filters(self):
        a={"title":"Economic growth reported","url":"https://example.org/a","seendate":"20261214T120000Z"}
        future={**a,"title":"Future","seendate":"20261216T120000Z"}
        unsafe={**a,"title":"Unsafe","url":"file:///etc/passwd"}
        stale={**a,"title":"Old","seendate":"20261001T120000Z"}
        out=clean_news({"articles":[a,a,future,unsafe,stale]},NOW)
        self.assertEqual(len(out),1)
        self.assertEqual(out[0]["domain"],"example.org")

    @patch("forecastlab_v1.request",side_effect=TimeoutError)
    def test_news_outage(self,_):
        self.assertEqual(fetch_news("Bank England rates",NOW)[0],[])

    def test_free_only_both_roles(self):
        for role in ("outside","inside"):
            p=make_payload(post()["question"],[],role,NOW)
            self.assertEqual(p["model"],"openrouter/free")
            self.assertEqual(p["provider"]["max_price"],{"prompt":0,"completion":0,"request":0})
            self.assertNotIn("models",p)

    def test_ensemble_symmetry(self):
        self.assertAlmostEqual(aggregate(.9,.1,True),.5)
        self.assertAlmostEqual(aggregate(.8,.6,True),1-aggregate(.2,.4,True))
        self.assertGreater(aggregate(.8,.8,True),aggregate(.8,.8,False))
        self.assertLess(aggregate(.99,.99,True),.99)

    def test_invalid_probabilities(self):
        for bad in (-.1,1.2,float("nan"),True):
            with self.assertRaises(ValueError): aggregate(bad,.5,True)

    def test_brier(self):
        self.assertAlmostEqual(brier(.8,1),.04)
        self.assertEqual(brier(.5,0),.25)
        with self.assertRaises(ValueError): brier(1.2,1)

    @patch("forecastlab_v1.request",return_value=response())
    def test_budget_cap(self,mock):
        b=Budget()
        for _ in range(MAX_AI_CALLS):
            b.call("fake",post()["question"],[],"outside",NOW)
        with self.assertRaises(RuntimeError):
            b.call("fake",post()["question"],[],"inside",NOW)
        self.assertEqual(mock.call_count,MAX_AI_CALLS)

    @patch("forecastlab_v1.request",return_value=response(cost=.01))
    def test_cost_fail_closed(self,_):
        b=Budget()
        with self.assertRaises(ValueError): b.call("fake",post()["question"],[],"outside",NOW)
        self.assertEqual(b.used,1)

    def test_no_missing_cost(self):
        with self.assertRaises(ValueError):
            parse_response({"choices":[{"message":{"content":"0.7"}}]})

if __name__=="__main__": unittest.main()
