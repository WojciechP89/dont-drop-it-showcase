# Don’t Drop It · Mobile QA

**VoyTech Labs** · Unity · iOS first, Android planned

Don’t Drop It is a mobile balance game in development. This repository
contains a standalone QA exercise using synthetic events. The Unity project
and its assets stay private.

## Can one millisecond change the outcome?

Suppose a tap can score once during a window that opens at 1,000 ms and
closes at 2,000 ms. The next window opens exactly when the first closes.
A tester needs to check both ownership of the boundary and duplicate events.

| Input in ms | Expected window IDs | Risk |
| --- | --- | --- |
| 999 | none | Early input |
| 1000, 1000 | 0 | Duplicate event |
| 1999, 2000 | 0, 1 | Lost point at the transition |
| 2000, 2001 | 1 | Double credit for a single window |
| 3000 | none | Input after the round |

## Run the experiment

From this directory, with Python 3.9 or newer, run the seven tests.

```sh
python3 -m unittest -v test_timing
```

On macOS or Linux, inject a boundary defect for one run.

```sh
DEMO_FAULT=1 python3 -m unittest -v test_timing
```

The injected defect assigns the event at 2,000 ms to the first window.
Two tests should fail. One catches a missed point and the other catches an
extra point. Exit code 1 is expected for this run.

## What this proves

Explicit timestamps let the same inputs run without sleeps or a device.
These tests check a simplified scoring rule. Sensor accuracy, rendering,
pause and resume on a real phone remain separate checks.

Test design and code were prepared with AI assistance.
