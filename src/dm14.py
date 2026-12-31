"""DM26-14: nap, kiem tra chat luong, lam sach va khai pha chuoi OULAD."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
try:
    from statsmodels.stats.multitest import multipletests
except ImportError:
    multipletests = None

KEY = ["code_module", "code_presentation", "id_student"]
GROUPS = {"Pass": "success", "Distinction": "success", "Fail": "risk", "Withdrawn": "risk"}
VALID_RESULTS = list(GROUPS)


def _bh_adjust(pvalues):
    """Benjamini-Hochberg; statsmodels la phu thuoc chinh, co fallback tu viet."""
    p = np.asarray(pvalues, dtype=float)
    if not len(p):
        return p
    if multipletests is not None:
        return multipletests(p, method="fdr_bh")[1]
    order = np.argsort(p)
    ranked = p[order]
    adj = ranked * len(p) / np.arange(1, len(p) + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out = np.empty_like(adj)
    out[order] = np.minimum(adj, 1.0)
    return out


def load(data_dir, modules=None, chunksize=500_000):
    """Doc OULAD theo chunk; tra ve clicks da kiem tra, studentInfo va courses.

    Quy tac lam sach:
    - chi giu 4 ket qua cuoi ky hop le va module duoc chon;
    - loai ban ghi tuong tac thieu khoa/ ngay / sum_click, sum_click am;
    - gop cac ban ghi cung khoa tuong tac (student, hoc phan, dot, resource, date);
    - doi chieu khoa resource, giu activity_type='unknown' neu khong khop de bao cao;
    - chi giu ngay 0..do dai hoc phan cho phan tich hanh vi trong hoc phan.
    Ngay am duoc dem va bao cao truoc khi loai, khong bi coi la loi tu dong.
    """
    d = Path(data_dir)
    required = ["studentInfo.csv", "courses.csv", "vle.csv", "studentVle.csv"]
    missing = [x for x in required if not (d / x).exists()]
    if missing:
        raise FileNotFoundError(f"Thieu file OULAD trong {d}: {missing}")

    raw_info = pd.read_csv(d / "studentInfo.csv", na_values="?")
    n_info_raw = len(raw_info)
    dup_info = int(raw_info.duplicated(KEY).sum())
    missing_info = int(raw_info[KEY + ["final_result"]].isna().any(axis=1).sum())
    info = raw_info.dropna(subset=KEY + ["final_result"]).copy()
    info = info[info.final_result.isin(VALID_RESULTS)].copy()
    if modules:
        info = info[info.code_module.isin(modules)].copy()
    # studentInfo duoc ky vong duy nhat theo 3 cot khoa; chi loai khoa lap sau khi ghi nhan.
    info = info.drop_duplicates(KEY, keep="first")
    info["group"] = info["final_result"].map(GROUPS)

    courses = pd.read_csv(d / "courses.csv")
    if modules:
        courses = courses[courses.code_module.isin(modules)].copy()
    courses = courses.drop_duplicates(["code_module", "code_presentation"])

    vle = pd.read_csv(d / "vle.csv", usecols=["id_site", "code_module", "code_presentation", "activity_type"])
    if modules:
        vle = vle[vle.code_module.isin(modules)]
    vle = vle.drop_duplicates(["id_site", "code_module", "code_presentation"])

    parts = []
    raw_rows = invalid_rows = negative_click_rows = negative_date_rows = 0
    for chunk in pd.read_csv(d / "studentVle.csv", chunksize=chunksize):
        raw_rows += len(chunk)
        if modules:
            chunk = chunk[chunk.code_module.isin(modules)]
        required_keys = KEY + ["id_site", "date", "sum_click"]
        bad_key = chunk[required_keys].isna().any(axis=1)
        invalid_rows += int(bad_key.sum())
        negative_click_rows += int((chunk["sum_click"] < 0).sum())
        negative_date_rows += int((chunk["date"] < 0).sum())
        chunk = chunk.loc[~bad_key & (chunk.sum_click >= 0)].copy()
        if len(chunk):
            parts.append(chunk.groupby(KEY + ["id_site", "date"], as_index=False, observed=True).sum_click.sum())

    if not parts:
        raise ValueError("Khong con tuong tac hop le sau loc. Kiem tra MODULES va du lieu.")
    # Gom lai lan nua: cung mot khoa co the nam o hai chunk khac nhau.
    clicks = (pd.concat(parts, ignore_index=True)
              .groupby(KEY + ["id_site", "date"], as_index=False, observed=True).sum_click.sum())
    before_join = len(clicks)
    clicks = clicks.merge(vle, on=["id_site", "code_module", "code_presentation"],
                          how="left", validate="m:1")
    unknown_count = int(clicks.activity_type.isna().sum())
    clicks["activity_type"] = clicks.activity_type.fillna("unknown").astype(str)

    clicks = clicks.merge(courses[["code_module", "code_presentation", "module_presentation_length"]],
                          on=["code_module", "code_presentation"], how="inner", validate="m:1")
    before_date_filter = len(clicks)
    clicks = clicks[(clicks.date >= 0) &
                    (clicks.date <= clicks.module_presentation_length)].copy()

    # Chi giu tuong tac cua sinh vien co thong tin ket qua hop le trong pham vi phan tich.
    before_student_filter = len(clicks)
    clicks = clicks.merge(info[KEY], on=KEY, how="inner", validate="m:1")
    after_student_filter = len(clicks)

    audit = pd.DataFrame([
        ("studentInfo: dong goc", n_info_raw),
        ("studentInfo: khoa lap (ghi nhan truoc xu ly)", dup_info),
        ("studentInfo: dong thieu khoa/ket qua", missing_info),
        ("studentInfo: dong sau loc ket qua/module/khoa", len(info)),
        ("studentVle: dong goc doc qua cac chunk", raw_rows),
        ("studentVle: dong thieu khoa/ ngay / click", invalid_rows),
        ("studentVle: dong sum_click am (kiem tra)", negative_click_rows),
        ("studentVle: dong date am (kiem tra, khong dua vao chuoi)", negative_date_rows),
        ("Tuong tac da gom khoa truoc noi", before_join),
        ("Tuong tac khong tim thay activity_type", unknown_count),
        ("Tuong tac truoc loc ngay", before_date_filter),
        ("Tuong tac bi loai do ngoai khoang hoc phan", before_date_filter - len(clicks)),
        ("Tuong tac truoc doi chieu sinh vien", before_student_filter),
        ("Tuong tac sau doi chieu sinh vien", after_student_filter),
    ], columns=["chi_tieu", "so_luong"])
    clicks.attrs["audit"] = audit
    clicks.attrs["unknown_activity_count"] = unknown_count
    return clicks, info, courses


def split_students(info, frac=0.7, seed=42):
    """Chia theo khoa sinh vien; mot id_student chi nam mot phan discovery/confirm."""
    ids = np.array(sorted(info[KEY].drop_duplicates()["id_student"].unique()))
    np.random.default_rng(seed).shuffle(ids)
    return set(ids[: int(len(ids) * frac)])


def rare_types(clicks, discovery_ids, min_share=0.01):
    """Gop loai hoat dong hiem thanh other; nguong tinh tren discovery."""
    subset = clicks[clicks.id_student.isin(discovery_ids)]
    share = subset.activity_type.value_counts(normalize=True)
    return set(clicks.activity_type.unique()) - set(share[share >= min_share].index)


def build_sequences(clicks, unit="day", collapse=False, rare=()):
    """Moi ngay/tuan chon loai co tong click lon nhat; khong tu suy dien thu tu trong cung ngay."""
    if unit not in ("day", "week"):
        raise ValueError("unit phai la 'day' hoac 'week'")
    c = clicks.assign(item=clicks.activity_type.where(~clicks.activity_type.isin(rare), "other"),
                      t=clicks.date if unit == "day" else clicks.date // 7)
    g = c.groupby(KEY + ["t", "item"], as_index=False, observed=True).sum_click.sum()
    g = g.sort_values(KEY + ["t", "sum_click", "item"],
                      ascending=[True, True, True, True, False, True])
    g = g.drop_duplicates(KEY + ["t"])
    seqs = g.groupby(KEY, observed=True).item.agg(list)
    if collapse:
        seqs = seqs.map(lambda s: [x for i, x in enumerate(s) if i == 0 or x != s[i - 1]])
    return seqs.rename("seq").reset_index()


class SequenceDB:
    """PrefixSpan-like sequential pattern mining using next-occurrence projections."""
    def __init__(self, seqs, items=None):
        seqs = list(seqs)
        self.items = list(items) if items is not None else sorted({x for s in seqs for x in s})
        code = {a: k for k, a in enumerate(self.items)}
        self.n = len(seqs)
        length = max((len(s) for s in seqs), default=0)
        self.nxt = np.full((self.n, length + 1, len(self.items)), -1, dtype=np.int32)
        for i, s in enumerate(seqs):
            for p in range(len(s) - 1, -1, -1):
                self.nxt[i, p] = self.nxt[i, p + 1]
                if s[p] in code:
                    self.nxt[i, p, code[s[p]]] = p

    def mine(self, minsup, max_len=4):
        if not (0 < minsup <= 1):
            raise ValueError("minsup phai nam trong (0, 1].")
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
    """Support, growth rate co lam tron, chi-square va BH-FDR."""
    s = seqs[seqs.group.isin(["success", "risk"])]
    db = SequenceDB(s.seq)
    good = (s.group == "success").to_numpy()
    n1, n0 = int(good.sum()), int((~good).sum())
    if n1 == 0 or n0 == 0:
        raise ValueError("Can co ca hai nhom success va risk.")
    rows = []
    for p in patterns:
        has = db.contains(p)
        a, b = int(has[good].sum()), int(has[~good].sum())
        table = [[a, n1-a], [b, n0-b]]
        pval = float(chi2_contingency(table, correction=False)[1]) if (a+b not in (0, n1+n0)) else 1.0
        r1, r0 = (a + 0.5)/(n1 + 1), (b + 0.5)/(n0 + 1)
        rows.append({"pattern": " -> ".join(p), "items": p, "length": len(p),
                     "n_success": a, "n_risk": b, "sup_success": a/n1, "sup_risk": b/n0,
                     "diff": a/n1-b/n0, "growth_rate": max(r1,r0)/min(r1,r0),
                     "infinite_raw": min(a,b)==0, "favours": "success" if r1 >= r0 else "risk",
                     "p_value": pval})
    columns = ["pattern", "items", "length", "n_success", "n_risk", "sup_success",
               "sup_risk", "diff", "growth_rate", "infinite_raw", "favours", "p_value", "p_adj"]
    out = pd.DataFrame(rows)
    if out.empty:
        return pd.DataFrame(columns=columns)
    out["p_adj"] = _bh_adjust(out.p_value.to_numpy())
    out = out.sort_values(["p_adj", "growth_rate"], ascending=[True, False])
    return out


def length_check(seqs, patterns, q=3):
    s = seqs[seqs.group.isin(["success", "risk"])].copy()
    if s.empty or not patterns:
        return pd.DataFrame()
    s["stratum"] = pd.qcut(s.seq.map(len).rank(method="first"), min(q, len(s)), labels=False, duplicates="drop")
    rows = []
    for k, part in s.groupby("stratum", observed=True):
        db = SequenceDB(part.seq)
        good = (part.group == "success").to_numpy()
        for p in patterns:
            has = db.contains(p)
            diff = has[good].mean() - has[~good].mean() if good.any() and (~good).any() else np.nan
            rows.append({"pattern": " -> ".join(p), "stratum": int(k), "diff": diff})
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).pivot(index="pattern", columns="stratum", values="diff")


def transition_matrix(seqs, items):
    idx = {a: k for k, a in enumerate(items)}
    total = np.zeros((len(items), len(items)))
    voters = np.zeros(len(items))
    for seq in seqs:
        m = np.zeros_like(total)
        for x, y in zip(seq, seq[1:]):
            if x in idx and y in idx:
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


ATTRS = ["age_band", "highest_education", "prev_attempts", "credits"]


def add_attributes(info):
    """4 thuộc tính bổ sung; num_of_prev_attempts và studied_credits được chia nhóm."""
    return info.assign(
        prev_attempts=pd.cut(info.num_of_prev_attempts, [-1, 0, 1, np.inf], labels=["0", "1", "2+"]).astype(str),
        credits=pd.cut(info.studied_credits, [0, 60, 120, np.inf], labels=["<=60", "61-120", ">120"]).astype(str))


def contrast_by_attribute(seqs, patterns, attr, min_n=30):
    """Support đạt / không đạt của từng mẫu trong từng nhóm thuộc tính (bỏ nhóm quá nhỏ)."""
    rows = []
    for value, part in seqs[seqs.group.isin(["success", "risk"])].groupby(attr):
        good = (part.group == "success").to_numpy()
        n1, n0 = int(good.sum()), int((~good).sum())
        if min(n1, n0) < min_n:
            continue
        db = SequenceDB(part.seq)
        for p in patterns:
            has = db.contains(p)
            s1, s0 = has[good].mean(), has[~good].mean()
            rows.append({"attribute": attr, "value": value, "pattern": " -> ".join(p), "n_success": n1,
                         "n_risk": n0, "sup_success": s1, "sup_risk": s0, "diff": s1 - s0})
    return pd.DataFrame(rows)
