"""Planner & Reasoning Agent (module ③) — skeleton of Algorithm 1 in DESIGN.md.

Proposal stage: the control flow, tool interfaces and guardrails are fixed;
the LLM, image model and data stores are injected so each can be replaced by a
stub in tests and by the real component during implementation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Protocol

from plant_doctor.decision.fusion import Diagnosis, fuse
from plant_doctor.domain.risk_models import environmental_prior

MAX_FOLLOW_UPS = 2


class Tools(Protocol):
    def get_sensor_window(self, plant_id: str, hours: int) -> dict: ...
    def get_weather(self, plant_id: str) -> dict: ...
    def classify_image(self, image: bytes) -> tuple[dict[str, float], float]: ...  # probs, ood
    def image_quality_ok(self, image: bytes) -> bool: ...
    def search_kb(self, query: str, k: int = 5) -> list[dict]: ...
    def kb_prior(self, symptoms: list[str]) -> dict[str, float]: ...


@dataclass
class Request:
    plant_id: str
    question: str
    image: bytes | None = None
    answers: list[str] = field(default_factory=list)  # replies to follow-up questions


@dataclass
class Report:
    status: str                  # "ok" | "follow_up" | "retake_photo" | "refer_expert"
    diagnosis: Diagnosis | None
    recommendations: list[str]
    evidence: list[str]
    citations: list[dict]
    follow_up_questions: list[str] = field(default_factory=list)


class PlantDoctorAgent:
    def __init__(self, tools: Tools, llm: Callable[[str], str]):
        self.tools = tools
        self.llm = llm

    def run(self, req: Request) -> Report:
        # 01-03 intent analysis & decomposition (LLM); kept as a tag here
        intent = self.llm(f"Classify intent (diagnose/care/alert/qa): {req.question}").strip()

        # 04-05 data acquisition + quality gate
        img_probs, ood = None, 0.0
        if req.image is not None:
            if not self.tools.image_quality_ok(req.image):
                return Report("retake_photo", None, [], ["影像品質不足"], [],
                              ["請在自然光下、距葉片約 20-30 cm 重拍病斑正面與背面"])
            img_probs, ood = self.tools.classify_image(req.image)
        window = self.tools.get_sensor_window(req.plant_id, hours=24)

        # 06 analytics: environmental prior from domain risk models
        env = environmental_prior(window["temp"], window["rh"])

        # 07 domain knowledge: retrieval + symptom-based prior
        docs = self.tools.search_kb(req.question + " " + " ".join(req.answers))
        kb = self.tools.kb_prior(req.answers)

        # 08-09 candidate generation, evidence & uncertainty
        dx = fuse(img_probs, env, kb, ood_score=ood)
        if dx.needs_follow_up:
            if len(req.answers) >= MAX_FOLLOW_UPS:
                return Report("refer_expert", dx, ["證據不足，建議送樣至植物醫師/農改場診斷"],
                              dx.notes, docs)
            return Report("follow_up", dx, [], dx.notes, docs, [
                "病斑最先出現在老葉還是新葉？", "病斑是否有同心輪紋或黃色暈環？",
                "最近一週是否改變澆水、施肥或用藥？"])

        # 10-12 IPM-tiered recommendation, grounded on retrieved docs
        top = dx.ranked[0][0]
        rec = self.llm(
            "Using ONLY the sources below, give IPM-tiered advice "
            "(cultural → physical → biological → chemical as last resort) for "
            f"{top} (intent={intent}). Cite sources by id.\n{docs}")
        evidence = [f"影像: {img_probs}", f"環境先驗: {env}"] + dx.notes
        return Report("ok", dx, [rec], evidence, docs)
