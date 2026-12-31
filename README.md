# Don’t Drop It · Mobile QA

[![Timing QA](https://github.com/WojciechP89/dont-drop-it-showcase/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/WojciechP89/dont-drop-it-showcase/actions/workflows/ci.yml)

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

## Continuous integration

[GitHub Actions](https://github.com/WojciechP89/dont-drop-it-showcase/actions/workflows/ci.yml) runs two checks on every push to `main`
and every pull request targeting it. You can also start a run manually.

1. The original implementation must pass the full test suite.
2. With the 2,000 ms defect enabled, exactly `test_no_lost_point` and
   `test_no_extra_point` must fail. An error, a skipped test or an
   undetected defect fails the check.

To repeat the second check locally, run `python3 verify_fault.py`.
It exits successfully when the tests catch both effects of the defect.

## What this proves

Explicit timestamps let the same inputs run without sleeps or a device.
These tests check a simplified scoring rule. Sensor accuracy, rendering,
pause and resume on a real phone remain separate checks.
