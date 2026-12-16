"""Train a small CNN from scratch on Fashion-MNIST; evaluate held-out retrieval."""
import argparse
import base64
import json
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from fashion_benchmark import read_idx, sample, normalize, evaluate

CLASSES = ["T-shirt/top", "Trouser", "Pullover", "Dress", "Coat", "Sandal",
           "Shirt", "Sneaker", "Bag", "Ankle boot"]


class RetrievalCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Flatten(), nn.Linear(32*7*7, 64), nn.ReLU(),
        )
        self.classifier = nn.Linear(64, 10)

    def forward(self, x):
        features = self.features(x)
        return self.classifier(features), features


def tensors(images, labels):
    return TensorDataset(torch.from_numpy(images.copy()).unsqueeze(1).float()/255,
                         torch.from_numpy(labels.copy()).long())


def splits(train_y, test_y):
    gallery = sample(train_y, 1000, 42)
    query = sample(test_y, 100, 43)
    pool = np.setdiff1d(np.arange(len(train_y)), gallery)
    selected = pool[sample(train_y[pool], 2000, 44)]
    val = selected[sample(train_y[selected], 200, 45)]
    fit = np.setdiff1d(selected, val)
    if np.intersect1d(fit, gallery).size or np.intersect1d(val, gallery).size:
        raise AssertionError("Training/gallery overlap")
    return fit, val, gallery, query


def embed(model, images, labels):
    model.eval()
    vectors, predictions = [], []
    with torch.inference_mode():
        for x, _ in DataLoader(tensors(images,labels),batch_size=256):
            logits, z = model(x)
            vectors.append(z.numpy())
            predictions.append(logits.argmax(dim=1).numpy())
    return normalize(np.concatenate(vectors)), np.concatenate(predictions)


def train(model, images, labels, validation, validation_y, epochs=5):
    generator = torch.Generator().manual_seed(46)
    batches = DataLoader(tensors(images,labels),batch_size=128,shuffle=True,generator=generator)
    val_batches = DataLoader(tensors(validation,validation_y),batch_size=256)
    optimizer=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.0001)
    criterion=nn.CrossEntropyLoss()
    best_loss=float("inf")
    best_state=None
    history=[]
    best_epoch=0
    for epoch in range(1,epochs+1):
        model.train()
        total=0.
        for x,y in batches:
            optimizer.zero_grad(set_to_none=True)
            logits,_=model(x)
            loss=criterion(logits,y)
            loss.backward()
            optimizer.step()
            total+=float(loss.detach())*len(y)
        model.eval()
        val_loss=correct=0
        with torch.inference_mode():
            for x,y in val_batches:
                logits,_=model(x)
                val_loss+=float(criterion(logits,y))*len(y)
                correct+=int((logits.argmax(dim=1)==y).sum())
        val_loss/=len(validation_y)
        history.append({"epoch":epoch,"train_loss":total/len(labels),
                        "validation_loss":val_loss,"validation_accuracy":correct/len(validation_y)})
        if val_loss<best_loss:
            best_loss=val_loss
            best_epoch=epoch
            best_state={k:v.detach().clone() for k,v in model.state_dict().items()}
        print(json.dumps(history[-1]),flush=True)
    model.load_state_dict(best_state)
    return history,best_epoch


def png(image):
    ok, raw=cv2.imencode(".png", image)
    if not ok:
        raise ValueError("Image encoding failed")
    return base64.b64encode(raw.tobytes()).decode("ascii")


def examples(gallery,gallery_y,queries,query_y,gvec,qvec):
    # One deterministic held-out query per category, not hand-picked successes.
    results=[]
    for category in range(10):
        idx=int(np.flatnonzero(query_y==category)[0])
        scores=qvec[idx]@gvec.T
        top=np.argsort(-scores,kind="stable")[:5]
        results.append({"category":CLASSES[category],"query_png":png(queries[idx]),
                        "matches":[{"category":CLASSES[int(gallery_y[i])],"image_png":png(gallery[i]),
                                    "similarity":float(scores[i]),"same_category":bool(gallery_y[i]==category)}
                                   for i in top]})
    return results


def run(data, report, epochs, bundle=None):
    if not 1<=epochs<=20:
        raise ValueError("epochs must be from 1 to 20")
    torch.manual_seed(46)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    train_x=read_idx(data/"train-images-idx3-ubyte.gz",3)
    train_y=read_idx(data/"train-labels-idx1-ubyte.gz",1)
    test_x=read_idx(data/"t10k-images-idx3-ubyte.gz",3)
    test_y=read_idx(data/"t10k-labels-idx1-ubyte.gz",1)
    fi,vi,gi,qi=splits(train_y,test_y)
    model=RetrievalCNN()
    start=perf_counter()
    history,best=train(model,train_x[fi],train_y[fi],train_x[vi],train_y[vi],epochs)
    training_seconds=perf_counter()-start
    start=perf_counter()
    gvec,_=embed(model,train_x[gi],train_y[gi])
    qvec,pred=embed(model,test_x[qi],test_y[qi])
    metrics=evaluate(gvec,train_y[gi],qvec,test_y[qi],k=10)
    metrics["elapsed_seconds"]=perf_counter()-start
    metrics["query_classification_accuracy"]=float(np.mean(pred==test_y[qi]))
    confusion=np.zeros((10,10),dtype=int)
    np.add.at(confusion,(test_y[qi],pred),1)
    report["cnn_error_analysis"]={"classes":CLASSES,"confusion_matrix":confusion.tolist(),
        "per_class_accuracy":{name:float(confusion[i,i]/confusion[i].sum()) for i,name in enumerate(CLASSES)}}
    if report.get("gallery")!=len(gi) or report.get("queries")!=len(qi) or report.get("k")!=10:
        raise ValueError("Baseline report and CNN protocol differ")
    report["methods"]["cnn_embedding"]=metrics
    report["cnn"]={"architecture":"2 convolutional blocks + 64-dimensional penultimate layer",
                   "training_images":len(fi),"validation_images":len(vi),
                   "gallery_images":len(gi),"query_images":len(qi),"epochs":epochs,"best_epoch":best,
                   "seed":46,"training_seconds":training_seconds,"torch_version":torch.__version__,
                   "parameter_count":sum(p.numel() for p in model.parameters()),"history":history}
    report["retrieval_examples"]=examples(train_x[gi],train_y[gi],test_x[qi],test_y[qi],gvec,qvec)
    if bundle is not None:
        from model_bundle import save_bundle,SearchEngine
        save_bundle(bundle,model,train_x[gi],train_y[gi],gvec)
        result=SearchEngine(bundle).search(test_x[qi[0]],5)
        assert len(result["matches"])==5
        report["bundle_inference_verified"]=True
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("--report",type=Path,required=True)
    p.add_argument("--epochs",type=int,default=5)
    p.add_argument("--bundle",type=Path)
    a=p.parse_args()
    result=run(a.data,json.loads(a.report.read_text()),a.epochs,a.bundle)
    temp=a.report.with_suffix(".tmp")
    temp.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    temp.replace(a.report)
    print(json.dumps({"cnn":result["cnn"],"metrics":result["methods"]["cnn_embedding"]},indent=2))
