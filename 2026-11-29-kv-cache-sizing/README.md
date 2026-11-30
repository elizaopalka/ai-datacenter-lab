# KV cache sizing calculator

When a language model generates text, it stores the attention "keys" and
"values" for every token it has already seen so it doesn't recompute them.
This is the **KV cache**. It grows with context length and with the number of
requests served at once, and for long contexts it can use more GPU memory than
the model weights themselves. That makes it a big driver of how many GPUs an
inference deployment needs.

The formula:

```
KV bytes = 2 (K and V) x layers x kv_heads x head_dim x tokens x batch x bytes_per_value
```

Models using grouped-query attention (GQA) have fewer KV heads than query
heads, which shrinks the cache a lot.

## Run it

```bash
python3 kv_cache.py
python3 kv_cache.py --context 131072 --batch 4
python3 kv_cache.py --dtype fp8 --kv-heads 8 --layers 32 --weights-gb 16
```

The script prints the cache size per token, per sequence and for the whole
batch, adds the weight memory, and gives a rough GPU count. It also shows how
the cache scales across context lengths.

## Notes

Defaults roughly resemble a public ~70B-parameter model with GQA
(80 layers, 8 KV heads, head dim 128) on 80 GB GPUs. They are rough public
estimates, not exact specs for any particular model or GPU. Real serving
systems also need memory for activations, framework overhead and
fragmentation, and techniques like paged attention or KV quantization change
the picture.
