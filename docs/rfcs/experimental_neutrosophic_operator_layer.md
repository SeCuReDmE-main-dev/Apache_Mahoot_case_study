# RFC: Experimental Neutrosophic Operator Layer for QuMat

Status: local 6-branch implementation synchronized  
Related issue: [apache/mahout#1372](https://github.com/apache/mahout/issues/1372)  
Public anchor PR: [apache/mahout#1373](https://github.com/apache/mahout/pull/1373)

## Context and Motivation

QuMat already provides a meaningful operator surface for standard quantum-circuit work:

- unified circuit construction
- standard gate application
- backend dispatch across `qiskit`, `cirq`, and `amazon_braket`
- public-facing positioning as Mahout's quantum-computing layer

At the same time, some research directions require a state carrier that is not reducible to a standard qubit. A conservative first step is to treat that need as a reference-model problem, not a backend-rewrite problem.

The immediate goal is therefore modest:

- define a narrow experimental direction
- keep it separate from production backend semantics
- anchor it in published sources before any broader implementation claims are made

## Problem Statement

Current QuMat supports standard qubit-oriented gates and backend execution, but it does not provide:

- a non-binary state carrier for indeterminacy-bearing operators
- an experimental namespace for non-standard operator families
- a structured comparison surface between standard qubit execution and a richer reference-state model

Without that, the following cannot be explored in a disciplined way:

- neutrobit semantics
- neutrosophic `W/X/Y/Z/H` gates over a `3x3` carrier
- comparison studies that preserve the distinction between:
  - qubit-compatible subspace behavior
  - genuinely 3-state neutrosophic behavior

## Proposed Direction

The implementation program remains conservative and local-first.

Suggested shape:

- a `NeutroBit` reference carrier over `|0>`, `|1>`, and `|I>`
- a `NeutroGate` abstraction for named `3x3` operators
- a first operator family:
  - `W`
  - `X`
  - `Y`
  - `Z`
  - `H`
- local normalization and measurement utilities
- a projection / comparison harness against standard QuMat qubit circuits where comparison is mathematically valid

The first goal is observability and reference semantics, not backend replacement.

## Current Delivery Shape

The real delivery shape is:

- one public upstream docs/RFC anchor PR:
  - `apache/mahout#1373`
- one public RFC discussion issue:
  - `apache/mahout#1372`
- six protected engineering branches in the local case-study repository:
  - `docs/mahout-neutro-case-foundation`
  - `feature/qumat-neutrobit-reference-kernel`
  - `feature/qumat-neutro-gates-wxyz-h`
  - `feature/qumat-fractal-carrier-df-df-ifractal`
  - `feature/qumat-projection-comparison-harness`
  - `docs/mahout-rfc-neutro-layer`

No additional upstream implementation PRs are part of the intended public posture unless maintainers explicitly indicate interest in that direction.

## Why QuMat Is a Good Candidate

QuMat is a reasonable host for this discussion because it already has:

- a unified operator-facing API
- documented standard gate semantics
- explicit backend modularity
- a live kernel-method direction under `MAHOUT-2200`

The fit is real at the level of:

- experimental operator abstraction
- comparison harnesses
- future data-encoding and kernel-method bridges
- non-breaking extension points

The fit is not yet direct at the level of:

- native `3`-state execution on existing QuMat backends
- immediate upstream implementation
- claims that Mahout already supports neutrosophic carriers

## Academic and Technical Foundation

The direct source pack for this direction is documented in:

- [Neutrosophic operator-layer bibliography](../academic/neutrosophic_operator_layer_bibliography.md)
- [Implementation-to-citation map](../academic/implementation_to_citation_map.md)

Those documents define what is:

- source-backed
- local design extension
- unsupported

## Six Phases

### Phase 1 - Documentation foundation

- RFC framing
- bibliography
- implementation-to-citation map
- docs entrypoint links

### Phase 2 - Reference kernel

- `NeutroBit` carrier
- normalization policy
- measurement probabilities
- qubit-subspace projection

Validation target:

- kernel-only test suite passes

### Phase 3 - Gate family

- `NeutroGate`
- `NeutroW`
- `NeutroPauliX`
- `NeutroPauliY`
- `NeutroPauliZ`
- `NeutroHadamard`

Validation target:

- algebraic gate tests pass
- qubit-subspace compatibility checks pass when indeterminacy amplitude is absent

### Phase 4 - Fractal carrier observability

- `compute_df`
- `normalize_df`
- `infer_i_fractal`

Validation target:

- `Df -> dF -> i_fractal` invariants pass
- invalid-context tests prove `i_fractal` is derived, not primitive

### Phase 5 - Projection and comparison harness

- explicit comparison API between neutrobit projection and expected qubit-state behavior
- experiment metadata:
  - `carrier_type`
  - `gate_family`
  - `projection_mode`
  - `measurement_mode`

Validation target:

- comparison tests pass where the mapping is mathematically valid

### Phase 6 - RFC synchronization and pause gate

- synchronize the RFC with the real local branch topology
- record the current delivered state
- hold the public Mahout surface at RFC/docs only until maintainer feedback arrives

## Current Delivered State

At this point, the local engineering program includes:

- phase-2 kernel implementation
- phase-3 gate-family implementation
- phase-4 fractal-carrier observability implementation
- phase-5 comparison harness implementation
- passing local experimental tests for the full current reference layer

The public Mahout-facing surface remains intentionally smaller:

- one RFC issue
- one docs-only PR
- no open upstream implementation PRs beyond that docs anchor

## Local Validation Snapshot

The experimental local suite currently validates:

- `NeutroBit` construction and normalization
- measurement-probability summation
- qubit-subspace projection behavior
- `W/X/Y/Z/H` gate behavior
- qubit-subspace compatibility checks
- `Df -> dF -> i_fractal` invariants
- projection comparison semantics

## Explicit Constraints

This RFC does not propose:

- rewriting QuMat backend modules in the first pass
- changing current production backend semantics
- claiming native neutrobit execution on `qiskit`, `cirq`, or `amazon_braket`
- replacing Mahout's current architecture with a new theory-first model
- opening additional upstream implementation PRs before maintainer feedback

## Maintainer-Safe Ask

Would QuMat accept a narrowly scoped experimental operator-extension discussion that is:

- explicitly separate from production backend semantics
- local-reference-first
- comparison-oriented before implementation-oriented
- grounded in published academic sources

Until that question is answered by maintainers, the implementation branches stay protected on the local case-study side and the public surface remains limited to the RFC issue and docs anchor PR.
