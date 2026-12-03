# Developer commands. Run `make` or `make help` to list them.
# Works with the GNU Make 3.81 shipped with macOS.

SHELL := /bin/bash
.DEFAULT_GOAL := help

UV     ?= uv
PYTHON := $(UV) run python
PORT   ?= 8000
VERSION ?=

.PHONY: help setup lint test i18n changelog check html pdf site build serve links notes update clean github-settings

help: ## Show this help
	@printf "\033[1mGit Cheat Sheet\033[0m: make <target>\n\n"
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

setup: ## Install the Python environment and the Git hooks
	$(UV) sync --locked
	$(UV) run pre-commit install --install-hooks --hook-type pre-commit --hook-type commit-msg

lint: ## Run every pre-commit hook on every file
	$(UV) run pre-commit run --all-files --show-diff-on-failure

test: ## Run the test suite
	$(UV) run pytest

i18n: ## Check that the translations match the English structure
	$(PYTHON) -m tools.i18n

changelog: ## Check the format of CHANGELOG.md
	$(PYTHON) -m tools.changelog check

check: lint test ## Everything CI checks (lint includes i18n and changelog)

html: ## Build the print-ready HTML into dist/html
	$(PYTHON) -m tools.build html

pdf: ## Build the PDFs of every language into dist/pdf (needs Chrome or Chromium)
	$(PYTHON) -m tools.build pdf

site: ## Build the website with the PDFs into dist/site
	$(PYTHON) -m tools.build site

build: site ## Build everything (website and PDFs)

serve: ## Serve dist/site on http://localhost:$(PORT)
	$(PYTHON) -m http.server $(PORT) --directory dist/site

links: ## Check the links of every Markdown file (needs lychee)
	lychee --config .lychee.toml --no-progress './**/*.md'

notes: ## Print the release notes of VERSION, e.g. make notes VERSION=1.0.0
	@test -n "$(VERSION)" || { echo "usage: make notes VERSION=X.Y.Z" >&2; exit 2; }
	@$(PYTHON) -m tools.changelog notes $(VERSION)

update: ## Update the pre-commit hooks and the locked Python dependencies
	$(UV) run pre-commit autoupdate
	$(UV) lock --upgrade

clean: ## Remove build outputs and caches
	rm -rf dist .pytest_cache .ruff_cache

github-settings: ## Set the repository description, website and topics on GitHub (needs gh)
	gh repo edit DmytroPalahin/git-cheat-sheet \
		--description "📋 Modern Git cheat sheet, from the first commit to history surgery. English · Français · Русский · Українська, with print-ready PDFs." \
		--homepage "https://dmytropalahin.github.io/git-cheat-sheet/" \
		--add-topic git,cheatsheet,git-cheat-sheet,version-control,github,github-cli,gitignore,gitattributes \
		--add-topic documentation,pdf,reference,english,french,russian,ukrainian
	gh api --method POST repos/DmytroPalahin/git-cheat-sheet/pages -f build_type=workflow >/dev/null 2>&1 || \
		gh api --method PUT repos/DmytroPalahin/git-cheat-sheet/pages -f build_type=workflow
