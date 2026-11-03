"""Domain-knowledge disease-risk models (Analytics Engine 5b/5c).

These are deterministic, explainable models taken from plant-pathology
practice. They give the agent an *environmental prior* that is independent
of the image classifier, so the two sources of evidence can check each other.

References (see DESIGN.md §6 for the full list):
- Vapour Pressure Deficit: Tetens equation (FAO-56, Allen et al. 1998, eq. 11).
- TOMCAST Disease Severity Values (DSV): derived from the FAST model
  (Madden, Pennypacker & MacNab, 1978, Phytopathology 68:1354-1358), as
  published by Ohio State University Extension for early blight /
  Septoria leaf spot / anthracnose of tomato.
- RH >= 90 % as a leaf-wetness proxy when no wetness sensor is present
  (a common practice in disease-warning systems; must be calibrated locally).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Sequence


# --------------------------------------------------------------------------- VPD
def saturation_vapour_pressure(temp_c: float) -> float:
    """Saturation vapour pressure (kPa), Tetens / FAO-56 eq. 11."""
    return 0.6108 * math.exp(17.27 * temp_c / (temp_c + 237.3))


def vpd(temp_c: float, rh_pct: float) -> float:
    """Vapour pressure deficit (kPa). Low VPD (< 0.4 kPa) favours fungal disease."""
    if not 0 <= rh_pct <= 100:
        raise ValueError(f"RH must be within 0-100 %, got {rh_pct}")
    return saturation_vapour_pressure(temp_c) * (1 - rh_pct / 100)


# ------------------------------------------------------------- leaf wetness
def leaf_wetness_hours(rh_series: Sequence[float], step_minutes: int = 60,
                       wet_sensor: Sequence[bool] | None = None,
                       rh_threshold: float = 90.0) -> float:
    """Leaf-wetness duration (hours) from a wetness sensor, or RH proxy if absent."""
    if wet_sensor is not None:
        wet = [bool(w) for w in wet_sensor]
    else:
        wet = [rh >= rh_threshold for rh in rh_series]
    return sum(wet) * step_minutes / 60


# ------------------------------------------------------------------ TOMCAST
# (temp lower bound, temp upper bound, [(min wet hours, DSV), ...])
_TOMCAST_TABLE = [
    (13.0, 17.0, [(0, 0), (7, 1), (16, 2), (21, 3)]),
    (17.0, 21.0, [(0, 0), (4, 1), (9, 2), (16, 3), (23, 4)]),
    (21.0, 26.0, [(0, 0), (3, 1), (6, 2), (13, 3), (21, 4)]),
    (26.0, 29.0, [(0, 0), (4, 1), (9, 2), (16, 3), (23, 4)]),
]


def tomcast_dsv(wet_hours: float, mean_temp_during_wetness_c: float) -> int:
    """Daily Disease Severity Value (0-4) of the TOMCAST model."""
    t = mean_temp_during_wetness_c
    for lo, hi, rows in _TOMCAST_TABLE:
        if lo <= t < hi or (hi == 29.0 and t == 29.0):
            dsv = 0
            for min_h, value in rows:
                if wet_hours >= min_h:
                    dsv = value
            return dsv
    return 0  # outside 13-29 degC the model assigns no risk


@dataclass
class TomcastState:
    """Accumulated DSV since the last protective action (spray / canopy pruning)."""
    accumulated: int = 0
    threshold: int = 15  # Ohio State: 15-20 DSV; lower value = more conservative

    def update(self, daily_dsv: int) -> bool:
        """Add a day's DSV; returns True when an action is recommended."""
        self.accumulated += daily_dsv
        return self.accumulated >= self.threshold

    def reset(self) -> None:
        self.accumulated = 0


# --------------------------------------------------------------- gray mold
def gray_mold_risk(temps_c: Iterable[float], rhs: Iterable[float]) -> float:
    """Heuristic Botrytis risk in [0, 1]: share of hours with RH>=90 % and 15-25 degC.

    Heuristic placeholder to be calibrated against local greenhouse records
    (Taiwan district agricultural research & extension station guidance).
    """
    hours = list(zip(temps_c, rhs))
    if not hours:
        return 0.0
    favourable = sum(1 for t, rh in hours if 15 <= t <= 25 and rh >= 90)
    return favourable / len(hours)


# ------------------------------------------------------- environment prior
def environmental_prior(temps_c: Sequence[float], rhs: Sequence[float]) -> dict[str, float]:
    """Map a 24-h hourly window to a disease-favourability score per disease (0-1).

    This is the K/S part of P(h | I, S, K): it is *not* a diagnosis, it says how
    much the recent weather supports each candidate pathogen.
    """
    wet = leaf_wetness_hours(rhs)
    wet_temps = [t for t, rh in zip(temps_c, rhs) if rh >= 90] or list(temps_c)
    mean_wet_t = sum(wet_temps) / len(wet_temps)
    dsv = tomcast_dsv(wet, mean_wet_t)
    mean_vpd = sum(vpd(t, rh) for t, rh in zip(temps_c, rhs)) / len(temps_c)
    return {
        "early_blight": dsv / 4,
        "septoria_leaf_spot": dsv / 4,
        "gray_mold": gray_mold_risk(temps_c, rhs),
        # powdery mildew does not need free water and prefers moderate VPD
        "powdery_mildew": 1.0 if wet < 4 and 0.4 <= mean_vpd <= 1.2 else 0.3,
        # abiotic: very high VPD → water stress / leaf scorch
        "abiotic_water_stress": min(1.0, max(0.0, (mean_vpd - 1.5) / 1.5)),
    }
