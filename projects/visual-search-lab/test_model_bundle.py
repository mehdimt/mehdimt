import tempfile
from pathlib import Path
import unittest
import numpy as np
import torch
from deep_retrieval import RetrievalCNN,embed
from model_bundle import save_bundle,SearchEngine

class BundleTests(unittest.TestCase):
    def test_roundtrip_and_integrity(self):
        torch.manual_seed(46)
        torch.set_num_threads(1)
        model=RetrievalCNN()
        x=np.zeros((3,28,28),dtype=np.uint8)
        x[1,:,14:]=255
        y=np.array([0,1,2],dtype=np.uint8)
        z,_=embed(model,x,y)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            save_bundle(root,model,x,y,z)
            engine=SearchEngine(root)
            result=engine.search(x[1],2)
            self.assertEqual(len(result["matches"]),2)
            self.assertAlmostEqual(result["matches"][0]["score"],1,places=5)
            with self.assertRaises(ValueError):
                engine.search(x[1],0)
            (root/"weights.npz").write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                SearchEngine(root)
