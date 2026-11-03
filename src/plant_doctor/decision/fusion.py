"""Evidence fusion & decision (module ⑦).

Combines three independent evidence sources into a ranked differential
diagnosis:

    score(h) ∝ P_img(h | I)^w_img  ·  prior_env(h | S)^w_env  ·  prior_kb(h | K)^w_kb

Log-linear pooling keeps every source able to veto a hypothesis it strongly
contradicts (e.g. image says "late blight" but there were zero wet hours).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

EPS = 1e-3


@dataclass
class Diagnosis:
    ranked: list[tuple[str, float]]
    confidence: float
    consistent: bool
    needs_follow_up: bool
    notes: list[str] = field(default_factory=list)


def fuse(img_probs: dict[str, float] | None,
         env_prior: dict[str, float],
         kb_prior: dict[str, float] | None = None,
         w_img: float = 1.0, w_env: float = 0.6, w_kb: float = 0.4,
         tau: float = 0.6, ood_score: float = 0.0, ood_limit: float = 0.5) -> Diagnosis:
    """Return the ranked differential diagnosis and whether to ask follow-up questions."""
    notes: list[str] = []
    hypotheses = set(env_prior) | set(img_probs or {}) | set(kb_prior or {})
    if img_probs is None or ood_score > ood_limit:
        notes.append("影像證據缺失或為分布外 (OOD)，僅依環境與知識推論")
        w_img = 0.0
        img_probs = {}

    log_scores = {}
    for h in hypotheses:
        s = w_img * math.log(img_probs.get(h, EPS) + EPS)
        s += w_env * math.log(env_prior.get(h, 0.5) + EPS)
        s += w_kb * math.log((kb_prior or {}).get(h, 0.5) + EPS)
        log_scores[h] = s
    m = max(log_scores.values())
    z = sum(math.exp(v - m) for v in log_scores.values())
    post = {h: math.exp(v - m) / z for h, v in log_scores.items()}
    ranked = sorted(post.items(), key=lambda kv: kv[1], reverse=True)

    top_h, top_p = ranked[0]
    img_top = max(img_probs, key=img_probs.get) if img_probs else None
    consistent = img_top is None or img_top == top_h
    if not consistent:
        notes.append(f"影像最可能為 {img_top}，但環境證據支持 {top_h}：需要追問")
    return Diagnosis(ranked=ranked, confidence=top_p, consistent=consistent,
                     needs_follow_up=(top_p < tau) or not consistent, notes=notes)
