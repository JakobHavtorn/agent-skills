# Inspired by: https://blog.mathieu-leplatre.info/tips-for-your-makefile-with-python.html
#             https://www.thapaliya.com/en/writings/well-documented-makefiles/

.DEFAULT_GOAL := help

help:  ## Display this help
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n\nTargets:\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-25s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

.PHONY: install
install:  ## Install pre-commit hooks for local development.
	pip install pre-commit ruff
	pre-commit install

.PHONY: test
test:  ## Run the unit tests (skillctl + skill-graph).
	python3 tests/test_skillctl.py
	python3 tests/test_skill_graph.py

.PHONY: pre-commit
pre-commit:  ## Run the pre-commit hooks on all files.
	pre-commit run --all-files --verbose

.PHONY: setup
setup:  ## Link skills into a harness (default: opencode). Usage: make setup AGENT=opencode
	python3 bin/skillctl link --agent $(AGENT) --force
