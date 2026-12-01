# -*- coding: utf-8 -*-
"""A股第七轮：py r7.py（算全部，写 results/results7.json）。规则和判定见《事先登记_A股第七轮.md》。
引擎沿用前几轮：engine1.py（开盘买卖、指数统计）、r3.py（收盘买卖、上市日）。"""
import json, os
import numpy as np
import pandas as pd
import engine1 as E1
from engine1 import P, D, T, N, VALID, UNIV, CLOSE, T0, idx_stats, ev_stats, trades_fixed
from r3 import trades_cc, listing_idx
from common import ETF_SIDE, H

E1.THR = 3.1                       # 累计第 57–60 个检验
CODES = P["codes"]


def first_after(ts):
    i = np.searchsorted(D, ts); return int(i) if i < T else None


def reg_lockup():
    out = []
    for j, l in listing_idx().items():
        c = CODES[j]
        star = (c.startswith("sh688") or c.startswith("sh689")) and D[l] >= pd.Timestamp("2019-07-22")
        cy = c.startswith("sz30") and D[l] >= pd.Timestamp("2020-08-24")
        if not (star or cy): continue
        L = first_after(D[l] + pd.Timedelta(days=182))
        if L is not None: out.append((L, j))
    return out


def abnormal(mult):
    C = pd.DataFrame(CLOSE); r = (C / C.shift(10)).values
    prev = np.vstack([np.full(N, np.nan), r[:-1]])
    tt, jj = np.where((r >= mult) & ~(prev >= mult) & VALID); return list(zip(tt, jj))


NEXT = pd.DatetimeIndex(list(D[1:]) + [D[-1] + pd.Timedelta(days=1)])


def fourth_wed():
    out = []
    for y in range(2015, 2027):
        for m in range(1, 13):
            w = [d for d in pd.date_range(pd.Timestamp(y, m, 1), periods=28) if d.weekday() == 2 and d.month == m][3]
            if w >= pd.Timestamp("2015-02-09"): out.append(w)
    return out


def opx_pos(mode):
    pos = np.ones(T); fw = fourth_wed(); fws = set(fw)
    wk = {w - pd.Timedelta(days=2) for w in fw}                       # 那一周的星期一
    pre = set()
    for w in fw:
        i = np.searchsorted(D, w)
        if i < T and D[i] == w: pre |= set(D[max(0, i - 3):i])
    for t in range(T):
        d = NEXT[t]
        if mode == "week": hit = (d - pd.Timedelta(days=d.weekday())) in wk
        elif mode == "day": hit = d in fws
        else: hit = d in pre
        if hit: pos[t] = 0.0
    return pos


def newyear_pos(n):
    pos = np.zeros(T)
    s = pd.Series(np.arange(T), index=D)
    for y, g in s.groupby(D.year):
        f = g.values[0]
        if f - 1 >= 0: pos[f - 1:f - 1 + n] = 1.0
    return pos


def lhb(need_amp=True):
    with np.errstate(invalid="ignore", divide="ignore"):
        chg = P["raw_close"] / P["ref"] - 1; amp = (P["raw_high"] - P["raw_low"]) / P["ref"]
    m = VALID & (chg >= 0.07) & ~P["close_up"]
    if need_amp: m &= amp >= 0.15
    return m


def main():
    R = {}

    def run(key, mk, variants, cap=False):
        st = ev_stats(mk(1.0)); st["t_cost2"] = ev_stats(mk(2.0))["t"]; z = ev_stats(mk(0.0)); st["mean_cost0"], st["t_cost0"] = z["mean"], z["t"]
        st["variants"] = {k: {kk: ev_stats(f())[kk] for kk in ("mean", "t", "n")} for k, f in variants.items()}
        st["verdict"], st["criteria"] = E1.verdict(st, st["variants"], False); st["kind"] = "event"
        if cap and st["verdict"] == "通过": st["verdict"] = "待观察"
        R[key] = st; print(key, st["verdict"], "超额 %+.3f%% t %.2f n %d" % (100 * st["mean"], st["t"], st["n"]), flush=True)

    lk = reg_lockup(); nu = dict(need_univ=False)
    run("G01", lambda c: trades_cc([(l + 5, j, l + 25) for l, j in lk], c, **nu),
        {"L 当天买": lambda: trades_cc([(l, j, l + 20) for l, j in lk], **nu), "持有 60 天": lambda: trades_cc([(l + 5, j, l + 65) for l, j in lk], **nu)}, cap=True)
    a2, a15 = abnormal(2.0), abnormal(1.5)
    run("G02", lambda c: trades_cc([(t, j, t + 10) for t, j in a2], c),
        {"涨到 1.5 倍": lambda: trades_cc([(t, j, t + 10) for t, j in a15]), "持有 20 天": lambda: trades_cc([(t, j, t + 20) for t, j in a2])})

    def ix(key, pos, code, variants):
        st = idx_stats(pos, code); st["t_cost2"] = idx_stats(pos, code, side=2 * ETF_SIDE, shift=False)["t"]
        z = idx_stats(pos, code, side=0.0, shift=False); st["mean_cost0"], st["t_cost0"] = z["mean"], z["t"]
        st["variants"] = {k: {kk: idx_stats(*f(), shift=False)[kk] for kk in ("mean", "t")} for k, f in variants.items()}
        st["verdict"], st["criteria"] = E1.verdict(st, st["variants"], True); st["kind"] = "index"; st["code"] = code; R[key] = st
        print(key, st["verdict"], "择时超额 %+.2f%%/年 t %.2f p %s" % (100 * st["mean"], st["t"], st.get("shift_p")), flush=True)

    hs, zz = "sh000300", "sh000852"
    ix("G03", opx_pos("week"), hs, {"只空到期日": lambda: (opx_pos("day"), hs), "只空到期前 3 天": lambda: (opx_pos("pre"), hs)})
    ix("G04", newyear_pos(5), hs, {"前 3 天": lambda: (newyear_pos(3), hs), "中证1000": lambda: (newyear_pos(5), zz)})
    s1, s2 = lhb(True), lhb(False)
    run("G05", lambda c: trades_fixed(s1, 3, cost=c), {"不看振幅": lambda: trades_fixed(s2, 3), "拿 1 天": lambda: trades_fixed(s1, 1)})
    print("事件数：6个月解禁", len(lk), "严重异动", len(a2))
    os.makedirs(os.path.join(H, "results"), exist_ok=True)
    json.dump(R, open(os.path.join(H, "results", "results7.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1,
              default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o))


if __name__ == "__main__":
    main()
