RUN = robot --pythonpath . --listener libraries.FailureListener --outputdir results

.PHONY: install test smoke negative lint format

install:
	pip install -r requirements.txt -r requirements-dev.txt

test:
	$(RUN) tests

smoke:
	$(RUN) -i smoke tests

negative:
	$(RUN) -i negative tests

lint:
	ruff check .
	ruff format --check .
	robot --pythonpath . --dryrun --outputdir results/dryrun tests

format:
	ruff check --fix .
	ruff format .
