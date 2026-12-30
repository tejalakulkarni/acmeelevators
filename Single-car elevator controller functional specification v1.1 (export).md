# Single-car elevator controller: functional specification v1.1

Dec 30, 2026 · @Advay

This spec defines tick by tick how the controller meets the requirements in Doc. It covers behaviour only; the software architecture gets its own document.

## Assumptions

Everything below holds throughout this spec. The tag after each item gives its source: *Decision* is a choice closed in the requirements spec, *Interpretation* is how a decision became a rule, and *FS choice* is a detail this spec adds, accepted at v1 sign-off.

- **A1** The service policy is directional collective (LOOK). An idle car waits where it stopped, and limited reversal is not in v1. *(Requirements F1–F4)*
- **A2** t\_open = t\_close = 2 s, t\_dwell = 3 s and tick = 100 ms, all configurable. *(Decision O1)*
- **A3** elevator\_speed\_ms\_s is the fixed rated speed. With no acceleration, the car stops at a floor instantly. *(Decision O2)*
- **A4** N is configurable from 2 to 8. *(Decision O2)*
- **A5** A fault is cleared only by the lever: FAULT → SERVICE → IDLE. *(Decision O3)*
- **A6** From idle, a tie between two equally near calls goes to the higher floor. *(Decision O4)*
- **A7** A matching call extends the dwell or reopens the doors at most twice per stop. *(Decision O4)*
- **A8** Full-load bypass is not in v1: a nearly full car still stops for every matching hall call. *(Decision O4, revised 30 Dec 2026)*
- **A9** step() uses whole numbers only; seconds and metres become ticks at configuration time. *(Decision O5)*
- **A10** In SERVICE the outputs are forced safe: motor stop, door hold, no alarm. *(Decision O6)*
- **A11** In SERVICE, hall calls are cleared by listing them in calls\_served on every tick, and car calls are kept. *(Decision O6, interpretation)*
- **A12** Leaving SERVICE waits until the car is stationary with doors closed. *(FS choice)*
- **A13** The plant reacts to a tick’s outputs on the next tick, and the registry removes served calls before the next sampling. *(FS choice)*
- **A14** At power-up the car must be stationary with doors closed, or it starts in FAULT. *(FS choice)*
- **A15** Fault checks FC4–FC7 are added to E2 and E3. *(FS choice)*
- **A16** An idle car does not start while overloaded, and doors open only once the drive reports stationary. *(FS choice)*
- **A17** The internal state is a 6-tuple: mode, direction, dwell timer, extensions used, last floor and move timer. FAULT mode replaces the fault latch. *(FS choice, now in requirements §2)*
- **A18** A car with no floor change for t\_stuck = 15 s while moving drives on to the next floor, opens its doors to release passengers and enters FAULT. If the floor is not reached within another 15 s, it stops where it is and enters FAULT. *(Decision O7, 31 Dec 2026)*
- **A19** SC1 assumes rational passengers and no fault, SERVICE or overload, with ride time from doors closed at the origin to doors open at the destination. *(Scenario SC1)*

## 1. Configuration and derived constants

Every value is fixed when the system is configured. Seconds and metres are converted to whole ticks once, outside step(), so step() handles only integers (O5).

| Name | Default | Unit | Inside step() | Source |
| --- | --- | --- | --- | --- |
| N | 8 (range 2–8) | floors | N | O2 |
| height\_per\_floor | building plan | m | via floor\_ticks | input 8 |
| elevator\_speed\_ms\_s | rated speed | m/s | via floor\_ticks | input 7, O2 |
| capacity\_of\_elevator | set at manufacture | kg | capacity | input 9 |
| tick | 100 | ms | the unit of time | O1 |
| t\_open, t\_close | 2 each | s | open\_ticks = close\_ticks = 20 | O1 |
| t\_dwell | 3 | s | dwell\_ticks = 30 | O1 |
| t\_floor | height ÷ speed | s | floor\_ticks = ⌈height ÷ (speed × tick)⌉ | derived |
| t\_stuck | 15 | s | stuck\_ticks = 150; must exceed floor\_ticks | O7 |
| max\_extensions | 2 | per stop | max\_ext = 2 | F6 |

Derived bounds: t\_cycle = open\_ticks + dwell\_ticks + close\_ticks = 70 ticks, and t\_stop = 3 × t\_cycle = 210 ticks. floor\_ticks rounds up, so the SC1 and L1 bounds stay safe. The controller never times the doors itself: it waits for door\_state. open\_ticks and close\_ticks are used only by the plant model and the bounds.

## 2. Per-tick execution and internal state

Each tick k runs these steps in this order, with nothing else in between:

1. Sample the eleven inputs: the ten given plus operation\_mode.
2. Validate the calls (F7). Out-of-range floors and duplicates are dropped and logged as INPUT\_REJECTED. What remains is C, U and D, and A = C ∪ U ∪ D.
3. Run the supervisor (§3). If it changes the mode, skip step 4.
4. Run the mode logic (§4). Exactly one row of the transition table fires.
5. Compute the outputs from the new mode and this tick’s actions (§5).
6. Set last\_floor := current\_floor.
7. Write one trace record: tick, inputs, state before and after, outputs and reason code (§8).

The plant reacts to tick k’s outputs at tick k + 1. An *arrival event* is a tick where mode is MOVING or STUCK\_STOPPING and current\_floor ≠ last\_floor.

| Field | Values | Initial | Changes |
| --- | --- | --- | --- |
| mode | IDLE, MOVING, DOORS\_OPENING, DWELL, OVERLOAD, DOORS\_CLOSING, STUCK\_STOPPING, RELEASE, FAULT, SERVICE | IDLE | §3 and §4 |
| d (committed direction) | up, down, none | none | On leaving IDLE, on each stop (set to d′) and at departure |
| dwell | 0 … dwell\_ticks | 0 | Set to dwell\_ticks on entering DWELL or on an extension; minus 1 each DWELL tick |
| ext | 0, 1, 2 | 0 | 0 on each stop; plus 1 per extension or reopen |
| last\_floor | 0 … N−1 | current\_floor at power-up | End of every tick |
| move\_timer | 0 … stuck\_ticks | 0 | 0 on entering MOVING or STUCK\_STOPPING, on each arrival, and in every other mode; plus 1 on each other tick in those two modes |

At power-up the car must be stationary with doors closed. Otherwise the first tick enters FAULT, which only an engineer can clear (O3).

## 3. Supervisor: SERVICE and FAULT

The supervisor runs before the mode logic and checks these rules in order; the first that matches wins. The lever comes first, so an engineer can always take the car, even from FAULT (O3).

1. **Enter SERVICE.** If operation\_mode = SERVICE and mode ≠ SERVICE: mode := SERVICE, d := none, ext := 0. Reason SERVICE\_ENTER.
2. **Stay in SERVICE.** If mode = SERVICE and operation\_mode = SERVICE: no change. Reason SERVICE\_HOLD.
3. **Leave SERVICE.** If mode = SERVICE and operation\_mode = OPERATIONAL: when global\_state = stationary and door\_state = closed, mode := IDLE with dwell := 0 and ext := 0 (reason SERVICE\_EXIT). Otherwise the car stays in SERVICE (reason SERVICE\_WAIT\_SAFE).
4. **Enter FAULT.** If mode ∉ {FAULT, SERVICE} and any condition in §7 holds: mode := FAULT. The reason names the condition.
5. **Stay in FAULT.** If mode = FAULT: no change. Reason FAULT\_HOLD.
6. Otherwise, the mode logic in §4 runs.

On every tick in SERVICE, including the entry tick, calls\_served lists every registered hall call, so none survive. Car calls are kept (O6). Leaving SERVICE is the only path out of FAULT: FAULT → SERVICE → IDLE.

## 4. Mode transition table

Within a mode, rows are checked top to bottom and the first that matches fires. Notation: f = current\_floor; over = current\_load > capacity; match(f) = a call at f that clear(f) in §6 would remove. SERVICE and the §7 fault checks are handled by the supervisor (§3). The stuck-car rows are the only places the mode logic itself enters FAULT.

| Mode | # | Guard | Next mode | Actions | Reason | Req |
| --- | --- | --- | --- | --- | --- | --- |
| IDLE | 1 | A = ∅ | IDLE | — | IDLE\_NO\_CALLS | F1 |
| IDLE | 2 | f ∈ A | DOORS\_OPENING | d := up if f ∈ U, else down if f ∈ D, else none; ext := 0 | START\_SERVE\_HERE | F2, F4 |
| IDLE | 3 | door\_state = closed and not over | MOVING | d := toward nearest(f); move\_timer := 0 | START\_MOVE | F2, S4 |
| IDLE | 4 | otherwise | IDLE | — | IDLE\_BLOCKED | F1 |
| MOVING | 1 | arrival at f and stop(f) | DOORS\_OPENING | d := d′(f); ext := 0 | STOP\_CAR\_CALL, STOP\_HALL\_CALL or STOP\_LAST\_CALL | F3, F4 |
| MOVING | 2 | arrival at f | MOVING | move\_timer := 0 | PASS | F3 |
| MOVING | 3 | move\_timer = stuck\_ticks | STUCK\_STOPPING | move\_timer := 0 | STUCK\_ALARM | E5 |
| MOVING | 4 | otherwise | MOVING | move\_timer := move\_timer + 1 | TRAVEL | E5 |
| STUCK\_STOPPING | 1 | arrival at f | RELEASE | — | STUCK\_ARRIVED | E5 |
| STUCK\_STOPPING | 2 | move\_timer = stuck\_ticks | FAULT | — | FAULT\_STUCK | E5 |
| STUCK\_STOPPING | 3 | otherwise | STUCK\_STOPPING | move\_timer := move\_timer + 1 | STUCK\_DRIVING | E5 |
| RELEASE | 1 | door\_state = open | FAULT | — | FAULT\_STUCK\_RELEASED | E5 |
| RELEASE | 2 | otherwise | RELEASE | — | RELEASE\_WAIT | E5 |
| DOORS\_OPENING | 1 | door\_state = open | DWELL | dwell := dwell\_ticks | DOORS\_OPEN | F6 |
| DOORS\_OPENING | 2 | otherwise | DOORS\_OPENING | — | WAIT\_OPEN | F6 |
| DWELL | 1 | over | OVERLOAD | — | OVERLOAD\_ON | E1 |
| DWELL | 2 | match(f) and ext < 2 | DWELL | dwell := dwell\_ticks; ext := ext + 1 | DWELL\_EXTEND | F6 |
| DWELL | 3 | dwell = 0 | DOORS\_CLOSING | — | DWELL\_DONE | F6 |
| DWELL | 4 | otherwise | DWELL | dwell := dwell − 1 | DWELL\_WAIT | F6 |
| OVERLOAD | 1 | not over | DWELL | dwell := dwell\_ticks | OVERLOAD\_OFF | E1 |
| OVERLOAD | 2 | otherwise | OVERLOAD | — | OVERLOAD\_HOLD | E1, S4 |
| DOORS\_CLOSING | 1 | over | DOORS\_OPENING | not counted in ext | REOPEN\_OVERLOAD | E1 |
| DOORS\_CLOSING | 2 | match(f) and ext < 2 | DOORS\_OPENING | ext := ext + 1 | REOPEN\_CALL | F6 |
| DOORS\_CLOSING | 3 | door\_state = closed and next\_dir(d, f) ≠ none | MOVING | d := next\_dir(d, f); move\_timer := 0 | DEPART | F4 |
| DOORS\_CLOSING | 4 | door\_state = closed | IDLE | d := none | IDLE\_AFTER\_STOP | F1, F4 |
| DOORS\_CLOSING | 5 | otherwise | DOORS\_CLOSING | — | WAIT\_CLOSED | F6 |

A matching call that arrives after the two extensions are used is still cleared while the doors are open (§5). It just no longer holds the doors.

## 5. Outputs by mode

Outputs depend only on the mode after this tick’s transition. So on an arrival tick the motor stops at once, and on a departure tick it starts at once. reason is written on every tick (§8).

| Mode | motor\_cmd | door\_cmd | calls\_served | overload\_alarm |
| --- | --- | --- | --- | --- |
| IDLE | stop | hold | ∅ | off |
| MOVING | d (up or down) | hold | ∅ | off |
| DOORS\_OPENING | stop | open once global\_state = stationary, else hold | ∅ | off |
| DWELL | stop | hold | clear(f) | off |
| OVERLOAD | stop | open | clear(f) | on |
| DOORS\_CLOSING | stop | close | ∅ | off |
| STUCK\_STOPPING | d (up or down) | hold | ∅ | off |
| RELEASE | stop | open once global\_state = stationary, else hold | ∅ | off |
| FAULT | stop | hold | ∅ | off |
| SERVICE | stop | hold | every registered hall call | off |

The call registry removes the calls in calls\_served before the next tick’s sampling, and listing a call twice is harmless. Waiting for global\_state = stationary before opening keeps S2 true across the one-tick plant delay.

## 6. Call handling functions

These pure functions of the validated calls and the state are the whole service policy. A future policy, such as limited reversal, replaces only this section.

- **Ahead(d, f)** = the floors in A above f if d = up, below f if d = down, and ∅ if d = none.
- **next\_dir(d, f)** = d if Ahead(d, f) ≠ ∅; else the opposite of d if Ahead(opposite, f) ≠ ∅; else none. next\_dir(none, f) = none.
- **nearest(f)** = the floor in A closest to f; on a tie, the higher floor (O4).
- **stop(f)**, at an arrival with d = up or down, is true when any of these holds: f ∈ C; d = up and f ∈ U; d = down and f ∈ D; or Ahead(d, f) = ∅.
- **d′(f)** = next\_dir(d, f). If that is none: up if f ∈ U, else down if f ∈ D, else none (F4).
- **clear(f)** = (f, car) if f ∈ C; (f, up) if f ∈ U and d = up; (f, down) if f ∈ D and d = down (F5).
- **Late direction:** in DWELL or OVERLOAD with d = none, a hall call at f sets d to its direction (up if both) before the outputs are computed (F4).

Worked example (N = 8): the car leaves floor 2 going up with car call 5, while down calls arrive at 6 and then 7. It stops at 5 for the car call and passes 6, because 7 is still ahead. At 7, Ahead(up, 7) = ∅, so it stops; d′ = down and clear(7) = {(7, down)}. Going down, it stops at 6 for the matching down call.

## 7. Fault detection

The supervisor checks these conditions on every tick outside FAULT and SERVICE (§3, rule 4). “Mode at start” means the mode before this tick’s transition, so the plant’s one-tick delay never trips a fault. FC4–FC7 are details this spec adds to E2 and E3.

| ID | Condition | Reason | Req |
| --- | --- | --- | --- |
| FC1 | door\_state = error | FAULT\_DOOR\_ERROR | E2 |
| FC2 | global\_state = error | FAULT\_DRIVE\_ERROR | E2 |
| FC3 | global\_state is moving\_up or moving\_down and door\_state ≠ closed | FAULT\_MOVING\_DOORS\_OPEN | E3, S1 |
| FC4 | global\_state is moving while the mode at start is neither MOVING nor STUCK\_STOPPING | FAULT\_UNCOMMANDED\_MOTION | S5 |
| FC5 | mode at start is MOVING or STUCK\_STOPPING and global\_state is moving against d | FAULT\_WRONG\_DIRECTION | S3 |
| FC6 | current\_floor is outside 0…N−1, moves more than one floor in a tick, or changes while the mode at start is neither MOVING nor STUCK\_STOPPING | FAULT\_POSITION | S3 |
| FC7 | at power-up, the car is not stationary or the doors are not closed | FAULT\_POWER\_UP | §2 |

A stuck car is handled in the mode logic (§4, E5) rather than here, so it can still reach a floor and release passengers.

## 8. Reason codes

Every tick writes exactly one reason: a code plus the values that decided it, for example STOP\_HALL\_CALL f=6 d=down. Each code belongs to exactly one rule, so any trace line names the rule that fired (Q1, Q4). The mode-logic codes are the Reason column of §4. The rest are:

- **Supervisor (§3):** SERVICE\_ENTER, SERVICE\_HOLD, SERVICE\_EXIT, SERVICE\_WAIT\_SAFE, FAULT\_HOLD.
- **Fault detection (§7):** FAULT\_DOOR\_ERROR, FAULT\_DRIVE\_ERROR, FAULT\_MOVING\_DOORS\_OPEN, FAULT\_UNCOMMANDED\_MOTION, FAULT\_WRONG\_DIRECTION, FAULT\_POSITION, FAULT\_POWER\_UP.
- **Validation (§2):** INPUT\_REJECTED, logged as an extra trace entry beside the tick’s main reason.

## 9. How the safety rules hold

Each safety invariant follows from the tables above, not from testing alone. Simulation then checks them on every tick (Q2).

- **S1, motor only with doors closed.** motor\_cmd ≠ stop only in MOVING and STUCK\_STOPPING (§5). MOVING is entered only through IDLE row 3 or DOORS\_CLOSING row 3, and both require door\_state = closed. STUCK\_STOPPING is entered only from MOVING. If the doors open while moving, FC3 enters FAULT and the motor stops on that same tick.
- **S2, doors open only when stationary.** door\_cmd = open only in DOORS\_OPENING and RELEASE, which both wait for global\_state = stationary, and in OVERLOAD, which is reached only from DWELL with the car stopped. Any motion there trips FC4.
- **S3, never past floor 0 or N−1.** Moving up at floor N−1, Ahead(up, N−1) = ∅, so stop(f) is true; the same holds going down at 0. Validated calls lie inside 0…N−1 (F7), and FC5 and FC6 catch a plant that disagrees.
- **S4, no departure while overloaded.** The only departures are IDLE row 3 and DOORS\_CLOSING row 3. Both are blocked by over: IDLE row 3 by its guard, and DOORS\_CLOSING by row 1, which reopens first.
- **S5, safe outputs in a fault.** The supervisor enters FAULT on the tick a condition appears, before the outputs are computed, and FAULT’s outputs are motor stop and door hold. SERVICE has the same safe outputs.

The state is small. Outside the two moving modes the move timer is 0, giving 8 × 3 × 31 × 3 × N states; in them the dwell timer is 0, giving 2 × 2 × 3 × N × 151. For N = 8 that is at most 17,856 + 14,496 = 32,352 states. That keeps exhaustive checking of S1–S5 feasible (Q5).

## 10. Traceability

Every requirement maps to at least one section here, and the tests in the architecture document will cite these same IDs.

| Requirement | Where it is met |
| --- | --- |
| F1 Idle | §4 IDLE rows 1 and 4, DOORS\_CLOSING row 4 |
| F2 Start | §4 IDLE rows 2–3; §6 nearest |
| F3 Stop | §4 MOVING rows 1–2; §6 stop |
| F4 Direction | §4 DOORS\_CLOSING rows 3–4; §6 d′, next\_dir, late direction |
| F5 Clearing | §5 calls\_served; §6 clear |
| F6 Doors | §4 DOORS\_OPENING, DWELL, DOORS\_CLOSING row 2; §2 ext |
| F7 Validation | §2 step 2 |
| S1–S5 | §9 |
| L1–L3, SC1 | §6 policy; checked in simulation |
| E1 Overload | §4 DWELL row 1, OVERLOAD, DOORS\_CLOSING row 1; §5 |
| E2, E3 Faults | §7 FC1–FC3 |
| E4, O3 Reset | §3 rules 1–3 |
| E5, O7 Stuck car | §4 MOVING rows 3–4, STUCK\_STOPPING, RELEASE; §5 |
| operation\_mode, O6 | §3; §5 SERVICE row |
| O1, O2, O5 | §1 |
| Q1, Q4 | §8 |
