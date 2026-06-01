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
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qumat.neutrosophic.reference import (
    compare_qubit_projection,
    compute_df,
    infer_i_fractal,
    NeutroBit,
    NeutroHadamard,
    NeutroPauliX,
    NeutroPauliY,
    NeutroPauliZ,
    NeutroW,
    normalize_df,
)


def test_neutrobit_normalization_and_measurement_sum_to_one():
    bit = NeutroBit(1 + 0j, 1 + 0j, 1 + 0j).normalize()
    probabilities = bit.measurement_probabilities()
    assert pytest.approx(sum(probabilities.values())) == 1.0


def test_zero_vector_normalization_is_rejected():
    with pytest.raises(ValueError):
        NeutroBit(0j, 0j, 0j).normalize()


def test_projection_to_qubit_subspace_matches_expected_values():
    bit = NeutroBit(1 / np.sqrt(2), 1 / np.sqrt(2), 0)
    np.testing.assert_allclose(
        bit.project_to_qubit_subspace(),
        np.array([1 / np.sqrt(2), 1 / np.sqrt(2)], dtype=complex),
    )


def test_qubit_projection_rejects_empty_projection_when_normalized():
    with pytest.raises(ValueError):
        NeutroBit(0, 0, 1).project_to_qubit_subspace()


def test_neutrobit_from_vector_accepts_normalized_construction():
    bit = NeutroBit.from_vector([2, 0, 0], normalize=True)
    np.testing.assert_allclose(bit.vector(), np.array([1, 0, 0], dtype=complex))


def test_pauli_x_maps_computational_basis_and_preserves_indeterminacy():
    zero = NeutroBit(1, 0, 0)
    one = NeutroBit(0, 1, 0)
    indeterminate = NeutroBit(0, 0, 1)

    np.testing.assert_allclose(NeutroPauliX.apply(zero).vector(), one.vector())
    np.testing.assert_allclose(NeutroPauliX.apply(one).vector(), zero.vector())
    np.testing.assert_allclose(
        NeutroPauliX.apply(indeterminate).vector(),
        indeterminate.vector(),
    )


def test_pauli_y_and_z_keep_expected_diagonal_form():
    one = NeutroBit(0, 1, 0)
    indeterminate = NeutroBit(0, 0, 1)

    np.testing.assert_allclose(
        NeutroPauliY.apply(one, normalize=False).vector(),
        np.array([0, 1j, 0]),
    )
    np.testing.assert_allclose(
        NeutroPauliZ.apply(indeterminate, normalize=False).vector(),
        np.array([0, 0, -1]),
    )


def test_w_gate_preserves_basis_vector_norms_under_normalized_application():
    for basis in (NeutroBit(1, 0, 0), NeutroBit(0, 1, 0), NeutroBit(0, 0, 1)):
        transformed = NeutroW.apply(basis)
        assert pytest.approx(transformed.norm_squared()) == 1.0


def test_hadamard_matches_standard_qubit_subspace_when_gamma_is_zero():
    zero = NeutroBit(1, 0, 0)
    one = NeutroBit(0, 1, 0)
    standard_h = np.array(
        [
            [1 / np.sqrt(2), 1 / np.sqrt(2)],
            [1 / np.sqrt(2), -1 / np.sqrt(2)],
        ],
        dtype=complex,
    )

    zero_projected = NeutroHadamard.apply(zero).project_to_qubit_subspace()
    one_projected = NeutroHadamard.apply(one).project_to_qubit_subspace()

    np.testing.assert_allclose(
        zero_projected,
        standard_h @ np.array([1, 0], dtype=complex),
    )
    np.testing.assert_allclose(
        one_projected,
        standard_h @ np.array([0, 1], dtype=complex),
    )


def test_pauli_x_matches_standard_qubit_subspace_when_gamma_is_zero():
    state = NeutroBit(1 / np.sqrt(2), 1 / np.sqrt(2), 0)
    projected = NeutroPauliX.apply(state).project_to_qubit_subspace()
    standard_x = np.array([[0, 1], [1, 0]], dtype=complex)
    expected = standard_x @ np.array(
        [1 / np.sqrt(2), 1 / np.sqrt(2)],
        dtype=complex,
    )
    np.testing.assert_allclose(projected, expected)


def test_df_to_dF_to_i_fractal_chain():
    df = compute_df(
        {
            "local_complexity": 0.5,
            "attractor_distance": 0.2,
            "time_gap": 0.1,
            "alpha": 0.5,
            "beta": 0.3,
            "gamma": 0.2,
        }
    )
    dF = normalize_df(df, dmin=0.0, dmax=1.0, omega="Omega", tau="tau")
    result = infer_i_fractal(
        dF,
        {
            "fractal_carrier_valid": True,
            "system": "geometry",
            "reason": "local complexity is accepted as a valid fractal carrier",
        },
    )

    assert pytest.approx(df) == 0.33
    assert pytest.approx(dF) == 0.33
    assert result["valid"] is True
    assert pytest.approx(result["i_fractal"]) == dF


def test_i_fractal_is_not_primitive_when_context_is_invalid():
    result = infer_i_fractal(
        0.4,
        {
            "fractal_carrier_valid": False,
            "system": "geometry",
            "reason": "carrier not justified",
        },
    )
    assert result["valid"] is False
    assert result["i_fractal"] is None


def test_normalize_df_rejects_invalid_bounds_and_out_of_range_values():
    with pytest.raises(ValueError):
        normalize_df(0.2, dmin=1.0, dmax=1.0)
    with pytest.raises(ValueError):
        normalize_df(1.2, dmin=0.0, dmax=1.0)


def test_compare_qubit_projection_matches_hadamard_zero_state():
    zero = NeutroBit(1, 0, 0)
    transformed = NeutroHadamard.apply(zero)
    comparison = compare_qubit_projection(
        transformed,
        expected_qubit_state=np.array([1 / np.sqrt(2), 1 / np.sqrt(2)], dtype=complex),
        gate_family="H",
    )
    assert comparison["carrier_type"] == "neutrobit-reference"
    assert comparison["gate_family"] == "H"
    assert comparison["projection_mode"] == "normalized-qubit-subspace"
    assert comparison["measurement_mode"] == "statevector-projection"
    assert comparison["matches"] is True
    assert pytest.approx(comparison["l2_distance"]) == 0.0


def test_compare_qubit_projection_rejects_zero_expected_state():
    with pytest.raises(ValueError):
        compare_qubit_projection(
            NeutroBit(1, 0, 0),
            expected_qubit_state=np.array([0, 0], dtype=complex),
            gate_family="X",
        )
