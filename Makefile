.PHONY: check package stage
check:
	python3 -B tests.py -v
	python3 -B test_stage.py -v
package: check
	python3 -B build.py

stage: check
	python3 -B stage.py
