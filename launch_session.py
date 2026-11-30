import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from browser_session import (
    DM_URL,
    HOME_URL,
    PROFILE_DIR,
    PROFILE_SETTINGS_URL,
    run_browser,
)


class SessionLauncher:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Instagram Browser")
        self.root.minsize(480, 220)

        self.events: queue.Queue[tuple[str, str]] = queue.Queue()
        self.browser_running = False

        self.status_var = tk.StringVar()
        self.target_var = tk.StringVar(value=HOME_URL)

        self._build_ui()
        self._refresh_status()
        self.root.after(150, self._process_events)
        self.root.protocol("WM_DELETE_WINDOW", self._close_app)

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="Local browser profile:").grid(
            row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 12)
        )
        ttk.Label(frame, textvariable=self.status_var).grid(
            row=0, column=1, columnspan=2, sticky="w", pady=(0, 12)
        )

        ttk.Label(frame, text="Target URL on open:").grid(
            row=1, column=0, sticky="w", padx=(0, 10), pady=(0, 8)
        )
        target_entry = ttk.Combobox(
            frame,
            textvariable=self.target_var,
            values=(HOME_URL, DM_URL, PROFILE_SETTINGS_URL),
        )
        target_entry.grid(row=1, column=1, columnspan=2, sticky="ew", pady=(0, 8))

        ttk.Label(
            frame,
            text="Presets: Home, Direct Messages, Profile settings",
        ).grid(row=2, column=1, columnspan=2, sticky="w", pady=(0, 14))

        self.setup_button = ttk.Button(
            frame,
            text="Login / Refresh Session",
            command=self._open_setup,
        )
        self.setup_button.grid(row=3, column=0, sticky="ew", padx=(0, 8))

        self.launch_button = ttk.Button(
            frame,
            text="Launch App",
            command=self._launch_target,
        )
        self.launch_button.grid(row=3, column=1, sticky="ew", padx=8)

        ttk.Button(frame, text="Refresh Status", command=self._refresh_status).grid(
            row=3, column=2, sticky="ew", padx=(8, 0)
        )

        ttk.Label(
            frame,
            text=(
                "Sign-in is handled by Chromium in a separate local profile. "
                "The app does not extract or store cookie values."
            ),
            wraplength=440,
        ).grid(row=4, column=0, columnspan=3, sticky="w", pady=(16, 0))

    def _refresh_status(self) -> None:
        if PROFILE_DIR.exists():
            self.status_var.set("Profile found; sign-in state is not inspected.")
        else:
            self.status_var.set("No profile yet; sign in using the setup button.")

    def _open_setup(self) -> None:
        self._start_browser(HOME_URL)

    def _launch_target(self) -> None:
        self._start_browser(self.target_var.get())

    def _start_browser(self, target: str) -> None:
        if self.browser_running:
            messagebox.showinfo(
                "Browser already open",
                "Close the existing Instagram browser window before opening another.",
            )
            return

        self.browser_running = True
        self._set_buttons_enabled(False)
        self.status_var.set("Starting the dedicated browser profile…")

        def status_callback(event: str, detail: str) -> None:
            self.events.put((event, detail))

        def worker() -> None:
            try:
                run_browser(target, on_status=status_callback)
            except Exception as exc:
                self.events.put(("error", str(exc)))
            finally:
                self.events.put(("browser_closed", ""))

        threading.Thread(target=worker, daemon=True).start()

    def _process_events(self) -> None:
        try:
            while True:
                event, detail = self.events.get_nowait()

                if event == "page_loaded":
                    self.status_var.set("Browser open; sign-in was not independently verified.")
                elif event == "login_required":
                    self.status_var.set("Sign-in or a security prompt may be required.")
                    messagebox.showinfo(
                        "Sign-in may be required",
                        "Instagram opened a login or security page. Complete it manually "
                        "in the browser window.",
                    )
                elif event == "navigation_slow":
                    self.status_var.set(detail)
                elif event == "error":
                    self.status_var.set("Could not start the browser.")
                    messagebox.showerror("Browser error", detail)
                elif event == "browser_closed":
                    self.browser_running = False
                    self._set_buttons_enabled(True)
                    self._refresh_status()
        except queue.Empty:
            pass

        self.root.after(150, self._process_events)

    def _set_buttons_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self.setup_button.configure(state=state)
        self.launch_button.configure(state=state)

    def _close_app(self) -> None:
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    SessionLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
