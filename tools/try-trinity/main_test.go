// SPDX-License-Identifier: AGPL-3.0-only
package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// Exercise the argument parser without opening a desktop, starting a guest
// or needing any of the private test lab. The test binary lives in Go's
// temporary build directory, away from the operator's guest images.
func TestArguments(t *testing.T) {
	saved := os.Args
	t.Cleanup(func() { os.Args = saved })
	for _, arg := range []string{"--help", "-h"} {
		os.Args = []string{"try-trinity", arg}
		if err := run(); err != nil {
			t.Fatal(err)
		}
	}
	for _, args := range [][]string{{"--x200"}, {"--install"}, {"--check", "more"}, {"--from-trisquel", "--test-boot"}} {
		os.Args = append([]string{"try-trinity"}, args...)
		if err := run(); err == nil || err.Error() != help {
			t.Fatal("unexpected mode accepted", args)
		}
	}
}

func TestCheckRequiresPrivateLab(t *testing.T) {
	if os.Geteuid() == 0 || os.Geteuid() != os.Getuid() {
		t.Skip("ordinary user test")
	}
	exe, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	if _, err = os.Lstat(filepath.Join(filepath.Dir(exe), "lab")); !os.IsNotExist(err) {
		t.Fatal("run with go test in a clean temporary build directory")
	}
	saved := os.Args
	t.Cleanup(func() { os.Args = saved })
	os.Args = []string{"try-trinity", "--check"}
	if err := run(); err == nil || !strings.Contains(err.Error(), "private guest lab") {
		t.Fatal("missing lab did not stop the check", err)
	}
}
