# Trisquel MATE desktop

Trinity leaves the desktop to MATE. The workstation package supplies no
wallpaper process, theme, terminal palette, shell startup file or panel
customization. The workstation trial starts only the coordinator at login.
The standalone backend ships no desktop or autostart entries.

## Restore the desktop after an earlier trial

If a timed preview is open, press **Ctrl+Shift+R** to cancel it. Save any
work in the preview or wallpaper shells and type `exit` in each. Use a
separate MATE Terminal in your own session. From the Trinity checkout run

```sh
git pull --ff-only && ./desktop-hub --restore
```

Use `./desktop-hub --check` to print the current GTK, icon and Marco names
without writing settings. The restore command reports the resulting names.
If an old desktop-hub search window remains visible, click the search field
and press **Esc**. The command requests a normal window close when it can
identify the launcher in the current session.

If a wallpaper shell is still busy, the command leaves it running. Finish
the work there and repeat `./desktop-hub --restore`. No administrator
access, installer, logout or reboot is required.

The restore command uses the account's `trinity/desktop.json` under the
XDG configuration directory. It first undoes an interrupted preview, then
the saved changes. It restores the panel height and background mode,
MATE Terminal colors and desktop themes only where the recorded values
still match. It keeps other applets and checks the launcher location and
the contents of user menu and login files before removing Trinity entries.
It leaves edited or linked entries in place and disables automatic startup
for earlier versions of the desktop session.

The earliest workstation package saved no previous names for its GTK,
icon and Marco themes. For remaining Trinity overrides the command resets
just those keys to the defaults on the local system. An earlier custom
choice with no saved record can be selected again in MATE Appearance.
Your wallpaper image, files, package identity, boot settings and backend
services are left alone. Older package verifiers that require a Trinity
theme may report an appearance mismatch after restoration.

## Optional task planner in the source checkout

The launcher is excluded from the backend and workstation packages.
Run `./desktop-hub` from source to search installed applications. Try `files + write`
or `develop`. A shell task uses MATE Terminal. Enter opens or resumes a
task and Ctrl+Enter requests a new window. With window tracking available,
Alt+Enter focuses a task and Alt+Backspace brings back the previous set
of windows. Escape closes the task window.

```sh
./desktop-hub --task --plan files + write
```

The plan lists applications and missing components without launching them.
The task planner accepts task names, never a shell command.
