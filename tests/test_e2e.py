"""
tests/test_e2e.py
End-to-end tests using Playwright.
These tests launch a real browser, load the running app at
http://127.0.0.1:8000, and simulate actual user interactions
(typing numbers, clicking buttons, reading results).
NOTE: The FastAPI server must be running (uvicorn main:app --reload)
before these tests are run.
"""
import re
from playwright.sync_api import Page, expect
BASE_URL = "http://127.0.0.1:8000"
def test_homepage_loads(page: Page):
    page.goto(BASE_URL)
    expect(page).to_have_title(re.compile("FastAPI Calculator"))
    expect(page.locator("h1")).to_have_text("FastAPI Calculator")
def test_addition_flow(page: Page):
    page.goto(BASE_URL)
    page.fill("#numA", "10")
    page.fill("#numB", "5")
    page.click("button:has-text('+')")
    expect(page.locator("#result")).to_have_text("Result: 15")
def test_subtraction_flow(page: Page):
    page.goto(BASE_URL)
    page.fill("#numA", "10")
    page.fill("#numB", "4")
    page.click("button:has-text('-')")
    expect(page.locator("#result")).to_have_text("Result: 6")
def test_multiplication_flow(page: Page):
    page.goto(BASE_URL)
    page.fill("#numA", "3")
    page.fill("#numB", "7")
    page.click("button:has-text('x')")
    expect(page.locator("#result")).to_have_text("Result: 21")
def test_division_flow(page: Page):
    page.goto(BASE_URL)
    page.fill("#numA", "20")
    page.fill("#numB", "4")
    page.click("button:has-text('/')")
    expect(page.locator("#result")).to_have_text("Result: 5")
def test_divide_by_zero_shows_error(page: Page):
    page.goto(BASE_URL)
    page.fill("#numA", "10")
    page.fill("#numB", "0")
    page.click("button:has-text('/')")
    expect(page.locator("#result")).to_have_text("Error: Cannot divide by zero")
