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

## Work on the terminal wallpaper

Run the preview from the Trinity source tree in a MATE X11 session.

```sh
./desktop-terminal --check && ./desktop-terminal
```

The installed menu entry is [desktop-terminal](https://github.com/freecomputation/desktop-terminal).
It requests the desktop layer on the primary screen. The wallpaper remains
behind applications and clear of panels. It can cover Caja icons. The
original desktop settings remain intact.

Click the background once for a real interactive Bash in your home folder.
The usual startup files and permissions apply. Commands can change files.
The mark and CPU trace return when focus leaves the desktop. Click again
to reconnect. No keyboard grab, background shell or new login entry is needed.

| With Ctrl+Shift | Action |
| --- | --- |
| 1, 2, 3 | Select or start a shell. |
| S | Split or return to one pane. Click a pane to direct input to it. |
| F | Find literal text. Enter searches backward, Shift+Enter forward and Escape returns to the prompt. |
| C, V | Copy a selection or paste. |
| +, −, 0 | Increase, decrease or reset type size. |
| T | Switch between black, white and blue backgrounds. |
| Space | Cover the shells or resume. |
| M | Keep output visible on focus loss. Input still turns off. |
| ? | Toggle the shortcut reference. |

The default is white on black. Run `./desktop-terminal --theme white` or
`./desktop-terminal --theme blue` for a different palette. The line above
each shell has eight-column ticks and a longer mark at 80. The active pane
has a short solid stroke. The idle chart shows up to 60 CPU samples at
two-second intervals. Memory is estimated from available memory. Battery
charge appears when the kernel reports it.

Use `exit` in each shell. The wallpaper stays in place until you use
Ctrl+Shift+Q with no shells open or run `./desktop-terminal --stop` from
another terminal. Lock the desktop separately when leaving the computer.
Open [system-console](system-console.md) for diagnosis and simulation.

## Check a disposable session

Use the installed MATE session at 1280 by 800 and at a smaller resolution.
Confirm keyboard focus visibility, legible disabled and selected text, panel
and notification behavior, scaling, monitor removal and suspend. Check the
same wallpaper and panel configuration before and after conversion. Launch
each task with and without one of its applications. Keep resource measurements
separate from the synthetic checks in this repository.
