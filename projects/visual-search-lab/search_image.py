"""Search with a locally generated, trusted model bundle."""
import argparse
import json
from pathlib import Path
import cv2
import torch
from model_bundle import SearchEngine

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("image",type=Path)
    p.add_argument("--k",type=int,default=5)
    a=p.parse_args()
    if a.image.stat().st_size>1024*1024:
        p.error("Image too large")
    image=cv2.imread(str(a.image),cv2.IMREAD_GRAYSCALE)
    if image is None or image.shape!=(28,28):
        p.error("Supply a 28 x 28 grayscale Fashion-MNIST-style image")
    torch.set_num_threads(2)
    print(json.dumps(SearchEngine(a.bundle).search(image,a.k),allow_nan=False))
