# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_rank(self):
        self.assertEqual(run(E)["results"][2]["matches"][0]["id"],"demo-a")
    def test_get(self):
        self.assertEqual(run(E)["results"][3]["document"]["tags"],["health","network"])
    def test_update(self):
        d=copy.deepcopy(E);d["operations"].append(d["operations"][0]);self.assertEqual(run(d)["results"][-1]["revision"],2)
    def test_persist(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/"x.sqlite");run(E,db);self.assertEqual(run({"operations":[dict(action="get",id="demo-a")]},db)["results"][0]["document"]["revision"],1)
    def test_no_match(self):
        d=copy.deepcopy(E);d["operations"][2]["query"]="absent";self.assertEqual(run(d)["results"][2]["matches"],[])
    def test_case(self):
        d=copy.deepcopy(E);d["operations"][2]["query"]="INTERFACE";self.assertEqual(run(d)["results"][2]["matches"][0]["id"],"demo-a")
    def test_missing(self):
        self.assertIsNone(run({"operations":[dict(action="get",id="missing")]})["results"][0]["document"])
    def test_invalid(self):
        d=copy.deepcopy(E);d["operations"][2]["k"]=0;self.assertRaises(ValueError,run,d)
