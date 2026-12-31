"""A count made after the embedding test (EMBEDDING_PLAN.md), on December 31, 2026. Not part of the plan.
In the random split, how many scored test events share their product and signed day with a training event,
that is, another section of the same label change? Trains nothing. Usage: python scale/embedding_overlap.py"""
import json
from pathlib import Path
import numpy as np
import embedding

rows, products, months = embedding.index(embedding.events())
out = {}
for seed in (1, 2, 3):                                  # the same three splits as embedding.main()
    mix = np.random.default_rng(seed).permutation(len(rows))
    cut = int(0.8 * len(rows))
    train, test = [rows[i] for i in mix[:cut]], [rows[i] for i in mix[cut:]]
    seen, known = {(e[0], e[3]) for e in train}, {e[0] for e in train}
    scored = [e for e in test if e[0] in known]
    shared = sum((e[0], e[3]) in seen for e in scored)
    out[f"seed {seed}"] = {"scored": len(scored), "shared": shared, "share": round(shared / len(scored), 4)}
out["mean_share"] = round(sum(v["share"] for v in out.values()) / 3, 4)
(Path(__file__).parent/"embedding_overlap.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf8")
print(json.dumps(out, indent=1))
