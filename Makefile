.PHONY: check package stage simulate console benchmark
check:
	python3 -B test_boot_lab.py -v
	python3 -B tests.py -v
	python3 -B test_first_login.py -v
	python3 -B test_system_console.py -v
	python3 -B test_workspace_planner.py -v
	python3 -B test_desktop_profile.py -v
	bash -n terminal_core/desktop.bash
	./desktop-hub --help
	./desktop-terminal --help
	python3 -B test_security_patcher.py -v
	python3 -B test_release_monitor.py -v
	python3 -B test_assembly.py -v
	./master-controller check
	python3 -B test_stage.py -v
	python3 -B test_guest_launcher.py -v
	python3 -B test_image_builder.py -v
	python3 -B test_forge.py -v
	python3 -B test_workstation_preview.py -v
package: check
	python3 -B build.py

stage: check
	python3 -B stage.py

simulate:
	./system-console simulate all

console:
	./system-console

benchmark:
	python3 -I tools/benchmark-system-console.py
