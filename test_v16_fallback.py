import unittest
import pandas as pd
import numpy as np
from v16_fallback import SOS,project_scores,select_scores,blend_recent_form

class FallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.box=pd.read_csv("model/team_box.csv",dtype={"team":str,"game":str,"opponent":str})
        cls.day=cls.box.date.max()
        cls.sos=SOS(cls.box,cls.day)
        cls.slate=cls.box[cls.box.date==cls.day]
        cls.league={"adj_oe":105,"adj_de":105,"adj_tempo":69}
    def test_sos_shrinkage_and_recent_form(self):
        sos=SOS(self.box.iloc[0:0],self.day)
        sos.league=105
        sos.tempo=69
        def add_history(team,opponent_def):
            sos.hist[team]=[
                {"off":100.0,"deff":100.0,"pace":60.0,"opponent_def":opponent_def}
                for _ in range(10)
            ]
        add_history("weak",120)
        add_history("strong",90)
        weak=sos.project_team("weak",(130,130,72))
        strong=sos.project_team("strong",(130,130,72))
        self.assertAlmostEqual(weak[0],100.0)
        self.assertAlmostEqual(weak[1],100.0)
        self.assertAlmostEqual(weak[2],67.8)
        self.assertGreater(strong[0],weak[0])
        self.assertGreater(strong[1],weak[1])
        self.assertAlmostEqual(sos.sos_weight("weak"),0.0)
        self.assertAlmostEqual(sos.sos_weight("strong"),1.0)
        sos.hist["recent"]=[
            {"off":120.0,"deff":110.0,"pace":60.0,"opponent_def":105.0}
            for _ in range(9)
        ]+[{"off":60.0,"deff":130.0,"pace":60.0,"opponent_def":105.0}]
        recent=sos.project_team("recent",(140.0,100.0,72.0))
        history=sos.hist["recent"]
        weights=.8**np.arange(9,-1,-1)
        raw_off=np.mean([r["off"] for r in history])
        recent_off=np.dot(weights,[r["off"] for r in history])/weights.sum()
        expected=.65*(raw_off+.5*(140.0-raw_off))+.35*recent_off
        self.assertAlmostEqual(recent[0],expected)

    def test_torvik_and_fallback_paths_share_form_adjustments(self):
        ids=self.slate.team.unique()[:2].tolist()
        ratings={i:dict(adj_oe=110,adj_de=100,adj_tempo=70,sos=1,wins=3,losses=0) for i in ids}
        a,b,pace,version=project_scores(ids,ratings,self.league,self.sos)
        self.assertEqual(version,"V16-Torvik")
        self.assertTrue(np.isfinite(a+b+pace))
        fallback=project_scores(ids,{},self.league,self.sos)
        self.assertEqual(fallback[3],"V16-SOS")
        self.assertTrue(np.isfinite(sum(fallback[:3])))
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

    def test_additive_recent_form_and_caps(self):
        sos=SOS(self.box.iloc[0:0],self.day)
        sos.hist["a"]=[{"off":100.0,"pace":70.0} for _ in range(10)]+[
            {"off":110.0,"pace":70.0} for _ in range(10)]
        sos.hist["b"]=[{"off":100.0,"pace":70.0} for _ in range(20)]
        a,b,delta,status=blend_recent_form(["a","b"],(70.0,70.0),sos)
        self.assertAlmostEqual(delta,.25*70*(110/105-1))
        self.assertAlmostEqual(a+b,140+delta)
        self.assertAlmostEqual(a,b)
        self.assertEqual(status,"APPLIED")
        for value, expected in ((300.0,3.0),(1.0,-3.0)):
            for game in sos.hist["a"][-10:]:
                game["off"]=value
                game["pace"]=100.0 if value>100 else 40.0
            a,b,delta,status=blend_recent_form(["a","b"],(70.0,70.0),sos)
            self.assertEqual(delta,expected)
            self.assertAlmostEqual(a+b,140+expected)
            self.assertEqual(status,"APPLIED")
        self.assertEqual(blend_recent_form(["a","b"],(70.0,70.0),sos),
                         blend_recent_form(["b","a"],(70.0,70.0),sos))

    def test_recent_form_missing_invalid_and_neutral(self):
        sos=SOS(self.box.iloc[0:0],self.day)
        sos.hist["a"]=[{"off":100.0,"pace":70.0} for _ in range(10)]
        sos.hist["b"]=[{"off":100.0,"pace":70.0} for _ in range(10)]
        self.assertEqual(blend_recent_form(["a","b"],(80.0,70.0),sos),
                         (80.0,70.0,0.0,"APPLIED"))
        sos.hist["b"].pop()
        self.assertEqual(blend_recent_form(["a","b"],(80.0,70.0),sos),
                         (80.0,70.0,0.0,"INSUFFICIENT_HISTORY"))
        sos.hist["b"].append({"off":np.nan,"pace":70.0})
        self.assertEqual(blend_recent_form(["a","b"],(80.0,70.0),sos),
                         (80.0,70.0,0.0,"INVALID_HISTORY"))

if __name__=="__main__":unittest.main(verbosity=2)
