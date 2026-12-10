import unittest
import pandas as pd
import numpy as np
from v16_fallback import SOS,select_scores

class FallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.box=pd.read_csv("model/team_box.csv",dtype={"team":str,"game":str,"opponent":str})
        cls.audit=pd.read_csv("model/v16_experiment.csv",dtype={"game":str})
        cls.day=cls.audit.date.max()
        cls.sos=SOS(cls.box,cls.day)
        cls.slate=cls.box[cls.box.date==cls.day]
        cls.league={"adj_oe":105,"adj_de":105,"adj_tempo":69}
    def test_missing_slate_parity(self):
        n=0
        for gid,g in self.slate.groupby("game"):
            ref=self.audit[self.audit.game==gid]
            if len(g)!=2 or ref.empty:continue
            a,b,version=select_scores(g.team.tolist(),{},self.league,self.sos)
            self.assertEqual(version,"V16-SOS")
            self.assertAlmostEqual(a+b,float(ref.sos.iloc[0]),places=8)
            n+=1
        self.assertGreater(n,0)
        print("Missing-data sample slate parity:",n,"games")
    def test_routes(self):
        ids=self.slate.team.unique()[:2].tolist()
        valid=dict(adj_oe=110,adj_de=100,adj_tempo=70,sos=1,wins=3,losses=0)
        teams={i:valid.copy() for i in ids}
        self.assertEqual(select_scores(ids,teams,self.league,self.sos)[2],"V16-Torvik")
        for key,value in [("sos",np.nan),("wins",0),("adj_oe",np.nan)]:
            bad={i:valid.copy() for i in ids}
            bad[ids[0]][key]=value
            a,b,v=select_scores(ids,bad,self.league,self.sos)
            self.assertEqual(v,"V16-SOS")
            self.assertTrue(np.isfinite(a+b))
        print("Valid, missing SOS, early season, missing efficiency: passed")
    def test_no_same_day_leakage(self):
        prior=self.box[self.box.date<self.day]
        other=SOS(prior,self.day)
        ids=self.slate.team.unique()[:2].tolist()
        self.assertEqual(other.predict(*ids),self.sos.predict(*ids))

if __name__=="__main__":unittest.main(verbosity=2)
