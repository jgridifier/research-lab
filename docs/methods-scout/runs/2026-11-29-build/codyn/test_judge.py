import numpy as np, pytest
import judge as J
rng = np.random.default_rng(1)
def free(T=70, S=10): return 10 + rng.normal(0, 1, (T, S))
def lv(d, name): return next(x["level"] for x in d if x["check"] == name)

def test_shares_fail_pass():
    X = np.abs(free()); Sh = X / X.sum(1, keepdims=True)
    assert lv(J.diagnostics(Sh), "shares") == "fail" and lv(J.diagnostics(X), "shares") == "pass"
    assert lv(J.diagnostics(X, on_shares=True), "shares") == "fail"
def test_min_T_pass_warn_fail():
    assert lv(J.diagnostics(free(70)), "min_T") == "pass"
    assert lv(J.diagnostics(free(40)), "min_T") == "warn"
    assert lv(J.diagnostics(free(12)), "min_T") == "fail"
def test_common_trend_pass_warn():
    assert lv(J.diagnostics(free(70)), "common_trend") == "pass"
    X = free(70) + 1.5 * np.arange(70)[:, None] / 70 * 4
    assert lv(J.diagnostics(X), "common_trend") == "warn"
def test_rank_ties_pass_warn():
    assert lv(J.diagnostics(free(70)), "rank_ties") == "pass"
    X = free(70); X[:, :6] = 5.0                      # six species tied every period
    assert lv(J.diagnostics(X), "rank_ties") == "warn"
def test_missing_pass_warn():
    assert lv(J.diagnostics(free(70)), "missing") == "pass"
    X = free(70); X[rng.random(X.shape) < .2] = np.nan
    assert lv(J.diagnostics(X), "missing") == "warn"
def test_null_test_verdicts():
    X0 = 10 + np.random.default_rng(11).normal(0, 1, (70, 10))   # fixed independent panel (a null draw that is not rejected)
    ok = J.null_test(X0, nboot=199); assert ok["verdict"] == "pass" and "no evidence" in ok["reading"]
    Sh = np.abs(free(70)); Sh = Sh / Sh.sum(1, keepdims=True); assert J.null_test(Sh, nboot=99)["verdict"] == "fail"
    tr = free(70) + 1.5 * np.arange(70)[:, None] / 70 * 4; r = J.null_test(tr, nboot=199); assert r["verdict"] == "warn" and "synchron" in r["reading"]
    assert J.null_test(free(12), nboot=99)["verdict"] == "fail"
