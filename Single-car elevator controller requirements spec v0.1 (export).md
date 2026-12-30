# Single-car elevator controller: requirements spec v0.1

Dec 29, 2026 · @Advay · Draft for review

One car, N ≤ 8 floors (0…N−1), simulated in SimPy on a fixed clock. Out of scope: RTL, multiple cars, acceleration, door buttons, emergency modes.

## 1. Inputs (the ten given, plus operation\_mode)

- **Config:** elevator\_speed\_ms\_s (rated m/s), height\_per\_floor (m, uniform), capacity\_of\_elevator (kg). t\_floor = height ÷ speed, in ticks.
- **Plant, read-only:** current\_floor (while moving, the last floor passed), door\_state, global\_state, current\_load (kg).
- **Call registry, unique sets:** up\_hall\_calls 0…N−2, down\_hall\_calls 1…N−1, registered\_car\_calls 0…N−1.
- **Added, from the engineer’s lever:** operation\_mode, either OPERATIONAL or SERVICE, read as a lever position on every tick. Unless it is OPERATIONAL, the controller makes no state transitions. SERVICE behaviour is out of scope for v1.

## 2. Outputs, state and execution model

Each tick runs a pure step(inputs, state) → (outputs, state′), with no SimPy, clock or randomness. **Outputs (O1), published every tick:**

- **motor\_cmd:** up, down or stop. Held until changed; read by the drive.
- **door\_cmd:** open, close or hold. Held until changed; read by the door unit.
- **calls\_served:** a set of (floor, up-hall, down-hall or car), empty on most ticks. Present only on the tick a call is served; the registry clears only these calls.
- **overload\_alarm:** true or false. Held until changed.
- **reason:** a decision code and text, such as STOP\_CAR\_CALL f=5. Trace only; it never drives the plant.

**Internal state, exactly this 4-tuple and nothing else (initial value: IDLE, none, 0, off):**

- **mode:** IDLE, MOVING, DOORS\_OPENING, DWELL, OVERLOAD, DOORS\_CLOSING or FAULT. No STOPPING mode, since there is no acceleration.
- **committed direction:** up, down or none. This is the sweep direction; it is none only when idle.
- **dwell timer:** whole ticks from 0 to dwell\_ticks, counting down during DWELL.
- **fault latch:** off or on. Once on, it stays on (O3).

## 3. Service policy (directional collective)

- **F1, F2** With no calls, the car waits where it stopped, doors closed. From idle, it heads for the nearest call; ties follow O4.
- **F3, F4** It stops only for a car call, a hall call in its direction, or the last call ahead. It keeps its direction while any call lies ahead.
- **F5, F6** A call clears only with the car at its floor and doors open; hall calls clear only for the next direction. Doors open, dwell and close, and a matching call extends the dwell or reopens the doors (O4).
- **F7** Invalid inputs are rejected and logged, and never cause motion.

## 4. Safety, liveness and faults

- **Safety, checked every tick:** S1 the motor runs only with doors closed. S2 doors open only when stationary. S3 the car never passes floor 0 or N−1. S4 it never departs overloaded. S5 in a fault, the motor stops and the doors hold.
- **Liveness, with no fault:** L1 every call is served within T\_max = 2(N−1)·t\_floor + (2N−1)·t\_cycle. L2 no call is passed twice in its direction. L3 with no new calls, the car is idle within T\_max.
- **Faults:** E1 overload holds the doors open with the alarm on until the load drops. E2 any error latches a fault, and calls are kept. E3 moving without closed doors is a fault. E4 no input carries a reset (O3).

## 5. Quality requirements (your six properties)

- **Q1, Q2 Design and testing:** every transition has an ID, a guard, a rationale tied to an F, S or E ID, and a unit test. Random call traces check S and L.
- **Q3, Q4 Simulation and explainable code:** seeded, readable scenarios give repeatable per-tick traces of inputs, state, outputs and reason.
- **Q5, Q6 Proof and regression:** an ID-to-test matrix with passing runs, exhaustive checks for N ≤ 4, and a permanent golden-trace scenario for every bug.

## 6. Open decisions (proposed default)

- **O1** Add the outputs above, with door times, dwell and tick as config (2 s, 2 s, 3 s, 100 ms)? (Yes)
- **O2** Use the rated speed, not a live reading, and make N configurable from 2 to 8? (Yes)
- **O3** Is a fault terminal in v1? (Yes; restarting the simulation is the reset)
- **O4** From idle, does the upward call win ties? Do matching calls reopen doors? Is there no full-load bypass? (Yes to all)
- **O5** Keep step() integer-only with bounded state, so an FPGA target stays possible? (Yes)
