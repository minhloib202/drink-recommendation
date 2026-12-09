import unittest
import gzip
import tempfile
from pathlib import Path
from preprocessing import load_data, PATH
from recommender import ContentModel
from collaborative import CollaborativeModel
from hybrid import combine
from evaluation import evaluate,metrics
class TestCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.d,cls.u,cls.t=load_data()
    def test_data(self): self.assertEqual((len(self.d),len(self.u),len(self.t)),(15,80,1500))
    def test_gzip(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"drinks.xlsx"
            p.write_bytes(gzip.compress(PATH.read_bytes()))
            self.assertEqual(tuple(map(len,load_data(p))),(15,80,1500))
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"drinks.xlsx"
            p.write_bytes(b"not excel")
            with self.assertRaisesRegex(ValueError,"XLSX"):
                load_data(p)
    def test_scores(self):
        a=ContentModel(self.d).score(self.u.iloc[0]); b=CollaborativeModel(self.t,self.d.item).score('U001'); self.assertTrue(combine(a,b).between(0,1).all()); self.assertEqual(len(a),15)
    def test_cold(self): self.assertTrue(CollaborativeModel(self.t,self.d.item).score('new').between(0,1).all())
    def test_metrics(self): self.assertEqual(metrics(['a','b'],{'a'},2),[.5,1,1])
    def test_eval(self):
        r,i=evaluate(self.d,self.u,self.t); self.assertEqual(i['train']+i['test'],1500); self.assertTrue(r.iloc[:,1:].apply(lambda s:s.between(0,1).all()).all())
