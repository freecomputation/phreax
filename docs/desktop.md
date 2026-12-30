# Trinity on MATE

## Try the shell

From a Trinity checkout on MATE X11, run as your usual account.

```sh
./desktop-terminal --preview blue
```

This opens a separate foreground workspace in the primary display's work
area. Existing wallpaper sessions keep running. It leaves MATE and login
settings alone. Use `exit` in each shell to close the preview.

The first shell opens in your home folder and reads your normal Bash
startup file. Commands can change real files. The [prompt](../terminal_core/desktop.bash)
uses terminal palette colors. Set `TRINITY_PROMPT=native` in your Bash
settings to keep your prompt or `TRINITY_BANNER=off` to skip the wordmark.

The [observatory](../terminal_core/landscape.py) is drawn locally when the
display size or palette changes. On a large single pane the clock sits over
the horizon. Splits and smaller screens reserve the space for terminal text.
Click the Trinity name or press **Ctrl+Shift+P** to open the launcher in
the workspace. Search installed applications and fixed actions. **Files here**
opens the active shell's directory. Arrow keys and Enter select an action.
Escape returns to the terminal. Search terms never reach a shell.

Press **Ctrl+Shift+G** to inspect three measurements on a single
instrument. Blue follows CPU use, mint follows estimated memory use and
amber follows battery charge. Missing values have no moving marker.
A numbered row selects a live shell or starts one. A foreground process
group other than the shell appears as `job`. The trace aligns CPU
samples and terminal display changes for two minutes. Each shell contributes
one bit per two seconds. It records no text, commands or titles. The trace
pauses when fully obscured. Numeric readings appear in the footer when space permits.

| Hold Ctrl+Shift | Action |
| --- | --- |
| P | Open the application and action launcher. |
| G | Toggle the instrument and activity trace in the single-pane layout. |
| Enter | Branch into a new shell at the same directory. Existing jobs keep running. |
| 1, 2, 3 | Select or start a shell. |
| S | Split or return to one pane. Click a pane to direct input. |
| Tab | Jump to a shell with unseen output, marked `!`. |
| I | Toggle the instruments and leave the space to Bash. |
| F | Search scrollback. Enter searches backward, Shift+Enter forward and Escape returns to the prompt. |
| C, V | Copy a selection or paste. Ordinary Ctrl+C still interrupts programs. |
| +, −, 0 | Increase, decrease or reset text size. |
| T | Change the terminal palette for this session. |
| Space | Cover the shells or resume. |
| M | Keep output visible on focus loss. Keyboard input still turns off. |
| ? | Toggle the key reference. |

In split or instrument mode the line above a shell marks every eight columns, with a longer mark at
80. The short solid stroke marks the active pane. Panes stack when two
80-column terminals would be too wide. Leaving the desktop covers output
by default. Click to reconnect. Lock the desktop separately when leaving.

## Work from the prompt or panel

Try these in the Trinity shell, one at a time.

```sh
desk --plan files + write
desk files + write
desk -
```

The first command only describes the plan. The second opens the current
directory and a writing tool. When window tracking is available, the hub
can resume matching windows and minimize unrelated windows on this workspace
after it sees every target. The last command returns to the previous task.
It leaves newly launched programs open. The in-memory return stack holds
up to eight groups. Moving, closing or manually restoring a window takes
it out of that group. If you already have a command called `desk`, the
startup file leaves it alone. Use `./desktop-hub --task --plan files + write`
from the checkout instead.

Run `./desktop-hub` or choose the panel launcher. Search installed apps
or combine `write`, `research`, `develop`, `files`, `shell`, `inspect` and
`simulate` with `+`. Enter opens or resumes, Ctrl+Enter requests a fresh
launch, Alt+Enter focuses the group and Alt+Backspace returns. Alt+1 through
Alt+3 select the **wallpaper** shells. A missing component blocks its
group. Existing programs stay open if a later launch fails. Search text
never becomes a shell command. Open [system-console](system-console.md)
for diagnosis and simulation.

## Try the whole desktop

Choose `black` for graphite, `white` for paper or `blue` for navy. The
commands below inspect the dependencies and preview the native desktop.

```sh
./desktop-terminal --check
./desktop-hub --check
./desktop-hub --preview blue
```

The 30-second trial changes GTK, Marco, icons, the default MATE Terminal
colors and eligible panel height. It shows a temporary hub launcher on
a writable bottom panel when possible.
A custom panel background temporarily follows the theme. Its underlying
image, color and opacity stay untouched.
**Ctrl+Shift+R** restores these settings early. **Ctrl+Shift+K** keeps
the colors and height only. The temporary launcher leaves in either case.
The timer never kills a shell. Exit the last preview shell to finish.
The hub's **theme** control offers the same palettes for an installed
desktop. Cached theme files can remain after a preview.

Desktop Bash and MATE Terminal use the same 16 ANSI colors. If available
and writable, the default MATE Terminal profile receives the foreground,
background, palette and matching text color switches. Its command, font,
scrollback, shortcuts and other profiles stay untouched. Ctrl+Shift+T in
the wallpaper changes only the wallpaper shell. The separate foreground
`desktop-terminal --preview` never applies a MATE profile.

The bottom panel keeps its window list, tray and clock. During the trial and
at MATE login the terminal offers three numbered controls to the XEmbed
notification area. Click 01, 02 or 03 to connect. A filled number marks
the selected shell, an underline marks another open shell and a warm
number signals unseen output. Dim numbers start a shell. Wnck enables
showing the desktop on selection. Without a compatible tray the shell tabs
and keyboard shortcuts remain available.

A bottom panel between 33 and 48 pixels becomes 32 pixels. Smaller and larger
panels retain their size. The hub keeps the existing applets and other panels. A locked or missing panel can use the menu instead.

## Enable login for this account

For the wallpaper alone run `./desktop-terminal`. It sits behind programs
and may cover Caja desktop icons. The saved wallpaper stays intact. If
replacing a running version, finish any work, type `exit` in each of its
shells, then run `./desktop-terminal --stop` from another terminal.

For persistent use from a checkout run this once.

```sh
./desktop-hub --install blue
```

The installer copies a versioned runtime into the user data directory,
adds the two menu entries, a hub launcher and a MATE login entry, and starts
the wallpaper. It needs no root privileges or open parent terminal. A live
wallpaper retains its shells until you exit them. The workstation package
includes its own login entry. A separate coordinator runs in the user
session. The wallpaper opens one Bash at login without taking focus away
from restored applications.

Run `./desktop-hub --restore` to remove managed user entries, restore
preferences that still match what Trinity applied and disable wallpaper
startup for this account. Existing shells and versioned files remain.
After all wallpaper shells exit, press Ctrl+Shift+Q on the desktop or use
`./desktop-terminal --stop`. Both refuse to interrupt active shells.

## Dependencies and validation

Use Python 3, Bash, `python3-gi`, `gir1.2-gtk-3.0`, `gir1.2-vte-2.91`,
the system SVG loader, MATE and Greybird. Optional `gir1.2-wnck-3.0`
enables window matching and return. See the [terminal project](https://github.com/freecomputation/desktop-terminal)
for its widget tests.

In a disposable MATE session, test all palettes at 1280 × 800 and on a
smaller display. Check focus, panel applets, output privacy, branching
after changing directories, window restoration, monitor removal, suspend
and the next login. Confirm trial expiry and restoration preserve unrelated
user changes and a later edit to the default terminal profile. Keep hardware observations separate from model tests.
