import pytest

from plant_doctor.agent.plant_doctor_agent import PlantDoctorAgent, Request
from plant_doctor.decision.fusion import fuse
from plant_doctor.domain.risk_models import (TomcastState, environmental_prior, leaf_wetness_hours,
                                             tomcast_dsv, vpd)


def test_vpd_known_value():
    # 25 degC, 50 % RH -> SVP 3.168 kPa, VPD 1.584 kPa (FAO-56 tables)
    assert vpd(25, 50) == pytest.approx(1.584, abs=0.01)
    assert vpd(20, 100) == pytest.approx(0.0)


def test_tomcast_table():
    assert tomcast_dsv(0, 22) == 0
    assert tomcast_dsv(6, 22) == 2
    assert tomcast_dsv(21, 22) == 4
    assert tomcast_dsv(10, 10) == 0  # too cold


def test_tomcast_accumulation_triggers_action():
    s = TomcastState(threshold=15)
    triggered = [s.update(4) for _ in range(4)]
    assert triggered == [False, False, False, True]


def test_leaf_wetness_proxy():
    assert leaf_wetness_hours([95, 92, 80, 60]) == 2


def test_wet_warm_day_favours_early_blight():
    temps = [22] * 24
    rhs = [95] * 14 + [70] * 10
    env = environmental_prior(temps, rhs)
    assert env["early_blight"] == 0.75  # 14 wet h at 22 degC -> DSV 3
    assert env["early_blight"] > env["abiotic_water_stress"]


def test_fusion_flags_conflict():
    img = {"late_blight": 0.7, "early_blight": 0.2, "gray_mold": 0.1}
    env = {"late_blight": 0.01, "early_blight": 0.9, "gray_mold": 0.2}
    dx = fuse(img, env)
    assert dx.needs_follow_up


class StubTools:
    def get_sensor_window(self, plant_id, hours):
        return {"temp": [22] * 24, "rh": [95] * 14 + [70] * 10}

    def get_weather(self, plant_id):
        return {}

    def classify_image(self, image):
        return {"early_blight": 0.85, "septoria_leaf_spot": 0.1, "gray_mold": 0.05}, 0.1

    def image_quality_ok(self, image):
        return image != b"blurry"

    def search_kb(self, query, k=5):
        return [{"id": "KB-1", "text": "Early blight IPM..."}]

    def kb_prior(self, symptoms):
        return {}


def test_agent_end_to_end_with_stubs():
    agent = PlantDoctorAgent(StubTools(), llm=lambda p: "diagnose")
    rep = agent.run(Request("tomato-01", "葉片有褐色輪紋病斑", image=b"img"))
    assert rep.status == "ok"
    assert rep.diagnosis.ranked[0][0] == "early_blight"
    assert agent.run(Request("tomato-01", "?", image=b"blurry")).status == "retake_photo"
