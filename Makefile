.PHONY: build verify integration

build:
	python3 tools/build.py

verify:
	python3 tools/build.py --check
	python3 -m unittest discover -s tests
	node --check assets/course.js
	node --test tests/progress.test.cjs
	terraform fmt -check -recursive labs
	terraform fmt -check - < labs/tf12/after.tf.txt
	terraform fmt -check - < labs/tf12/import.tf.txt
	python3 labs/replay.py
	python3 labs/lab.py tf01 tf02 tf04 tf05 tf06 tf07 tf08 tf10 tf11 tf12 tf15 tf16 tf18

integration:
	python3 labs/lab.py --providers tf03 tf09 tf13 tf14 tf17
