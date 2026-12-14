"""Offline regression for the Clinic Payback QA scenario input."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('motion_render', ROOT/'presentation/motion/render.py')
render = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render)

def digest(claims, series):
    out=[]
    for start, end in zip(render.BOUND,render.BOUND[1:]):
        h=hashlib.sha256()
        for frame in range(start,end):
            h.update(render.render_svg(frame,claims,series).encode()+b'\0')
        out.append(h.hexdigest())
    return out

class ScenarioTest(unittest.TestCase):
    def setUp(self):
        self.claims, self.release, _=render.load()
        self.fixture={'schema_version':1,'scenario':'aov_plus_3_materials_minus_3_p',
                      'periods':list(range(13,25)), 'balance':self.release[2][0][0][1:],
                      'payback':20,'rates':[0,0]}
        self.dir=tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path=Path(self.dir.name)/'scenario.json'

    def load(self,data):
        self.path.write_text(json.dumps(data),encoding='utf-8')
        return render.qa_scenario(self.path,self.release)

    def test_only_scenario_scene_changes(self):
        qa=self.load(self.fixture)
        self.assertEqual(self.release[2][2][1],18)
        self.assertEqual(qa[2][2], self.release[2][0])
        base=digest(self.claims,self.release)
        test=digest(self.claims,qa)
        self.assertEqual([i for i,(a,b) in enumerate(zip(base,test),1) if a!=b],[4])
        root=ET.fromstring(render.scene4(5.5,self.claims,qa))
        nodes=list(root.iter('{http://www.w3.org/2000/svg}text'))
        self.assertIn('AOV 0% / Cost 0%',[n.text for n in nodes])
        self.assertEqual([n.text for n in nodes if n.get('fill')==render.TEAL and n.get('font-size')=='31'],['P20'])

    def test_reject_inconsistent_input(self):
        with self.assertRaisesRegex(SystemExit,'first nonnegative'):
            self.load({**self.fixture,'payback':18})

    def test_reject_invalid_periods_and_non_finite(self):
        with self.assertRaisesRegex(SystemExit,'identity or periods'):
            self.load({**self.fixture,'periods':[13,14]})
        with self.assertRaisesRegex(SystemExit,'balances or rates'):
            self.load({**self.fixture,'rates':[float('nan'),0]})

if __name__=='__main__':
    unittest.main()
