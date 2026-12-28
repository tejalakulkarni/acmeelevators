# Single-car elevator controller: requirements spec v0.1

Dec 29, 2026 · @Advay · Draft for review

This spec covers one car serving N ≤ 8 floors (0…N−1), simulated in SimPy on a fixed clock. It states what must hold and how that is proven. Out of scope: RTL, multiple cars, acceleration, door buttons, emergency modes. IDs are permanent and never reused.

## 1. Inputs (unchanged, classified by owner)

- **Config:** elevator\_speed\_ms\_s (rated m/s), height\_per\_floor (m, uniform), capacity\_of\_elevator (kg). t\_floor = height ÷ speed, in ticks.
- **Plant, read-only:** current\_floor (while moving, the last floor passed), door\_state, global\_state, current\_load (kg).
- **Call registry, unique sets:** up\_hall\_calls 0…N−2, down\_hall\_calls 1…N−1, registered\_car\_calls 0…N−1.

## 2. Outputs and execution model

Proposed outputs (O1): motor\_cmd (up, down or stop), door\_cmd (open, close or hold), calls\_served (the registry clears only these), overload\_alarm and a per-tick reason code. Internal state is exactly the 4-tuple (mode, committed direction, dwell timer, fault latch) and nothing else, so it stays bounded. The modes are IDLE, MOVING, DOORS\_OPENING, DWELL, OVERLOAD, DOORS\_CLOSING and FAULT. Direction is held separately, and with no acceleration modelled there is no STOPPING mode. Each tick runs a pure step(inputs, state) → (outputs, state) with no SimPy, clock or randomness, so equal input traces give equal output traces.

## 3. Service policy (directional collective)

- **F1** With no calls, the car waits where it is, stopped, with doors closed.
- **F2** From idle, it heads for the nearest call; ties follow O4.
- **F3** It stops only for a car call, a hall call in its direction, or the last call ahead.
- **F4** It keeps its direction while any call lies ahead.
- **F5** A call clears only with the car at its floor and doors open; hall calls only for the next direction.
- **F6** Doors open, dwell and close. A matching call extends the dwell or reopens the doors (O4).
- **F7** Invalid inputs are rejected and logged, and never cause motion.

## 4. Safety, liveness and faults

- **Safety, checked every tick (one violation fails the run):** S1 the motor runs only with doors closed. S2 doors open only when stationary. S3 the car never passes floor 0 or N−1. S4 it never departs overloaded. S5 in a fault, the motor stops and the doors hold.
- **Liveness, with no fault or lasting overload:** L1 every call is served within T\_max = 2(N−1)·t\_floor + (2N−1)·t\_cycle. L2 no call is passed twice in its direction. L3 with no new calls, the car is idle within T\_max.
- **Faults:** E1 on overload, the doors stay open and overload\_alarm is raised until the load drops. E2 an error in either state latches a fault and keeps all calls. E3 moving with doors not closed is a fault. E4 no input carries a reset (O3).

## 5. Quality requirements (your six properties)

- **Q1 Explainable design:** every transition has an ID, a guard and a rationale tied to an F, S or E ID.
- **Q2 Testing:** one unit test per transition, plus random call traces checked against S and L.
- **Q3 Simulation:** readable scenario files and fixed seeds give repeatable traces.
- **Q4 Explainable code:** a per-tick trace of inputs, state, outputs and reason, shown as a timeline.
- **Q5 Convincing:** an ID-to-test matrix with passing runs, plus exhaustive checks for N ≤ 4.
- **Q6 Regression:** every bug becomes a permanent scenario with a golden trace.

## 6. Open decisions (proposed default)

- **O1** Should the outputs above be added? (Yes) Should door times, dwell and tick be config? (Yes: 2 s, 2 s, 3 s, 100 ms)
- **O2** Is speed the rated value or a live reading? (Rated) Is N configurable? (Yes, from 2 to 8)
- **O3** Is a fault terminal in v1? (Yes; restarting the simulation is the reset)
- **O4** Which equidistant call wins from idle? (Upward) Do matching calls reopen doors? (Yes) Is there a full-load bypass? (No)
- **O5** Should step() stay integer-only with bounded state? (Yes, so an FPGA target stays possible)
