"""Versioned numeric model export and reusable closed-domain inference."""
import hashlib
import json
from pathlib import Path
import numpy as np
import torch

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save_bundle(root, model, images, labels, vectors):
    root.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(root/"weights.npz",**{k:v.detach().cpu().numpy() for k,v in model.state_dict().items()})
    np.savez_compressed(root/"gallery.npz",images=images,labels=labels,vectors=vectors)
    meta={"version":1,"dataset":"Fashion-MNIST","license":"MIT, Zalando SE (2017)",
          "files":{name:digest(root/name) for name in ("weights.npz","gallery.npz")}}
    (root/"manifest.json").write_text(json.dumps(meta,indent=2)+"\n")

class SearchEngine:
    def __init__(self,root):
        from deep_retrieval import RetrievalCNN
        meta=json.loads((root/"manifest.json").read_text())
        if meta["version"]!=1 or meta["dataset"]!="Fashion-MNIST":
            raise ValueError("Unsupported model bundle")
        for name in ("weights.npz","gallery.npz"):
            p=root/name
            if p.stat().st_size>64*1024*1024 or digest(p)!=meta["files"][name]:
                raise ValueError("Bundle integrity check failed")
        self.model=RetrievalCNN()
        expected=self.model.state_dict()
        with np.load(root/"weights.npz",allow_pickle=False) as data:
            if set(data.files)!=set(expected):
                raise ValueError("Unexpected weights")
            state={}
            for name,tensor in expected.items():
                a=data[name]
                if a.shape!=tuple(tensor.shape) or a.dtype!=np.float32 or not np.isfinite(a).all():
                    raise ValueError("Invalid weight tensor")
                state[name]=torch.from_numpy(a.copy())
        self.model.load_state_dict(state)
        self.model.eval()
        with np.load(root/"gallery.npz",allow_pickle=False) as data:
            self.images,self.labels,self.vectors=data["images"],data["labels"],data["vectors"]
        n=len(self.images)
        if not (0<n<=10000 and self.images.shape==(n,28,28) and self.images.dtype==np.uint8
                and self.labels.shape==(n,) and np.issubdtype(self.labels.dtype,np.integer)
                and np.all((self.labels>=0)&(self.labels<10)) and self.vectors.shape==(n,64)
                and self.vectors.dtype==np.float32 and np.isfinite(self.vectors).all()):
            raise ValueError("Invalid gallery")
        norms=np.linalg.norm(self.vectors,axis=1)
        if not np.all(np.isclose(norms,1,atol=1e-4)|np.isclose(norms,0,atol=1e-7)):
            raise ValueError("Gallery vectors are not normalized")

    def search(self,image,k=5):
        from deep_retrieval import embed,CLASSES,png
        if image.shape!=(28,28) or image.dtype!=np.uint8:
            raise ValueError("Expected a 28 x 28 uint8 grayscale image")
        if type(k) is not int or not 1<=k<=min(20,len(self.images)):
            raise ValueError("Invalid top-k")
        z,pred=embed(self.model,image[None],np.zeros(1,dtype=np.uint8))
        scores=np.clip(self.vectors@z[0],-1,1)
        top=np.argsort(-scores,kind="stable")[:k]
        return {"predicted_category":CLASSES[int(pred[0])],"matches":[
            {"category":CLASSES[int(self.labels[i])],"score":float(scores[i]),"image_png":png(self.images[i])}
            for i in top]}
