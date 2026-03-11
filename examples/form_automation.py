"""Form automation example using browserbase.

Demonstrates filling forms, clicking buttons, and handling navigation.
Uses https://quotes.toscrape.com/login (a safe public login sandbox).
Run with:
    python examples/form_automation.py
"""
from browserbase import Browser


def main() -> None:
    with Browser(headless=True) as browser:
        page = browser.open("https://quotes.toscrape.com/login")
        print(f"Opened: {page.url}")

        # Fill and submit the login form (any credentials work on this demo site)
        (
            page.fill("#username", "testuser")
            .fill("#password", "testpass")
            .click("input[type=submit]")
            .wait(".col-md-8")
        )

        print(f"After login: {page.url}")

        # Verify we're logged in
        login_link = page.text("a[href='/logout']")
        if login_link:
            print("✓ Logged in successfully")
        else:
            print("✗ Login failed")

        # Navigate to a quote page and interact
        page.goto("https://quotes.toscrape.com")

        # Scroll down to see more content
        page.scroll_to_bottom()
        page.sleep(0.5)

        # Extract data from the authenticated session
        data = page.extract(
            {
                "quotes": [".quote .text"],
                "authors": [".quote .author"],
            }
        )
        print(f"\nFound {len(data['quotes'])} quotes while logged in")


if __name__ == "__main__":
    main()
