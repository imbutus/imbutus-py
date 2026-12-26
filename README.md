# imbutus (pip)

Client for the imbutus API. The default base URL is `https://imbutus.com`; no extra config is needed.

```bash
pip install imbutus
imbutus login <your-api-key>   # saves ~/.config/imbutus/config.json (mode 600)
imbutus models
imbutus chat "hello" --model imbutus/deepseek-v4.1-flash-slow-1214-abliterated
```

```python
from imbutus import Imbutus

client = Imbutus()               # IMBUTUS_API_KEY or saved key
models = client.models()         # GET /v1/models (needs the key)
out = client.chat("hello")       # POST /v1/chat/completions, default model imbutus/deepseek-v4.1-flash-slow-1214-abliterated
```

Environment: `IMBUTUS_API_KEY`, `IMBUTUS_API_BASE` (default `https://imbutus.com`).
