# ECU lighting tests with Robot Framework (simulated ECU)

> **Note:** this is a sample framework I wrote to demonstrate a test pattern against a **simulated** ECU. It is not employer work and is not tied to any vehicle programme or customer. All identifiers (DIDs, routine IDs, values) are invented and illustrative. No real signal database, diagnostic description file or bench documentation is used.

Robot Framework suites that switch lamp loads on and off and exercise diagnostic services on a small simulated lighting control unit. Everything runs on a clean machine, no hardware needed.

## What it covers
- **Lamp loads:** high beam (HB), low beam (LB), daytime running light (DRL), position light (PL), turn indicator (TI), stop/rear position (SRP) and corner light (CL). Each one is forced on and off and checked by reading its status back. Isolation between lamps and release of forced outputs are checked too.
- **Diagnostics (UDS style):**
  - `0x22` ReadDataByIdentifier
  - `0x2E` WriteDataByIdentifier (with range checks)
  - `0x2F` InputOutputControlByIdentifier (short term adjustment and return control)
  - `0x31` RoutineControl (start, results, and refusal when conditions are not met)
  - session handling (`0x10`), tester present (`0x3E`) and negative responses (service not supported in session, request out of range, conditions not correct, incorrect length)

## Structure
```
ecu_sim/simulated_ecu.py    the simulated ECU: pure Python, answers raw request bytes
libraries/EcuLibrary.py     keyword library: the 'page object' for the ECU session
tests/lamp_loads.robot      lamp switching and checking
tests/diagnostics.robot     service-level and negative-response tests
.github/workflows/          CI
```
Tests only use keywords such as `Force Lamp HB On` and `Lamp HB Should Be On`. The raw bytes live in one place (`EcuLibrary._send`). To run the same suites against a real bench, replace that transport and keep the keywords.

## Run it
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
robot --pythonpath . --outputdir results tests          # everything
robot --pythonpath . --outputdir results -i smoke tests # smoke subset
```
Open `results/report.html` for the report.

## Notes
- All identifiers are invented and illustrative: lamp status DIDs `0x2001`-`0x2007`, IO control DIDs `0x3001`-`0x3007`, DRL level `0x2200`, software version `0x2100`, routine `0xFF00`.
- The simulator implements only what the tests need. It is not a full UDS stack.
