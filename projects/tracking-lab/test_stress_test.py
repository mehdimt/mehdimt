import unittest
from tracker import Tracker
from stress_test import evaluate, scenario

class StressTests(unittest.TestCase):
    def test_known_identity(self):
        rows=[[(0,(0,0,10,10))],[(0,(1,0,11,10))]]
        r=evaluate(Tracker(),rows,2)
        self.assertEqual(r["identity_agreement_f1"],1)
        self.assertEqual(r["identity_switches"],0)

    def test_missing_and_false_regions_penalized(self):
        rows=[[(0,(0,0,10,10)),(None,(40,40,50,50))],[]]
        r=evaluate(Tracker(),rows,2)
        self.assertEqual(r["identity_agreement_f1"],.5)

    def test_seed(self):
        self.assertEqual(list(scenario(7,3)),list(scenario(7,3)))
