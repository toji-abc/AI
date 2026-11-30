from pathlib import Path
from urllib.parse import urlparse
import threading
import time

from playwright.sync_api import Error, TimeoutError, sync_playwright

APP_DIR = Path(__file__).resolve().parent
PROFILE_DIR = APP_DIR / "instagram_browser_profile"
HOME_URL = "https://www.instagram.com/"
DM_URL = "https://www.instagram.com/direct/inbox/"
PROFILE_SETTINGS_URL = "https://www.instagram.com/accounts/edit/"


def validate_target_url(url: str) -> str:
    candidate = url.strip()
    parsed = urlparse(candidate)

    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Enter a full HTTPS URL on instagram.com.")

    host = parsed.hostname.lower()
    if host != "instagram.com" and not host.endswith(".instagram.com"):
        raise ValueError("For safety, the target URL must be on instagram.com.")

    return candidate


def login_may_be_required(url: str) -> bool:
    path = urlparse(url).path.lower()
    return path.startswith("/accounts/login") or path.startswith("/challenge")


def run_browser(target_url: str, on_status=None) -> None:
    target = validate_target_url(target_url)
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)

    def report(event: str, detail: str = "") -> None:
        if on_status:
            on_status(event, detail)

    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            headless=False,
            args=["--start-maximized", "--no-default-browser-check"],
        )

        try:
            page = context.pages[0] if context.pages else context.new_page()

            try:
                page.goto(target, wait_until="domcontentloaded", timeout=60_000)
            except TimeoutError:
                report("navigation_slow", "Instagram is taking a while to load.")

            time.sleep(3)
            current_url = page.url

            if login_may_be_required(current_url):
                report("login_required", current_url)
            else:
                report("page_loaded", current_url)

            report("browser_open", "")

            while True:
                try:
                    open_pages = context.pages
                    if not open_pages or all(p.is_closed() for p in open_pages):
                        break
                except Error:
                    break
                time.sleep(0.5)
        finally:
            try:
                context.close()
            except Error:
                pass
