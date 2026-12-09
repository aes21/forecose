"""Kinetic event impact curve calculations."""

from .const import options

from typing import Literal, Optional

import numpy as np

_TYPES = Literal["insulin", "carbs"]

def _erlang_cdf(t_array: np.ndarray, magnitude: float, sensitivity: float, tau: float, delay: float = 0.0) -> np.ndarray:
    """
    Calculate the cumulative event impact using second-order delay (Erlang CDF).
    """
    t_eff = np.maximum(t_array - delay, 0.0)
    impact = magnitude * sensitivity * (1 - (1 + t_eff / tau) * np.exp(-t_eff / tau))

    return np.clip(impact, a_min=0, a_max=None)

def calculate_event_curve(t_array: np.ndarray, type: _TYPES, units: float, tau: Optional[float] = None, sensitivity: Optional[float] = None, delay: Optional[float] = None) -> np.ndarray:
    """
    Calculates event impact via Erlang CDF.
    """

    if type == "insulin":
        # default 70 minute peak
        t_peak = tau if tau is not None else options.insulin_tau

        # sets a 40 mg/dL drop per unit
        factor = sensitivity if sensitivity is not None else options.insulin_isf

        # default 15 minute onset delay
        t_delay = delay if delay is not None else options.insulin_delay
    else:
        # default 40 minute peak
        t_peak = tau if tau is not None else options.carb_tau

        # sets a 4 mg/dL rise per carb unit (g)
        factor = sensitivity if sensitivity is not None else options.carb_csf

        # default 0 minute onset delay
        t_delay = delay if delay is not None else options.carb_delay

    return _erlang_cdf(t_array, magnitude=units, sensitivity=factor, tau=t_peak, delay=t_delay)