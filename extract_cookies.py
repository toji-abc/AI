from browser_session import HOME_URL, run_browser


def main() -> None:
    print("Opening the dedicated Instagram browser profile.")
    print("Sign in manually in the browser. Chromium retains the profile locally.")
    print("No cookies are read or exported. Close the browser window when finished.")

    try:
        run_browser(HOME_URL)
    except Exception as exc:
        print(f"Could not open the browser: {exc}")


if __name__ == "__main__":
    main()
