"""DM26-14: xây dựng chuỗi, PrefixSpan, mẫu tương phản, ma trận chuyển."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, false_discovery_control

KEY = ["code_module", "code_presentation", "id_student"]
GROUPS = {"Pass": "success", "Distinction": "success", "Fail": "risk", "Withdrawn": "risk"}


def load(data_dir, modules=None, chunksize=1_000_000):
    """Đọc 4 bảng OULAD; studentVle đọc theo khối để vừa RAM 8 GB."""
    d = Path(data_dir)
    info = pd.read_csv(d / "studentInfo.csv")
    courses = pd.read_csv(d / "courses.csv")
    vle = pd.read_csv(d / "vle.csv", usecols=["id_site", "code_module", "code_presentation", "activity_type"])
    parts = []
    for chunk in pd.read_csv(d / "studentVle.csv", chunksize=chunksize):
        if modules:
            chunk = chunk[chunk.code_module.isin(modules)]
        parts.append(chunk.groupby(KEY + ["id_site", "date"], as_index=False).sum_click.sum())
    clicks = pd.concat(parts, ignore_index=True)
    if modules:
        info = info[info.code_module.isin(modules)]
    clicks = clicks.merge(vle, on=["id_site", "code_module", "code_presentation"], how="left", validate="m:1")
    clicks["activity_type"] = clicks.activity_type.fillna("unknown")
    # Chỉ giữ tương tác từ ngày bắt đầu (0) đến hết học phần
    clicks = clicks.merge(courses, on=["code_module", "code_presentation"], validate="m:1")
    clicks = clicks[(clicks.date >= 0) & (clicks.date <= clicks.module_presentation_length)]
    info = info.assign(group=info.final_result.map(GROUPS))
    return clicks, info, courses


def split_students(info, frac=0.7, seed=42):
    """Chia theo id_student: một sinh viên chỉ nằm ở một phần (discovery/confirm)."""
    ids = np.sort(info.id_student.unique())
    np.random.default_rng(seed).shuffle(ids)
    return set(ids[: int(len(ids) * frac)])


def rare_types(clicks, discovery_ids, min_share=0.01):
    """Loại hoạt động hiếm, xác định CHỈ trên phần discovery."""
    share = clicks[clicks.id_student.isin(discovery_ids)].activity_type.value_counts(normalize=True)
    return set(clicks.activity_type.unique()) - set(share[share >= min_share].index)


def build_sequences(clicks, unit="day", collapse=False, rare=()):
    """Mỗi phần tử = loại hoạt động nhiều click nhất trong ngày/tuần (hoà: theo tên)."""
    c = clicks.assign(item=clicks.activity_type.where(~clicks.activity_type.isin(rare), "other"),
                      t=clicks.date if unit == "day" else clicks.date // 7)
    g = c.groupby(KEY + ["t", "item"], as_index=False).sum_click.sum()
    g = g.sort_values(KEY + ["t", "sum_click", "item"], ascending=[True] * 4 + [False, True])
    g = g.drop_duplicates(KEY + ["t"])
    seqs = g.groupby(KEY).item.agg(list)
    if collapse:
        seqs = seqs.map(lambda s: [x for i, x in enumerate(s) if i == 0 or x != s[i - 1]])
    return seqs.rename("seq").reset_index()


class SequenceDB:
    """PrefixSpan với phép chiếu giả (pseudo-projection) trên bảng vị trí kế tiếp.

    nxt[i, p, a] = vị trí đầu tiên >= p của hoạt động a trong chuỗi i (-1 nếu không có).
    """

    def __init__(self, seqs, items=None):
        seqs = list(seqs)
        self.items = items or sorted({x for s in seqs for x in s})
        code = {a: k for k, a in enumerate(self.items)}
        self.n = len(seqs)
        length = max((len(s) for s in seqs), default=0)
        self.nxt = np.full((self.n, length + 1, len(self.items)), -1, dtype=np.int16)
        for i, s in enumerate(seqs):
            for p in range(len(s) - 1, -1, -1):
                self.nxt[i, p] = self.nxt[i, p + 1]
                if s[p] in code:
                    self.nxt[i, p, code[s[p]]] = p

    def mine(self, minsup, max_len=4):
        """Trả về {mẫu: support tuyệt đối} với support >= minsup * số chuỗi."""
        need = max(1, int(np.ceil(minsup * self.n)))
        found = {}

        def grow(prefix, rows, pos):
            nxt = self.nxt[rows, pos]
            counts = (nxt >= 0).sum(axis=0)
            for a in np.flatnonzero(counts >= need):
                pattern = prefix + (self.items[a],)
                found[pattern] = int(counts[a])
                if len(pattern) < max_len:
                    keep = nxt[:, a] >= 0
                    grow(pattern, rows[keep], nxt[keep, a] + 1)

        if self.n:
            grow((), np.arange(self.n), np.zeros(self.n, dtype=int))
        return found

    def contains(self, pattern):
        """Vector bool: chuỗi nào chứa mẫu (cho phép nhảy cách)."""
        ok = np.ones(self.n, dtype=bool)
        pos = np.zeros(self.n, dtype=int)
        for item in pattern:
            if item not in self.items:
                return np.zeros(self.n, dtype=bool)
            hit = self.nxt[np.arange(self.n), pos, self.items.index(item)]
            ok &= hit >= 0
            pos = np.where(ok, hit + 1, 0)
        return ok


def contrast(seqs, patterns):
    """So support hai nhóm; growth rate có làm trơn 0.5; chi bình phương + Benjamini-Hochberg."""
    s = seqs[seqs.group.isin(["success", "risk"])]
    db = SequenceDB(s.seq)
    good = (s.group == "success").to_numpy()
    n1, n0 = good.sum(), (~good).sum()
    if n1 == 0 or n0 == 0:
        raise ValueError("Thiếu một trong hai nhóm")
    rows = []
    for p in patterns:
        has = db.contains(p)
        a, b = int(has[good].sum()), int(has[~good].sum())
        table = [[a, n1 - a], [b, n0 - b]]
        pval = 1.0 if a + b in (0, n1 + n0) else chi2_contingency(table)[1]
        r1, r0 = (a + 0.5) / (n1 + 1), (b + 0.5) / (n0 + 1)
        rows.append({"pattern": " -> ".join(p), "items": p, "length": len(p),
                     "sup_success": a / n1, "sup_risk": b / n0, "diff": a / n1 - b / n0,
                     "growth_rate": max(r1, r0) / min(r1, r0),
                     "infinite_raw": min(a, b) == 0,
                     "favours": "success" if r1 >= r0 else "risk", "p_value": pval})
    out = pd.DataFrame(rows)
    if len(out):
        out["p_adj"] = false_discovery_control(out.p_value.to_numpy(), method="bh")
        out = out.sort_values(["p_adj", "growth_rate"], ascending=[True, False])
    return out


def length_check(seqs, patterns, q=3):
    """Hiệu support (success - risk) trong từng tầng độ dài chuỗi, để kiểm tra nhiễu do độ dài."""
    s = seqs[seqs.group.isin(["success", "risk"])].copy()
    s["stratum"] = pd.qcut(s.seq.map(len).rank(method="first"), q, labels=False)
    rows = []
    for k, part in s.groupby("stratum"):
        db = SequenceDB(part.seq)
        good = (part.group == "success").to_numpy()
        for p in patterns:
            has = db.contains(p)
            diff = has[good].mean() - has[~good].mean() if good.any() and (~good).any() else np.nan
            rows.append({"pattern": " -> ".join(p), "stratum": int(k), "diff": diff})
    return pd.DataFrame(rows).pivot(index="pattern", columns="stratum", values="diff")


def transition_matrix(seqs, items):
    """Xác suất chuyển: chuẩn hoá trong từng sinh viên trước, rồi trung bình (mỗi người một phiếu)."""
    idx = {a: k for k, a in enumerate(items)}
    total = np.zeros((len(items), len(items)))
    voters = np.zeros(len(items))
    for s in seqs:
        m = np.zeros_like(total)
        for x, y in zip(s, s[1:]):
            m[idx[x], idx[y]] += 1
        r = m.sum(axis=1)
        has = r > 0
        total[has] += m[has] / r[has, None]
        voters += has
    probs = np.divide(total, voters[:, None], out=np.zeros_like(total), where=voters[:, None] > 0)
    return pd.DataFrame(probs, index=items, columns=items)


def phase_clicks(clicks, phase):
    """early / middle / pre_exam = ba phần bằng nhau theo độ dài học phần."""
    k = {"early": 0, "middle": 1, "pre_exam": 2}[phase]
    part = np.minimum((3 * clicks.date) // (clicks.module_presentation_length + 1), 2)
    return clicks[part == k]
