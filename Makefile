.PHONY: check package stage simulate console benchmark
check:
	python3 -B tests.py -v
	python3 -B test_first_login.py -v
	python3 -B test_gilead.py -v
	python3 -B test_patches.py -v
	python3 -B test_release_monitor.py -v
	./master-controller check
	python3 -B test_stage.py -v
	python3 -B test_castling.py -v
	python3 -B test_scribe.py -v
	python3 -B test_forge.py -v
	python3 -B test_pilgrim.py -v
package: check
	python3 -B build.py

stage: check
	python3 -B stage.py

simulate:
	./system-console simulate all

console:
	./system-console

benchmark:
	python3 -I tools/benchmark-gilead.py
