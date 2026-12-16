# Visual Product Search Lab

**Image retrieval · Feature engineering · Python**

A new AI-assisted educational prototype aligned with visual similarity search and intelligent product discovery on [Mehdi's portfolio](https://mehditalebi.com/). It works directly with small RGB pixel arrays rather than preassigned similarity scores.

## Pipeline

RGB image → 2×2 spatial cells → joint RGB histograms → L2 normalization → cosine ranking → deterministic top-k.

![Synthetic visual-search example](example.svg)

The image illustrates the synthetic demonstration: matching red/blue layout ranks above a partial match and a reversed layout. No product photography or private catalog is used.

## Reproduce

```sh
python search.py
python -m unittest -v
```

Python 3.12+, no external dependencies. The example uses generated color swatches. Tests cover ordering, spatial sensitivity, ties, normalization, top-k and invalid inputs.

## Limitations

Color histograms are not semantic image embeddings. Lighting, background, scale and viewpoint can alter rankings; identical colors do not imply identical products. There is no trained model, image-file decoder, external image corpus or vector index. This is a transparent baseline for future comparison with learned embeddings and retrieval evaluation.
