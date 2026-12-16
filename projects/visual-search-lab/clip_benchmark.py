"""Research-only CLIP image/text retrieval and FAISS comparison on fixed Fashion-MNIST subsets."""
import argparse
import json
from pathlib import Path
from time import perf_counter
import numpy as np
import torch
import faiss
from PIL import Image
from transformers import CLIPModel,CLIPProcessor
from fashion_benchmark import read_idx,sample,pixel_features
from deep_retrieval import CLASSES,png
from semantic_index import CosineIndex,precision_at_k,overlap_at_k,unit_vectors

MODEL="openai/clip-vit-base-patch32"
REVISION="be35e1cf6ab51bb4daa2b1db53e9f543d4544b47"
PROMPTS=["a photo of a T-shirt or top","a photo of trousers","a photo of a pullover sweater",
         "a photo of a dress","a photo of a coat","a photo of a sandal","a photo of a shirt",
         "a photo of a sneaker","a photo of a bag","a photo of an ankle boot"]

class Encoder:
    def __init__(self):
        self.processor=CLIPProcessor.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False)
        self.model=CLIPModel.from_pretrained(MODEL,revision=REVISION,use_safetensors=True,trust_remote_code=False).eval()
    @staticmethod
    def vectors(value):
        if not isinstance(value,torch.Tensor):
            value=value.pooler_output
        return unit_vectors(value.cpu().float().numpy())
    @torch.inference_mode()
    def images(self,images):
        parts=[]
        for start in range(0,len(images),16):
            batch=[Image.fromarray(a).convert("RGB") for a in images[start:start+16]]
            args=self.processor(images=batch,return_tensors="pt")
            parts.append(self.vectors(self.model.get_image_features(pixel_values=args["pixel_values"])))
        return np.concatenate(parts)
    @torch.inference_mode()
    def text(self,text):
        args=self.processor(text=text,padding=True,truncation=True,max_length=77,return_tensors="pt")
        return self.vectors(self.model.get_text_features(input_ids=args["input_ids"],attention_mask=args["attention_mask"]))

def benchmark(data):
    torch.set_num_threads(2)
    faiss.omp_set_num_threads(1)
    train=read_idx(data/"train-images-idx3-ubyte.gz",3)
    ty=read_idx(data/"train-labels-idx1-ubyte.gz",1)
    test=read_idx(data/"t10k-images-idx3-ubyte.gz",3)
    qy=read_idx(data/"t10k-labels-idx1-ubyte.gz",1)
    gi=sample(ty,100,72)
    qi=sample(qy,20,73)
    gy,y=ty[gi],qy[qi]
    start=perf_counter()
    encoder=Encoder()
    vectors=encoder.images(train[gi])
    queries=encoder.images(test[qi])
    texts=encoder.text(PROMPTS)
    elapsed=perf_counter()-start
    exact=CosineIndex(vectors)
    approx=CosineIndex(vectors,approximate=True)
    t=perf_counter()
    scores,ids=exact.search(queries)
    exact_seconds=perf_counter()-t
    t=perf_counter()
    _,ann=approx.search(queries)
    ann_seconds=perf_counter()-t
    reference=np.sort(queries@vectors.T,axis=1)[:,-10:][:,::-1]
    if not np.allclose(scores,reference,atol=2e-5):
        raise ValueError("FAISS exact search disagrees with matrix cosine")
    _,pixel=CosineIndex(pixel_features(train[gi])).search(pixel_features(test[qi]))
    text_scores,text_ids=exact.search(texts,5)
    examples=[{"prompt":prompt,"category":CLASSES[i],"matches":[{"category":CLASSES[int(gy[j])],
               "score":float(s),"image_png":png(train[gi[j]])} for j,s in zip(row,sim)]}
               for i,(prompt,row,sim) in enumerate(zip(PROMPTS,text_ids,text_scores))]
    return {"protocol":"Frozen CLIP; 1000 training-gallery / 200 test queries, fixed seeds 72/73, category relevance. Separate from 10000/1000 CNN experiment. No fine-tuning or prompt tuning.",
            "model":MODEL,"revision":REVISION,"gallery":len(gi),"queries":len(qi),"embedding_dimensions":vectors.shape[1],
            "feature_seconds_including_model_load":elapsed,
            "methods":{"pixels":{"precision_at_k":precision_at_k(pixel,gy,y)},
                       "clip_exact":{"precision_at_k":precision_at_k(ids,gy,y),"search_seconds":exact_seconds},
                       "clip_hnsw":{"precision_at_k":precision_at_k(ann,gy,y),"search_seconds":ann_seconds,
                                    "exact_neighbor_overlap_at_10":overlap_at_k(ids,ann)}},
            "exact_cosine_parity":True,"text_precision_at_5":precision_at_k(text_ids,gy,np.arange(10)),
            "text_examples":examples,"limitations":"Research only. Small grayscale dataset, fixed category prompts, not arbitrary photographs, exact SKU or a production service. Search times are runner-dependent."}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    report=json.loads(a.report.read_text())
    report["clip_faiss"]=benchmark(a.data)
    a.report.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in report["clip_faiss"].items() if k!="text_examples"},indent=2))
