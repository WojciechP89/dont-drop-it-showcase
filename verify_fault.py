"""Check that the demo defect triggers exactly the expected test failures."""
import os
import unittest

import test_timing

MINIMUM_TESTS = 7  # Protect the original seven-case exercise from silent test loss.


def main():
    os.environ["DEMO_FAULT"] = "1"
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_timing)
    result = unittest.TestResult()
    suite.run(result)

    expected = {
        "test_timing.TimingTests.test_no_lost_point",
        "test_timing.TimingTests.test_no_extra_point",
    }
    failed = {test.id() for test, _ in result.failures}
    print(f"Ran {result.testsRun} tests with the defect enabled.")
    print("Detected by:", ", ".join(sorted(failed)) or "none")

    if (
        failed != expected
        or len(result.failures) != len(expected)
        or result.testsRun < MINIMUM_TESTS
        or result.errors
        or result.skipped
        or result.expectedFailures
        or result.unexpectedSuccesses
    ):
        for test, details in result.failures + result.errors + result.skipped:
            print(test, details)
        raise SystemExit(f"Expected only these two failures: {sorted(expected)}")

    print("Confirmed both the lost point and the extra point.")


if __name__ == "__main__":
    main()
