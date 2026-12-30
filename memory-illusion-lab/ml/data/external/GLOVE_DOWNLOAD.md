# GloVe Embeddings

To use pretrained GloVe-50 embeddings:

1. Download from https://nlp.stanford.edu/data/glove.6B.zip
2. Extract glove.6B.50d.txt
3. Place it in this directory: ml/data/external/glove.6B.50d.txt
4. Re-run: python ml/training/train_gru.py

If not present, the GRU trains with random embedding initialisation.
