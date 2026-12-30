// SPDX-License-Identifier: AGPL-3.0-only
// Local demonstration launcher. Requires the private Ecne guest lab.
package main

import (
	"bytes"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"strings"
	"syscall"
)

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, "Trinity trial:", err)
		os.Exit(1)
	}
}

const help = `Trinity GNU/Linux    /    Offline desktop trial with security-guardian
  try-trinity                    Open the converted Trinity workstation
  try-trinity --from-trisquel    Start a fresh Trisquel desktop for workstation-installer
  try-trinity --check            Check the guest files and viewer without booting

One temporary disk per session. No network, host disk or folder sharing.
A guest restart keeps this session. Powering off or closing the window
discards the guest changes. Use only test data. Never use your own password.
Ctrl+Alt+F toggles full screen. Ctrl+Alt+G releases the keyboard and pointer.`

func run() error {
	mode := "desktop"
	if len(os.Args) > 1 {
		mode = os.Args[1]
	}
	if len(os.Args) > 2 {
		return errors.New(help)
	}
	testing := mode == "--test-boot" || mode == "--test-trisquel"
	fresh := mode == "--from-trisquel" || mode == "--test-trisquel"
	if mode == "--help" || mode == "-h" {
		fmt.Println(help)
		return nil
	}
	if !testing && !fresh && mode != "desktop" && mode != "--check" {
		return errors.New(help)
	}
	if os.Geteuid() == 0 || os.Geteuid() != os.Getuid() {
		return errors.New("start the demo as your ordinary desktop user")
	}
	exe, err := os.Executable()
	if err != nil {
		return err
	}
	lab := filepath.Join(filepath.Dir(exe), "lab")
	if err = os.Chdir(lab); err != nil {
		return errors.New("the private guest lab must be beside this launcher")
	}
	if mode != "--check" && os.Getenv("DISPLAY") == "" && os.Getenv("WAYLAND_DISPLAY") == "" {
		return errors.New("run from the graphical desktop")
	}
	base := "vm/pilot9.qcow2"
	if fresh {
		base = "vm/ecneguest.qcow2"
		info, err := os.Lstat("vm/conversion/guest.pass")
		if err != nil || !info.Mode().IsRegular() || info.Mode().Perm()&0077 != 0 {
			return errors.New("the disposable guest account file must be present and private")
		}
	}
	for _, path := range []string{base, "vm/ecneguest.qcow2", "vm/conversion/desktop.img", "vm/conversion/control", "vm/conversion/pilot9.iso", "guest-ui/ui-sdl.so", "guest-ui/ui-opengl.so", "tools/usr/bin/qemu-system-x86_64", "tools/usr/bin/qemu-img"} {
		f, e := os.Lstat(path)
		if e != nil || !f.Mode().IsRegular() {
			return errors.New("a local trial file is missing or changed")
		}
	}
	lock, err := os.OpenFile("work/viewer.lock", os.O_CREATE|os.O_RDWR, 0600)
	if err != nil {
		return err
	}
	defer lock.Close()
	if syscall.Flock(int(lock.Fd()), syscall.LOCK_EX|syscall.LOCK_NB) != nil {
		return errors.New("the trial is already running")
	}
	session, err := os.MkdirTemp("work", "desktop-")
	if err != nil {
		return err
	}
	defer os.RemoveAll(session)
	disk := filepath.Join(session, "scratch.qcow2")
	lib := "LD_LIBRARY_PATH=" + filepath.Join(lab, "tools/usr/lib/x86_64-linux-gnu")
	img := exec.Command("tools/usr/bin/qemu-img", "create", "-q", "-f", "qcow2", "-F", "qcow2", "-b", "../../"+base, disk)
	img.Env = []string{"PATH=/usr/bin:/bin", "LC_ALL=C", lib}
	img.Stderr = os.Stderr
	if img.Run() != nil {
		return errors.New("cannot open the read-only guest checkpoint")
	}
	// The X200 has two cores. Leave the first free, constrain even busy boots
	// to 55% of the second and stop the session if the temporary scope fails.
	args := []string{"--user", "--scope", "--quiet", "--property=CPUQuota=55%",
		"/usr/bin/nice", "-n", "16", "/usr/bin/ionice", "-c", "3", "/usr/bin/taskset", "-c", "1",
		"/usr/bin/env", "-u", "DBUS_SESSION_BUS_ADDRESS", lib, "QEMU_MODULE_DIR=" + filepath.Join(lab, "guest-ui"),
		"SDL_RENDER_DRIVER=software", "SDL_AUDIODRIVER=dummy", "TMPDIR=" + filepath.Join(lab, session)}
	if mode == "--check" {
		args = append(args, "SDL_VIDEODRIVER=dummy")
	}
	args = append(args, "tools/usr/bin/qemu-system-x86_64", "-name", "Trinity GNU/Linux - disposable workstation",
		"-no-user-config", "-accel", "kvm", "-cpu", "host", "-m", "1536", "-smp", "1",
		"-display", "sdl,gl=off", "-nic", "none", "-L", "tools/usr/share/seabios", "-L", "tools/usr/share/qemu",
		"-monitor", "none", "-serial", "none", "-sandbox", "on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny",
		"-kernel", "vm/conversion/control", "-append", "root=/dev/vda rw rootwait console=tty0 panic=0",
		"-vga", "std", "-device", "qemu-xhci", "-device", "usb-tablet",
		"-drive", "file="+disk+",if=none,id=trial,format=qcow2,cache=none", "-device", "virtio-blk-pci,drive=trial,serial=trinity-pilot",
		"-drive", "file=vm/conversion/pilot9.iso,media=cdrom,format=raw,readonly=on")
	switch mode {
	case "--check":
		args = append(args, "-S", "-qmp", "stdio")
	case "--test-boot", "--test-trisquel":
		args = append(args, "-qmp", "unix:vm/demo.sock,server=on,wait=off")
	default:
		fmt.Println("Trinity GNU/Linux   /   offline guest   /   temporary session   /   security-guardian checks")
		fmt.Println("Allow 3-5 minutes for MATE to start. The screen may be dark for a while.")
		fmt.Println("Ctrl+Alt+F toggles full screen. Ctrl+Alt+G releases the keyboard and pointer.")
		fmt.Println("Guest restarts keep changes. Shutting down or closing the window discards them.")
		if fresh {
			fmt.Println("\nInside the guest, press Ctrl+Alt+T, then F11. Run the following command.")
			fmt.Println("  cd /opt/trial && ./before && ./start")
			fmt.Println("Read the proposed changes. Enter alone cancels. Retry with the guest kit in MATE Terminal.")
			fmt.Println("Use only the disposable guest password at the guest's sudo prompt.")
			fmt.Println("Read it privately on the host in", filepath.Join(lab, "vm/conversion/guest.pass"))
			fmt.Println("After conversion run /opt/trial/proof in the guest, then restart the guest to try the workstation-installer menu entry.")
		} else {
			fmt.Println("Open workstation-installer from the MATE menu to verify this guest.")
		}
	}
	cmd := exec.Command("/usr/bin/systemd-run", args...)
	cmd.Env = []string{"PATH=/usr/bin:/bin", "LC_ALL=C.UTF-8"}
	for _, k := range []string{"DISPLAY", "XAUTHORITY", "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR", "HOME", "USER", "DBUS_SESSION_BUS_ADDRESS"} {
		if v := os.Getenv(k); v != "" {
			cmd.Env = append(cmd.Env, k+"="+v)
		}
	}
	cmd.Stderr = os.Stderr
	if mode == "--check" {
		cmd.Stdin = strings.NewReader("{\"execute\":\"qmp_capabilities\"}\n{\"execute\":\"query-kvm\"}\n{\"execute\":\"quit\"}\n")
		out, err := cmd.Output()
		if err != nil || !bytes.Contains(out, []byte("\"enabled\": true")) || bytes.Contains(out, []byte("\"error\"")) {
			return errors.New("offline guest check failed")
		}
		fmt.Println("Guest disk, KVM, CPU limit and SDL startup checked with a dummy display.")
		return nil
	}
	// systemd-run --scope executes QEMU in the foreground. If the
	// launcher terminal is closed, let QEMU exit before removing its disk.
	stop := make(chan os.Signal, 1)
	signal.Notify(stop, os.Interrupt, syscall.SIGTERM, syscall.SIGHUP)
	defer signal.Stop(stop)
	if err := cmd.Start(); err != nil {
		return err
	}
	done := make(chan struct{})
	defer close(done)
	go func() {
		select {
		case <-stop:
			_ = cmd.Process.Signal(syscall.SIGTERM)
		case <-done:
		}
	}()
	return cmd.Wait()
}
