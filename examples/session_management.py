"""Session management example using browserbase.

Shows how to persist browser cookies across runs so you don't need
to log in every time.

Run this script twice:
  - First run:  logs in and saves the session
  - Second run: restores the session (skips login)

    python examples/session_management.py
"""
from browserbase import Browser, delete_session, list_sessions


SESSION_NAME = "quotes-demo"


def login_and_save() -> None:
    """Log in and save the session for future runs."""
    print("First run — logging in and saving session …")
    with Browser(session=SESSION_NAME) as browser:
        page = browser.open("https://quotes.toscrape.com/login")
        page.fill("#username", "user").fill("#password", "pass")
        page.click("input[type=submit]").wait(".col-md-8")
        print(f"✓ Logged in at {page.url}")
    print(f"✓ Session '{SESSION_NAME}' saved to disk")


def use_saved_session() -> None:
    """Restore a saved session — no login needed."""
    print("\nSecond run — restoring saved session …")
    with Browser(session=SESSION_NAME) as browser:
        page = browser.open("https://quotes.toscrape.com")
        logout_link = page.text("a[href='/logout']")
        if logout_link:
            print("✓ Still logged in — no login step needed!")
        else:
            print("Session expired or not found, re-login required.")


def manage_sessions() -> None:
    """Show session management utilities."""
    sessions = list_sessions()
    print(f"\nSaved sessions: {sessions}")

    # Clean up for the demo
    delete_session(SESSION_NAME)
    print(f"Deleted session '{SESSION_NAME}'")
    print(f"Remaining sessions: {list_sessions()}")


def main() -> None:
    sessions = list_sessions()

    if SESSION_NAME not in sessions:
        login_and_save()
        use_saved_session()
    else:
        use_saved_session()

    manage_sessions()


if __name__ == "__main__":
    main()
