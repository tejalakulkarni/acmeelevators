0. Is it better to give scenarios before FSM is generated or after FSM is generated?

1. Generate some interesting corner case scenario and desired behavior for them to be given to simulator later.
1.1. Liveness and Fairness are defined.

2. Generate scenarios using AI

3. Establish sense of correctness/completeness in the current design.
Challenge the design for correctness.
- Devil's advocate
- Incentivised test engineer

4. Convert spec document for functional specification document. APIs, Error codes, public interface.
5. Convert functional specification document to design document
Internal classes, public and private API of classes

I am absolutely not certain that the state we are maintaining is sufficient enough. If a person has boarded at timestamp t, 
how can we ensure that the person is not travelling for 2 X Elevator Height * Elevator pace of time.
I should maintain some state which is telling me how long we are servicing a particular request.

Request 1: (G, T0 -> 5) 
Request 2: (2, T1 -> 6) 

Scenario 1:
If there is a door command one of open or close, then there must not be any motor command at that time other than stop.
// Unless there motor command is stop, door command of open or close must not be generated.
Before door command of open or close is issued, motor command must be stop.


SDLC - Abstract problem + Scenarios -> FSpec (Write All Assumptions)-> DSpec (Ensure that all assumptions are followed)

////
On "2. Generate Scenarios using AI" above:
- Generate the worst-case scenario for when a person needs to spend maximum time on the elevator
- Generate the scenario when the elavtor takes the longest time to arrive at a hall after a request
- Generate a scenario when the elevator enters service mode without explicitly being told to do so. This should not be possible.
- Generate 2 scenarios when a request is made but the elevator never arrives
- Generate a scenario when request is made, the elevator passes in front of you but does not stop


- ADD FOR LATER :Lasting Overload scenario
- ADD FOR LATER: mistaken destination registration in car (like wanting to go to floor 6 from 4 but pressed 2 by mistake)




Agents: 
1. Agent to run all tests (relevant tests) when code is committed
2. Agent to run all simulations before the code is pushed to remote
3. Agent to determine if a updating of functional spec or design document is necessary and carrying it out
4. Agent to validate all simulation results 
5. Agent to generate a summary of results of simulations, determine which ones to debug
6. Agent to root cause unexpected behavior in simulation


What is simulation? What are inputs to simulation? What are outputs? How do the monitors work?
Should we create mock start state?
How is monitor going to get implemented?

-------
Testbed : Develop using AI. Look for compliances
Input FSM
