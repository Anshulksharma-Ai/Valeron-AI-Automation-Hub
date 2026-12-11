import tempfile, unittest, json, time
from pathlib import Path
from valeron.cloud_daily import extract
class CloudDailyTest(unittest.TestCase):
    def test_real_output_shape(self):
        data={"data":{"resultData":{"runData":{"Limit":[{"data":{"main":[[{"json":{"title":"Example","objectID":"123","created_at_i":time.time()-60}}]]}}]}}}}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"result.json"; p.write_text("startup\n"+json.dumps(data))
            self.assertEqual(extract(p)[0]["source_url"],"https://news.ycombinator.com/item?id=123")
    def test_empty_output_fails(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"result.json"; p.write_text("{}")
            with self.assertRaises(RuntimeError): extract(p)
