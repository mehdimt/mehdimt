import unittest
import numpy as np
import torch
from deep_retrieval import RetrievalCNN, splits, train, embed, png


class DeepRetrievalTests(unittest.TestCase):
    def test_forward_and_training(self):
        torch.manual_seed(46)
        torch.set_num_threads(1)
        images=np.zeros((20,28,28),dtype=np.uint8)
        images[10:,:,14:]=255
        y=np.repeat([0,1],10).astype(np.uint8)
        model=RetrievalCNN()
        history,best=train(model,images,y,images[:2],y[:2],epochs=1)
        z,pred=embed(model,images,y)
        self.assertEqual(z.shape,(20,64))
        self.assertEqual(pred.shape,(20,))
        self.assertEqual(best,1)
        self.assertTrue(np.isfinite(history[0]["validation_loss"]))
        self.assertTrue(np.isfinite(z).all())

    def test_partitions_are_disjoint(self):
        labels=np.repeat(np.arange(10),6000)
        qlabels=np.repeat(np.arange(10),1000)
        fit,val,gallery,query=splits(labels,qlabels)
        self.assertEqual([len(x) for x in (fit,val,gallery,query)],[18000,2000,10000,1000])
        self.assertEqual(len(set(fit)&set(val)),0)
        self.assertEqual(len(set(fit)&set(gallery)),0)
        self.assertEqual(len(set(val)&set(gallery)),0)

    def test_png_encoding(self):
        self.assertTrue(png(np.zeros((28,28),dtype=np.uint8)).startswith("iVBOR"))
