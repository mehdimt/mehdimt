import unittest
import numpy as np
from profile_api import Catalog

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.c=Catalog.__new__(Catalog)
        self.c.positive=np.array([[1,1,0],[1,0,1]],dtype=np.float32)
        self.c.genres=np.eye(3,dtype=np.float32)
        self.c.titles={0:"Alpha",1:"Beta",2:"Gamma"}

    def test_title_search(self):
        self.assertEqual(self.c.search("ALP"),[{"id":1,"title":"Alpha"}])
        with self.assertRaises(ValueError):
            self.c.search("x"*81)

    def test_cold_and_personalized(self):
        self.assertEqual(self.c.profile({"k":1})["recommendations"][0]["id"],1)
        result=self.c.profile({"liked":[1],"excluded":[3],"k":5})
        self.assertEqual(result["mode"],"hybrid")
        self.assertEqual([x["id"] for x in result["recommendations"]],[2])

    def test_invalid_profiles(self):
        for data in [{"liked":[True]},{"liked":[9]},{"liked":[1],"excluded":[1]},{"k":0},{"k":True},{"unknown":1}]:
            with self.assertRaises(ValueError):
                self.c.profile(data)
