# Don’t Drop It · Mobile QA

[![Timing QA](https://github.com/WojciechP89/dont-drop-it-showcase/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/WojciechP89/dont-drop-it-showcase/actions/workflows/ci.yml)

**VoyTech Labs** · Unity · iOS first, Android planned

Don’t Drop It is a mobile balance game in development. This repository
contains a standalone web arcade, a timing exercise and automated checks.
The Unity project and its assets stay private.

## Play a ten-second round

[Open the demo file on GitHub](docs/index.html), select **Download raw file**
and open the saved HTML in a desktop browser. The single file works offline.
You can send a copy to a playtester. No account or installation is required.

1. Choose **Play**. Click, tap or press Space when the center of the cube
   reaches the mint band. The first input counts on each of eight drops.
2. Pause and resume with the on-screen controls or Escape. A hidden tab
   pauses the round. The best score stays in this browser when storage is available.
3. Choose **Copy result** after the round to share all eight timings. If clipboard
   access is unavailable, select the report and copy it manually.

**Playtest challenge.** Can you get 8/8? If a catch feels wrong, include the
round report, drop number, browser, device and what you expected.

## Explore the timing lab

Open **QA Lab** on the home screen. Toggle the 2,000 ms defect and watch
two rows change from PASS to FAIL. Turn it off to recover all seven.
The lab and the arcade have separate clocks. The lab demonstrates the
two-window Python rule below. The arcade offers eight chances to catch a cube.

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

## Run the browser tests

The [Playwright tests](e2e/test_arcade.py) use Python and pytest.
The clock advances to exact timestamps. No sleep or human reaction time
is involved. One offline smoke test opens the downloaded file. The other
tests intercept a local test URL and serve this checkout's HTML directly.

On macOS, with Python 3 installed, run any of the following from the repo root.
The first run downloads uv, Python 3.12 if needed, test dependencies and Chromium.
The helper uses an ignored `.qa-tools/` directory and makes no global installs.

```sh
bash run-qa.sh           # Unit tests, fault check and headless Chromium
bash run-qa.sh watch     # Watch the browser with slower actions
bash run-qa.sh codegen   # Record your own steps in Playwright Inspector
```

**First exercise.** Record opening QA Lab and flipping the switch. Add an
assertion for the two failing rows. Compare your recording with
`test_lab_finds_both_symptoms_of_one_defect`. For the arcade, use
`page.clock` to replace the delays between recorded taps.

For a manual setup, start in an isolated Python 3.12 environment.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
python -m pytest -v e2e --browser chromium --browser firefox --browser webkit
```

| Check | Expected behavior |
| --- | --- |
| Catch window, milliseconds into a 1,250 ms drop | 849 misses, 850 and 1099 hit, 1100 misses |
| One attempt per drop | An early tap consumes the attempt. Duplicate hits earn no extra point. |
| Pause | Thirty seconds of paused time leave the drop unchanged. |
| Retry | Current score resets. A previous 8/8 best survives reload. |
| Touch and language | Complete a round at 390 × 844 in Polish and switch to English. |
| Sharing | The full report remains available when the clipboard is blocked. |

## Continuous integration

[GitHub Actions](https://github.com/WojciechP89/dont-drop-it-showcase/actions/workflows/ci.yml) checks every push to `main`
and every pull request targeting it. You can also start a run manually.

1. The original implementation must pass the full test suite.
2. With the 2,000 ms defect enabled, exactly `test_no_lost_point` and
   `test_no_extra_point` must fail. An error, a skipped test or an
   undetected defect fails the check.
3. Three parallel jobs each run the same 11 browser cases on Chromium,
   Firefox and WebKit. Each job uploads JUnit XML and retains screenshots
   and traces on failure for seven days. Open the **Actions** run to find
   the artifacts.

To repeat the second check locally, run `python3 verify_fault.py`.
It exits successfully when the tests catch both effects of the defect.

## What this proves

These checks cover the public browser game and a simplified scoring rule.
Touch emulation runs in a browser. Native Unity builds, sensor accuracy,
rendering performance and app behavior on real phones require separate testing.
