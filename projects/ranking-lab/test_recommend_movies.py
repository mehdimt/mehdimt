import unittest
import numpy as np
from recommend_movies import recommend

class ProfileTests(unittest.TestCase):
    def test_exclusion_and_cold(self):
        p=np.array([[1,1,0,0],[1,0,1,0]],dtype=np.float32)
        g=np.array([[1,0],[1,0],[0,1],[1,0]],dtype=np.float32)
        self.assertEqual(recommend(p,g,[],[],1)[0][0],0)
        self.assertEqual([i for i,_ in recommend(p,g,[0],[2],10)],[1])
        with self.assertRaises(ValueError):
            recommend(p,g,[4],[],1)
