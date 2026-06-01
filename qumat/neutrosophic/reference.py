#
# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements.  See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License.  You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import numpy as np


def _as_complex_vector(state: Any) -> np.ndarray:
    vector = np.asarray(state, dtype=complex).reshape(3)
    return vector


@dataclass(frozen=True)
class NeutroBit:
    """Three-state local carrier over |0>, |1>, and |I>."""

    alpha: complex
    beta: complex
    gamma: complex

    def vector(self) -> np.ndarray:
        return np.array([self.alpha, self.beta, self.gamma], dtype=complex)

    def norm_squared(self) -> float:
        return float(np.sum(np.abs(self.vector()) ** 2).real)

    def normalize(self) -> "NeutroBit":
        norm = np.sqrt(self.norm_squared())
        if np.isclose(norm, 0.0):
            raise ValueError("Cannot normalize the zero neutrobit.")
        normalized = self.vector() / norm
        return NeutroBit(*normalized.tolist())

    def measurement_probabilities(self) -> Dict[str, float]:
        normalized = self.normalize().vector()
        probabilities = np.abs(normalized) ** 2
        return {
            "|0>": float(probabilities[0].real),
            "|1>": float(probabilities[1].real),
            "|I>": float(probabilities[2].real),
        }

    def project_to_qubit_subspace(self, normalize: bool = True) -> np.ndarray:
        vector = self.vector()[:2].astype(complex)
        if not normalize:
            return vector
        norm = np.sqrt(float(np.sum(np.abs(vector) ** 2).real))
        if np.isclose(norm, 0.0):
            raise ValueError("Cannot normalize an empty qubit projection.")
        return vector / norm

    @classmethod
    def from_vector(cls, state: Any, normalize: bool = False) -> "NeutroBit":
        vector = _as_complex_vector(state)
        bit = cls(*vector.tolist())
        return bit.normalize() if normalize else bit


@dataclass(frozen=True)
class NeutroGate:
    """Named linear operator over the local 3-state carrier."""

    name: str
    matrix: np.ndarray

    def __post_init__(self) -> None:
        matrix = np.asarray(self.matrix, dtype=complex)
        if matrix.shape != (3, 3):
            raise ValueError(f"{self.name} must be a 3x3 matrix.")
        object.__setattr__(self, "matrix", matrix)

    def apply(self, bit: NeutroBit, normalize: bool = True) -> NeutroBit:
        result = self.matrix @ bit.vector()
        return NeutroBit.from_vector(result, normalize=normalize)


SQRT_HALF = 1 / np.sqrt(2)

NeutroPauliX = NeutroGate(
    "X",
    np.array(
        [
            [0, 1, 0],
            [1, 0, 0],
            [0, 0, 1],
        ],
        dtype=complex,
    ),
)

NeutroPauliY = NeutroGate(
    "Y",
    np.array(
        [
            [1, 0, 0],
            [0, 1j, 0],
            [0, 0, 1],
        ],
        dtype=complex,
    ),
)

NeutroPauliZ = NeutroGate(
    "Z",
    np.array(
        [
            [1, 0, 0],
            [0, -1, 0],
            [0, 0, -1],
        ],
        dtype=complex,
    ),
)

NeutroW = NeutroGate(
    "W",
    np.array(
        [
            [SQRT_HALF, 0, 0],
            [0, SQRT_HALF, 0],
            [SQRT_HALF, SQRT_HALF, 1],
        ],
        dtype=complex,
    ),
)

NeutroHadamard = NeutroGate(
    "H",
    np.array(
        [
            [SQRT_HALF, SQRT_HALF, 0],
            [SQRT_HALF, -SQRT_HALF, 0],
            [0, 0, 1],
        ],
        dtype=complex,
    ),
)


def compute_df(observation_context: Dict[str, Any]) -> float:
    """Compute the local measurable carrier before any fractal inference."""
    local_complexity = float(observation_context["local_complexity"])
    attractor_distance = float(observation_context.get("attractor_distance", 0.0))
    time_gap = float(observation_context.get("time_gap", 0.0))
    alpha = float(observation_context.get("alpha", 1.0))
    beta = float(observation_context.get("beta", 0.0))
    gamma = float(observation_context.get("gamma", 0.0))
    if not np.isclose(alpha + beta + gamma, 1.0):
        raise ValueError("alpha + beta + gamma must equal 1.")
    return alpha * local_complexity + beta * attractor_distance + gamma * time_gap


def normalize_df(
    df: float,
    dmin: float,
    dmax: float,
    omega: Optional[str] = None,
    tau: Optional[str] = None,
) -> float:
    """Return dF, the normalized measurable carrier."""
    del omega, tau
    if dmax <= dmin:
        raise ValueError("dmax must be greater than dmin.")
    if df < dmin or df > dmax:
        raise ValueError("df must remain inside [dmin, dmax].")
    return (df - dmin) / (dmax - dmin)


def infer_i_fractal(dF: float, validity_context: Dict[str, Any]) -> Dict[str, Any]:
    """Derive i_fractal conditionally from dF and an explicit validity context."""
    if dF < 0.0 or dF > 1.0:
        raise ValueError("dF must remain inside [0, 1].")

    valid = bool(validity_context.get("fractal_carrier_valid", False))
    reason = validity_context.get(
        "reason",
        "local complexity must correspond to a valid fractal indeterminacy carrier",
    )
    system = validity_context.get("system", "geometry")

    if not valid:
        return {
            "valid": False,
            "system": system,
            "dF": dF,
            "i_fractal": None,
            "reason": reason,
        }

    return {
        "valid": True,
        "system": system,
        "dF": dF,
        "i_fractal": dF,
        "reason": reason,
    }


def compare_qubit_projection(
    bit: NeutroBit,
    expected_qubit_state: Any,
    gate_family: str,
    projection_mode: str = "normalized-qubit-subspace",
    measurement_mode: str = "statevector-projection",
) -> Dict[str, Any]:
    """Compare a neutrobit projection against an expected qubit-state vector."""
    reference_projection = bit.project_to_qubit_subspace()
    expected_vector = np.asarray(expected_qubit_state, dtype=complex).reshape(2)
    expected_norm = np.sqrt(float(np.sum(np.abs(expected_vector) ** 2).real))
    if np.isclose(expected_norm, 0.0):
        raise ValueError("Expected qubit state cannot be the zero vector.")
    normalized_expected = expected_vector / expected_norm
    delta = reference_projection - normalized_expected
    return {
        "carrier_type": "neutrobit-reference",
        "gate_family": gate_family,
        "projection_mode": projection_mode,
        "measurement_mode": measurement_mode,
        "reference_projection": reference_projection,
        "expected_qubit_state": normalized_expected,
        "l2_distance": float(np.linalg.norm(delta)),
        "matches": bool(np.allclose(reference_projection, normalized_expected)),
    }
