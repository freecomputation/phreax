.PHONY: check package stage
check:
	python3 -B tests.py -v
	python3 -B test_first_login.py -v
	python3 -B test_stage.py -v
	python3 -B test_castling.py -v
	python3 -B test_scribe.py -v
	python3 -B test_forge.py -v
	python3 -B test_pilgrim.py -v
package: check
	python3 -B build.py

stage: check
	python3 -B stage.py
