"""A small temporal embedding test on FDA's label-change database. Plan: EMBEDDING_PLAN.md, fixed before this
script existed. Run:  python scale/embedding.py   (numpy only; writes scale/embedding.json)."""
import csv, datetime as dt, json, pathlib
import numpy as np

HERE = pathlib.Path(__file__).parent
SECTIONS = ("Boxed Warning", "4 Contraindications", "5 Warnings and Precautions", "6 Adverse Reactions",
            "7 Drug Interactions", "8 Use in Specific Populations",
            "17 PCI/PI/MG (Patient Counseling Information/Patient Information/Medication Guide)")
DIM, STEP, BATCH, PASSES, DECAYS = 32, 0.01, 512, 150, (0.0, 0.0001, 0.01)


def events():
    with (HERE/"srlc_changes.csv").open(encoding="utf8") as s:
        found = {(r["drug_name_id"], r["section"], r["supplement_date"]) for r in csv.DictReader(s) if r["section"] in SECTIONS}
    return sorted(found)


def index(rows):
    """Events as integer triples (product, section, month), each once, with the signed date kept."""
    products = {p: i for i, p in enumerate(sorted({r[0] for r in rows}))}
    months = {m: i for i, m in enumerate(sorted({r[2][:7] for r in rows}))}
    return [(products[p], SECTIONS.index(s), months[d[:7]], dt.date.fromisoformat(d)) for p, s, d in rows], len(products), len(months)


class Model:
    def __init__(self, products, months, seed):
        r = np.random.default_rng(seed)
        self.w = [r.normal(0, 0.1, (n, DIM)) for n in (products, len(SECTIONS), months)]
        self.m = [np.zeros_like(a) for a in self.w]
        self.v = [np.zeros_like(a) for a in self.w]
        self.t = 0
        self.later = None                     # the vector used for a month after the last trained month

    def month(self, ms):
        out = self.w[2][ms].copy()
        if self.later is not None:
            out[ms > self.last] = self.later
        return out

    def scores(self, ss, ms):
        return (self.w[1][ss] * self.month(ms)) @ self.w[0].T

    def step(self, ps, ss, ms, decay):
        P, S, T = self.w
        q = S[ss] * T[ms]
        z = q @ P.T
        z -= z.max(1, keepdims=True)
        e = np.exp(z)
        e /= e.sum(1, keepdims=True)
        e[np.arange(len(ps)), ps] -= 1
        e /= len(ps)
        grads = [e.T @ q + decay * P, np.zeros_like(S), np.zeros_like(T)]
        dq = e @ P
        np.add.at(grads[1], ss, dq * T[ms])
        np.add.at(grads[2], ms, dq * S[ss])
        grads[1] += decay * S
        grads[2] += decay * T
        self.t += 1
        for i, g in enumerate(grads):         # Adam
            self.m[i] = 0.9 * self.m[i] + 0.1 * g
            self.v[i] = 0.999 * self.v[i] + 0.001 * g * g
            self.w[i] -= STEP * (self.m[i] / (1 - 0.9 ** self.t)) / (np.sqrt(self.v[i] / (1 - 0.999 ** self.t)) + 1e-8)

    def extend(self, last):
        """Months after `last` take the average of the last twelve trained months' vectors."""
        self.last, self.later = last, self.w[2][max(0, last - 11):last + 1].mean(0)


def rank(score_rows, test, truth, known):
    """Filtered rank of each test event's product among the known products."""
    out = []
    for row, (p, s, m, _) in zip(score_rows, test):
        row = np.where(known, row, -np.inf)
        others = [o for o in truth[(s, m)] if o != p]
        row[others] = -np.inf
        out.append(1 + int((row > row[p]).sum()))
    return np.array(out)


def measure(ranks):
    return {"hits10": float((ranks <= 10).mean()), "mrr": float((1 / ranks).mean()), "n": int(len(ranks))}


def fit(train, products, months, seed, decay, passes, watch=None, truth=None, later=False):
    """Train; with `watch` (validation events) return the best pass and its score, else the model."""
    model = Model(products, months, seed)
    data = np.array([e[:3] for e in train])
    known = np.zeros(products, bool)
    known[data[:, 0]] = True
    order = np.random.default_rng(seed + 1000)
    best = (-1.0, 0)
    for n in range(1, passes + 1):
        for part in np.array_split(order.permutation(len(data)), max(1, len(data) // BATCH)):
            model.step(data[part, 0], data[part, 1], data[part, 2], decay)
        if watch is not None and n % 5 == 0:
            if later:
                model.extend(int(data[:, 2].max()))
            seen = [e for e in watch if known[e[0]]]
            w = np.array([e[:3] for e in seen])
            score = measure(rank(model.scores(w[:, 1], w[:, 2]), seen, truth, known))["hits10"]
            model.later = None
            best = max(best, (score, n))
    if watch is not None:
        return best
    if later:
        model.extend(int(data[:, 2].max()))
    return model, known


def counting(train, test, truth, products):
    """Baseline: products ranked by their training events in the section, ties by all their training events."""
    table = np.zeros((len(SECTIONS), products))
    for p, s, _, _ in train:
        table[s, p] += 1
    table += table.sum(0) / (1 + table.sum())
    known = table.sum(0) > 0
    seen = [e for e in test if known[e[0]]]
    return measure(rank(np.array([table[e[1]] for e in seen]), seen, truth, known))


def arm(fitting, validation, train, test, truth, products, months, seed, later):
    tried = {decay: fit(fitting, products, months, seed, decay, PASSES, watch=validation, truth=truth, later=later) for decay in DECAYS}
    decay = max(tried, key=lambda d: tried[d])
    model, known = fit(train, products, months, seed, decay, tried[decay][1], later=later)
    seen = [e for e in test if known[e[0]]]
    t = np.array([e[:3] for e in seen])
    out = measure(rank(model.scores(t[:, 1], t[:, 2]), seen, truth, known))
    out.update({"train": len(train), "test_left_out_new_product": len(test) - len(seen), "weight_decay": decay, "passes": tried[decay][1],
                "validation_hits10": tried[decay][0], "counting": counting(train, test, truth, products)})
    return out


def main():
    rows, products, months = index(events())
    truth = {}
    for p, s, m, _ in rows:
        truth.setdefault((s, m), set()).add(p)
    result = {"events": len(rows), "products": products, "months": months, "random": {}, "by_day_shown": {}}
    for seed in (1, 2, 3):
        mix = np.random.default_rng(seed).permutation(len(rows))
        cut = int(0.8 * len(rows))
        train, test = [rows[i] for i in mix[:cut]], [rows[i] for i in mix[cut:]]
        held = len(train) // 10
        result["random"][f"seed {seed}"] = arm(train[held:], train[:held], train, test, truth, products, months, seed, later=False)
        print("random", seed, result["random"][f"seed {seed}"], flush=True)
    for year in (2023, 2024, 2025):
        day = dt.date(year, 1, 1)
        train = [e for e in rows if e[3] + dt.timedelta(30) <= day]
        test = [e for e in rows if day < e[3] <= day + dt.timedelta(365)]
        validation = [e for e in train if e[3] > day - dt.timedelta(365)]
        fitting = [e for e in train if e[3] <= day - dt.timedelta(365)]
        result["by_day_shown"][str(day)] = arm(fitting, validation, train, test, truth, products, months, 1, later=True)
        print("by day shown", day, result["by_day_shown"][str(day)], flush=True)
    for name in ("random", "by_day_shown"):
        runs = list(result[name].values())
        result[name + "_mean"] = {"hits10": float(np.mean([r["hits10"] for r in runs])), "mrr": float(np.mean([r["mrr"] for r in runs])),
                                  "counting_hits10": float(np.mean([r["counting"]["hits10"] for r in runs])),
                                  "counting_mrr": float(np.mean([r["counting"]["mrr"] for r in runs]))}
    (HERE/"embedding.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("events", "products", "months", "random_mean", "by_day_shown_mean")}, indent=1))


if __name__ == "__main__":
    main()
