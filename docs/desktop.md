# Trinity on MATE

The desktop session starts the coordinator in the user account. A workstation
can run normally without an open terminal. MATE, Marco and Caja keep their
existing roles. The theme changes the controls, window frames, panel and icons.
The installer retains the user's wallpaper, panel arrangement and shortcuts.

## Open a workspace

Open **desktop-hub** from the applications menu. Search for an installed
application or choose a task such as `write`, `develop` or `inspect`.
Combine tasks with `+`. A request such as `research + write` shows the
applications before launch. Shared applications appear once. An unavailable
component blocks that group. Applications already launched stay open if a
later launch fails. Search text never becomes a shell command.

## Use the desktop as a terminal

Start [desktop-terminal](https://github.com/freecomputation/desktop-terminal)
from the menu. It uses the primary monitor's work area. Choose a workspace
and select **Start Bash**. The shell runs in the current account, reads the
usual Bash configuration and can change real files. Only the rehearsal panel
uses simulated state.

- Ctrl+Shift+1 through 3 select the three workspaces.
- Ctrl+Shift+Space covers the prompt or resumes the active workspace.
- Ctrl+Shift+H hides the surface. Start the application again to return.
- **Rehearse** opens the side panel. Compare a normal run with a disconnected
  security wire without writing to the shell.
- Use `exit` to end one shell. Closing the surface can interrupt active jobs.

Input turns off when the window loses focus. Output is covered unless you
choose to monitor it. Lock the desktop separately when leaving the computer. Hide
the surface to reveal Caja icons. No shell, keystroke hook or network service
is started at login.

## Check a disposable session

Use the installed MATE session at 1280 by 800 and at a smaller resolution.
Confirm keyboard focus visibility, legible disabled and selected text, panel
and notification behavior, scaling, monitor removal and suspend. Check the
same wallpaper and panel configuration before and after conversion. Launch
each task with and without one of its applications. Keep resource measurements
separate from the synthetic checks in this repository.
