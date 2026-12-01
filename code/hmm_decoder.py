"""
Merged-symbol decoder (hidden semi-Markov model, trained with EM).
Hypothesis: the writer spelled each real letter with ONE OR TWO Voynich glyphs
(a "verbose cipher" - e.g. 'qo' or 'ch' or 'dy' could be single letters).
The model knows only the target language's letter statistics; it learns by itself,
from the Voynich text alone, which glyph groups stand for which letters.
Usage (library): import hmm_decoder; see run_pair().
"""
import numpy as np
from collections import Counter

def letter_bigram(words, letters):
    idx = {c: i + 1 for i, c in enumerate(letters)}
    K = len(letters) + 1
    M = np.full((K, K), 0.1)
    for w in words:
        s = [0] + [idx[c] for c in w] + [0]
        for a, b in zip(s, s[1:]):
            M[a, b] += 1
    M[0, 0] = 1e-12
    return M / M.sum(1, keepdims=True)

class Cipher:
    def __init__(self, words, maxlen=12):
        words = [w for w in words if 0 < len(w) <= maxlen]
        self.glyphs = [g for g, _ in Counter(''.join(words)).most_common()]
        gi = {g: i for i, g in enumerate(self.glyphs)}
        self.G = G = len(self.glyphs)
        self.C = G + G * G
        tc = Counter(words)
        self.groups = {}
        for n in range(1, maxlen + 1):
            ts = [w for w in tc if len(w) == n]
            if not ts:
                continue
            A = np.array([[gi[c] for c in w] for w in ts])
            ch1 = A.copy()
            ch2 = np.full_like(A, -1)
            if n > 1:
                ch2[:, 1:] = G + A[:, :-1] * G + A[:, 1:]
            self.groups[n] = (ts, A, np.array([tc[w] for w in ts], float), ch1, ch2)
        self.tokens = words

def em(ci, LMT, iters=40, restarts=6, seed=0):
    K = LMT.shape[0] - 1
    start, trans, end = LMT[0, 1:], LMT[1:, 1:], LMT[1:, 0]
    rng = np.random.default_rng(seed)
    best = (-np.inf, None)
    for r in range(restarts):
        E = rng.dirichlet(np.full(ci.C, 0.3), size=K)            # letter -> glyph-group
        for it in range(iters):
            cnt = np.zeros((ci.C, K)); ll = 0.0
            for n, (ts, A, wts, ch1, ch2) in ci.groups.items():
                T = len(ts)
                f = np.zeros((n + 1, T, K)); fprev = [None] * (n + 1)
                for i in range(1, n + 1):
                    acc = np.zeros((T, K))
                    for s in (1, 2):
                        if i - s < 0:
                            continue
                        cid = ch1[:, i - 1] if s == 1 else ch2[:, i - 1]
                        prev = start[None, :] if i - s == 0 else f[i - s] @ trans
                        acc += prev * E[:, cid].T
                    f[i] = acc
                Pw = f[n] @ end
                Pw = np.maximum(Pw, 1e-300)
                b = np.zeros((n + 1, T, K)); b[n] = end[None, :]
                for i in range(n - 1, 0, -1):
                    acc = np.zeros((T, K))
                    for s in (1, 2):
                        if i + s > n:
                            continue
                        cid = ch1[:, i + s - 1] if s == 1 else ch2[:, i + s - 1]
                        acc += (E[:, cid].T * b[i + s]) @ trans.T
                    b[i] = acc
                for i in range(1, n + 1):
                    for s in (1, 2):
                        if i - s < 0:
                            continue
                        cid = ch1[:, i - 1] if s == 1 else ch2[:, i - 1]
                        prev = start[None, :] if i - s == 0 else f[i - s] @ trans
                        post = prev * E[:, cid].T * b[i] * (wts / Pw)[:, None]
                        np.add.at(cnt, cid, post)
                ll += float((wts * np.log(Pw)).sum())
            E = (cnt.T + 1e-8) / (cnt.T + 1e-8).sum(1, keepdims=True)
        if ll > best[0]:
            best = (ll, E.copy())
    return best

def viterbi(ci, LMT, E):
    K = LMT.shape[0] - 1
    ls, lt, le = np.log(LMT[0, 1:]), np.log(LMT[1:, 1:]), np.log(LMT[1:, 0])
    lE = np.log(E + 1e-300)
    out = {}
    for n, (ts, A, wts, ch1, ch2) in ci.groups.items():
        T = len(ts)
        v = np.full((n + 1, T, K), -np.inf)
        bs = np.zeros((n + 1, T, K), int); bk = np.full((n + 1, T, K), -1)
        for i in range(1, n + 1):
            for s in (1, 2):
                if i - s < 0:
                    continue
                cid = ch1[:, i - 1] if s == 1 else ch2[:, i - 1]
                if i - s == 0:
                    cand = ls[None, :] + lE[:, cid].T; pk = np.full((T, K), -1)
                else:
                    M = v[i - s][:, :, None] + lt[None, :, :]
                    pk = M.argmax(1); cand = M.max(1) + lE[:, cid].T
                upd = cand > v[i]
                v[i] = np.where(upd, cand, v[i]); bs[i] = np.where(upd, s, bs[i]); bk[i] = np.where(upd, pk, bk[i])
        fin = v[n] + le[None, :]
        k = fin.argmax(1)
        for t in range(T):
            i, kk, seq, segs = n, k[t], [], []
            while i > 0:
                s = bs[i, t, kk]; seq.append(kk); segs.append(s)
                nk = bk[i, t, kk]; i -= s; kk = nk
            out[ts[t]] = (seq[::-1], segs[::-1])
    return out

def decode_tokens(ci, LMT, E, letters):
    vit = viterbi(ci, LMT, E)
    dec = [''.join(letters[k] for k in vit[w][0]) for w in ci.tokens]
    return dec, vit
