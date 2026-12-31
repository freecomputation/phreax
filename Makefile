.PHONY: backend qualify check-core check package stage simulate console benchmark research handoff book retirement
check: check-core
	python3 -B test_boot_lab.py -v
	python3 -B tests.py -v
	python3 -B test_first_login.py -v
	python3 -B test_workspace_planner.py -v
	python3 -B test_desktop_profile.py -v
	./desktop-hub --help
	python3 -B test_stage.py -v
	python3 -B test_guest_launcher.py -v
	python3 -B test_image_builder.py -v
	python3 -B test_forge.py -v
	python3 -B test_workstation_preview.py -v

check-core: research book
	python3 -B test_lifecycle.py -v
	python3 -B test_measurement.py -v
	python3 -B test_core.py -v
	python3 -B test_security_patcher.py -v
	python3 -B test_release_monitor.py -v
	python3 -B test_system_console.py -v
	python3 -B test_assembly.py -v
	python3 -B test_backend.py -v
	./system-coordinator --help
	./master-controller check

qualify: check-core
	python3 -B build_backend.py
	@echo 'Offline backend checks passed. No service started or hardware result recorded.'

research:
	python3 -I -B research/reproduce.py

handoff:
	python3 -I -B research/test_transport.py -v
	python3 -I -B research/reproduce.py --native

book:
	python3 -I -B research/unpack.py --check

retirement:
	node research/retirement/test.js

backend:
	python3 -B build_backend.py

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
