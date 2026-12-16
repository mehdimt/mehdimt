import unittest
import numpy as np
from inference import train

class InferenceTests(unittest.TestCase):
    def test_held_out_inference(self):
        predict,x,y=train(method="hybrid")
        r=predict(x[0])
        self.assertIn(r["predicted_digit"],range(10))
        self.assertEqual(len(r["top_three"]),3)
        self.assertEqual(r,predict(x[0]))
        self.assertTrue(all(a["decision_score"]>=b["decision_score"] for a,b in zip(r["top_three"],r["top_three"][1:])))
        with self.assertRaises(ValueError):
            predict(np.zeros((7,8)))
        with self.assertRaises(ValueError):
            predict(np.full((8,8),17))
