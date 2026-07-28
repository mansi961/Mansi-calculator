"""
tests/test_auth_e2e.py
End-to-end tests for JWT registration and login using Playwright.
These tests launch a real browser, load the running app at
http://127.0.0.1:8000, and simulate actual user interactions.
NOTE: The FastAPI server must be running (uvicorn main:app --reload)
before these tests are run.
"""
import uuid

from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:8000"


def unique_email() -> str:
    """Generate a unique email so repeated test runs don't collide
    with previously registered users in the SQLite database."""
    return f"test-{uuid.uuid4().hex[:10]}@example.com"


# ---------- Registration: positive ----------

def test_register_with_valid_data_succeeds(page: Page):
    page.goto(f"{BASE_URL}/register")
    email = unique_email()

    page.get_by_test_id("register-email").fill(email)
    page.get_by_test_id("register-password").fill("password123")
    page.get_by_test_id("register-confirm-password").fill("password123")
    page.get_by_test_id("register-submit").click()

    message = page.get_by_test_id("register-message")
    expect(message).to_contain_text("Registration successful")


# ---------- Registration: negative ----------

def test_register_with_short_password_shows_error(page: Page):
    page.goto(f"{BASE_URL}/register")
    email = unique_email()

    page.get_by_test_id("register-email").fill(email)
    page.get_by_test_id("register-password").fill("short")
    page.get_by_test_id("register-confirm-password").fill("short")
    page.get_by_test_id("register-submit").click()

    expect(page.locator("#passwordError")).to_have_text(
        "Password must be at least 8 characters"
    )
    # Client-side validation should block the request entirely --
    # no success/error message should appear from the server.
    expect(page.get_by_test_id("register-message")).to_be_hidden()


def test_register_with_mismatched_passwords_shows_error(page: Page):
    page.goto(f"{BASE_URL}/register")
    email = unique_email()

    page.get_by_test_id("register-email").fill(email)
    page.get_by_test_id("register-password").fill("password123")
    page.get_by_test_id("register-confirm-password").fill("password456")
    page.get_by_test_id("register-submit").click()

    expect(page.locator("#confirmPasswordError")).to_have_text(
        "Passwords do not match"
    )


def test_register_with_duplicate_email_shows_server_error(page: Page):
    page.goto(f"{BASE_URL}/register")
    email = unique_email()

    # Register once successfully
    page.get_by_test_id("register-email").fill(email)
    page.get_by_test_id("register-password").fill("password123")
    page.get_by_test_id("register-confirm-password").fill("password123")
    page.get_by_test_id("register-submit").click()
    expect(page.get_by_test_id("register-message")).to_contain_text(
        "Registration successful"
    )

    # Try registering the same email again
    page.goto(f"{BASE_URL}/register")
    page.get_by_test_id("register-email").fill(email)
    page.get_by_test_id("register-password").fill("password123")
    page.get_by_test_id("register-confirm-password").fill("password123")
    page.get_by_test_id("register-submit").click()

    message = page.get_by_test_id("register-message")
    expect(message).to_contain_text("Email already registered")


# ---------- Login: positive ----------

def test_login_with_correct_credentials_succeeds(page: Page):
    email = unique_email()

    # Register a user first via the UI
    page.goto(f"{BASE_URL}/register")
    page.get_by_test_id("register-email").fill(email)
    page.get_by_test_id("register-password").fill("password123")
    page.get_by_test_id("register-confirm-password").fill("password123")
    page.get_by_test_id("register-submit").click()
    expect(page.get_by_test_id("register-message")).to_contain_text(
        "Registration successful"
    )

    # Now log in with the same credentials
    page.goto(f"{BASE_URL}/login")
    page.get_by_test_id("login-email").fill(email)
    page.get_by_test_id("login-password").fill("password123")
    page.get_by_test_id("login-submit").click()

    message = page.get_by_test_id("login-message")
    expect(message).to_contain_text("Login successful")

    # Confirm the JWT was stored in localStorage
    token = page.evaluate("() => localStorage.getItem('access_token')")
    assert token is not None
    assert len(token) > 0


# ---------- Login: negative ----------

def test_login_with_wrong_password_shows_error(page: Page):
    email = unique_email()

    # Register a user first
    page.goto(f"{BASE_URL}/register")
    page.get_by_test_id("register-email").fill(email)
    page.get_by_test_id("register-password").fill("password123")
    page.get_by_test_id("register-confirm-password").fill("password123")
    page.get_by_test_id("register-submit").click()
    expect(page.get_by_test_id("register-message")).to_contain_text(
        "Registration successful"
    )

    # Attempt login with the wrong password
    page.goto(f"{BASE_URL}/login")
    page.get_by_test_id("login-email").fill(email)
    page.get_by_test_id("login-password").fill("wrongpassword123")
    page.get_by_test_id("login-submit").click()

    message = page.get_by_test_id("login-message")
    expect(message).to_contain_text("Invalid email or password")


def test_login_with_nonexistent_email_shows_error(page: Page):
    page.goto(f"{BASE_URL}/login")
    page.get_by_test_id("login-email").fill(unique_email())
    page.get_by_test_id("login-password").fill("password123")
    page.get_by_test_id("login-submit").click()

    message = page.get_by_test_id("login-message")
    expect(message).to_contain_text("Invalid email or password")
