.PHONY: pubs cv cv-apply preview build deploy deploy-live update-theme

PYTHON ?= .venv/bin/python

pubs:
	$(PYTHON) scripts/import_publications.py

cv:
	$(PYTHON) scripts/import_cv.py --input sources/cv/cv_en.docx

cv-apply:
	$(PYTHON) scripts/import_cv.py --apply

preview:
	hugo server

build:
	./scripts/build.sh

deploy: build
	./scripts/deploy.sh --dry-run

deploy-live: build
	./scripts/deploy.sh --publish

update-theme:
	hugo mod get -u ./...
	hugo mod tidy