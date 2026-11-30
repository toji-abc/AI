# Instagram Local Browser

This repository contains a local Tkinter/Playwright app that opens Instagram in a
**dedicated Chromium persistent profile**. Login state is created and retained by
Chromium itself. The app never reads, exports, encrypts, or injects session cookies.

## Setup

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
```

## Open the login/setup browser

```bash
python extract_cookies.py
```

Sign in manually in the Chromium window, including any two-factor or security prompts.
Close the window when finished. Chromium stores the profile in:

```text
instagram_browser_profile/
```

Do not commit or share this directory. It contains browser state and may include
authentication data managed by Chromium.

## Launch the GUI

```bash
python launch_session.py
```

The launcher allows selecting Instagram Home, Direct Messages, or Profile Settings.
It opens the selected URL in the persistent profile and alerts the user when Instagram
appears to have returned to a login or challenge page.

## Safety and privacy

- All profile data stays local.
- No credentials or cookies are sent to external endpoints by this application.
- Instagram URLs outside `instagram.com` and its subdomains are rejected.
- Add `instagram_browser_profile/` to `.gitignore` before committing.
