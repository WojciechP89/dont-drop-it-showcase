"""Exercise the public HTML as a player. No Unity install or network required."""
import re
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

DEMO = Path(__file__).resolve().parents[1] / "docs" / "index.html"
URL = "https://arcade.test/dont-drop-it-showcase/"


def button(page, name):
    return page.get_by_role("button", name=name, exact=True)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    # Keep English selectors stable on a Polish Mac. The touch test overrides it.
    return {**browser_context_args, "locale": "en-US"}


@pytest.fixture
def arcade(page: Page) -> Page:
    # Serve our file at a stable test origin without starting a server.
    page.route(
        URL, lambda route: route.fulfill(path=DEMO, content_type="text/html; charset=utf-8")
    )
    page.clock.install(time="2026-01-01T10:00:00Z")
    page.goto(URL)
    page.clock.pause_at("2026-01-01T10:01:00Z")
    return page


def test_downloaded_file_works_offline(page: Page):
    # WebKit's offline switch can block even file:// navigation. Deny HTTP(S)
    # from the start, then also switch the context offline for the round.
    external_requests = []

    def block_network(route):
        external_requests.append(route.request.url)
        route.abort()

    page.context.route(re.compile(r"^https?://"), block_network)
    page.clock.install(time="2026-01-01T10:00:00Z")
    page.goto(DEMO.as_uri())
    page.context.set_offline(True)
    page.clock.pause_at("2026-01-01T10:01:00Z")
    button(page, "Play").click()
    expect(page.locator("#attempt")).to_have_text("1 / 8")
    button(page, "Pause").click()
    button(page, "Home").click()
    expect(button(page, "Play")).to_be_visible()
    assert external_requests == []


@pytest.mark.parametrize(
    "tap_ms, expected",
    [(849, "0"), (850, "1"), (1099, "1"), (1100, "0")],
)
def test_edges_of_catch_zone(arcade: Page, tap_ms, expected):
    button(arcade, "Play").click()
    arcade.clock.fast_forward(tap_ms)
    button(arcade, "Catch").click()
    expect(arcade.locator("#score")).to_have_text(expected)


def test_one_attempt_per_drop(arcade: Page):
    button(arcade, "Play").click()
    arcade.clock.fast_forward(750)
    arcade.keyboard.press("Space")
    expect(arcade.locator("#feedback")).to_have_text("Too early")
    arcade.clock.fast_forward(225)
    button(arcade, "Catch").click()
    expect(arcade.locator("#score")).to_have_text("0")
    arcade.clock.fast_forward(1250)
    arcade.keyboard.press("Space")
    button(arcade, "Catch").click()
    expect(arcade.locator("#score")).to_have_text("1")


def test_pause_excludes_wall_time_and_preserves_input(arcade: Page):
    button(arcade, "Play").click()
    arcade.clock.fast_forward(800)
    button(arcade, "Pause").click()
    arcade.clock.fast_forward(30000)
    expect(button(arcade, "Catch")).to_be_hidden()
    button(arcade, "Resume").click()
    arcade.clock.fast_forward(175)
    button(arcade, "Catch").click()
    expect(arcade.locator("#attempt")).to_have_text("1 / 8")
    expect(arcade.locator("#feedback")).to_have_text("Perfect!")
    expect(arcade.locator("#score")).to_have_text("1")


def test_perfect_round_retry_and_best_score(arcade: Page):
    button(arcade, "Play").click()
    for i in range(8):
        arcade.clock.fast_forward(975 if i == 0 else 1250)
        arcade.keyboard.press("Space")
        expect(arcade.locator("#score")).to_have_text(str(i + 1))
    arcade.clock.fast_forward(275)
    expect(arcade.locator("#total")).to_have_text("8 / 8")
    expect(arcade.locator("#accuracy")).to_contain_text("8")
    button(arcade, "Play again").click()
    expect(arcade.locator("#score")).to_have_text("0")
    arcade.clock.fast_forward(10000)
    expect(arcade.locator("#total")).to_have_text("0 / 8")
    button(arcade, "Home").click()
    arcade.reload()
    expect(arcade.locator("#best")).to_contain_text("8 / 8")


def test_lab_finds_both_symptoms_of_one_defect(arcade: Page):
    button(arcade, "QA Lab").click()
    expect(arcade.locator("#summary")).to_have_text("7 / 7 PASS")
    fault = arcade.get_by_role("checkbox")
    fault.check()
    expect(arcade.locator("#summary")).to_have_text("5 / 7 PASS")
    failed = arcade.get_by_role("row").filter(has_text="FAIL")
    expect(failed).to_have_count(2)
    expect(failed.nth(0).get_by_role("cell")).to_have_text(
        ["1999, 2000", "0, 1", "0", "FAIL"]
    )
    expect(failed.nth(1).get_by_role("cell")).to_have_text(
        ["2000, 2001", "1", "0, 1", "FAIL"]
    )
    fault.uncheck()
    expect(failed).to_have_count(0)
    button(arcade, "Close").click()
    expect(arcade.get_by_role("dialog")).to_be_hidden()


@pytest.mark.browser_context_args(
    viewport={"width": 390, "height": 844}, has_touch=True, locale="pl-PL"
)
def test_touch_round_in_polish(arcade: Page):
    expect(button(arcade, "Zagraj")).to_be_in_viewport()
    button(arcade, "Zagraj").tap()
    arcade.clock.fast_forward(975)
    button(arcade, "Złap").tap()
    expect(arcade.locator("#score")).to_have_text("1")
    arcade.clock.fast_forward(9025)
    expect(arcade.locator("#total")).to_have_text("1 / 8")
    expect(button(arcade, "Kopiuj wynik")).to_be_in_viewport()
    button(arcade, "Menu").tap()
    button(arcade, "EN").tap()
    expect(button(arcade, "Play")).to_be_visible()


@pytest.mark.browser_context_args(viewport={"width": 667, "height": 375})
def test_share_result_without_clipboard_permission(arcade: Page):
    arcade.evaluate("Object.defineProperty(navigator, 'clipboard', {value: undefined})")
    button(arcade, "Play").click()
    arcade.clock.fast_forward(975)
    arcade.keyboard.press("Space")
    arcade.clock.fast_forward(9025)
    button(arcade, "Copy result").click()
    report = arcade.get_by_role("textbox", name="Round report")
    expect(report).to_be_visible()
    lines = report.input_value().splitlines()
    assert lines[1] == "Score 1 / 8"
    assert lines[3] == "#1  975 ms · Perfect!"
    assert lines[-1] == "#8  No tap"
