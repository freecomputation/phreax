.PHONY: check package
check:
	python3 -B tests.py -v
package: check
	python3 -B build.py
