# Developer commands. Run `make` or `make help` to list them.
# Works with the GNU Make 3.81 shipped with macOS.

SHELL := /bin/bash
.DEFAULT_GOAL := help

UV     ?= uv
PYTHON := $(UV) run python
PORT   ?= 8000
VERSION ?=
# commits: the revisions to read, by default the commits the branch adds to main
RANGE  ?= origin/main..HEAD
# coverage: more options for pytest-cov, as CI gives for the summary of a run
COVERAGE_ARGS ?=
# social, screenshot: one theme (dark or light), or both when empty
THEME  ?=
# the repository on GitHub: github-settings, rulesets and rulesets-check talk to it
REPO   ?= DmytroPalahin/git-cheat-sheet

.PHONY: help setup lint commits test coverage i18n changelog check html pdf site build serve social screenshot \
	links notes release-check update clean github-settings rulesets rulesets-check

help: ## Show this help
	@printf "\033[1mGit Cheat Sheet\033[0m: make <target>\n\n"
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

setup: ## Install the Python environment and the Git hooks
	$(UV) sync --locked
	$(UV) run pre-commit install --install-hooks --hook-type pre-commit --hook-type commit-msg

lint: ## Run every pre-commit hook on every file, except the tests (make test)
	SKIP=pytest $(UV) run pre-commit run --all-files --show-diff-on-failure

commits: ## Check the messages of the commits the branch adds to main, e.g. make commits RANGE=v1.1.1..HEAD
	$(PYTHON) -m tools.commit_msg --range "$(RANGE)"

test: ## Run the test suite
	$(UV) run pytest

coverage: ## Run the test suite and list the lines of tools/ it does not reach
	$(UV) run pytest --cov $(COVERAGE_ARGS)

i18n: ## Check that the translations match the English structure
	$(PYTHON) -m tools.i18n

changelog: ## Check the format of CHANGELOG.md
	$(PYTHON) -m tools.changelog check

check: lint commits test ## The Lint and Test jobs of CI: the hooks on every file, the commit messages, the tests

html: ## Build the print-ready HTML into dist/html
	$(PYTHON) -m tools.build html

pdf: ## Build the PDFs of every language into dist/pdf (needs Chrome or Chromium)
	$(PYTHON) -m tools.build pdf

site: ## Build the website with the PDFs into dist/site
	$(PYTHON) -m tools.build site

build: site ## Build everything (website and PDFs)

serve: ## Serve dist/site on http://localhost:8000, or on another port: make serve PORT=8080
	$(PYTHON) -m http.server $(PORT) --directory dist/site

social: ## Build the social preview into social-preview/, e.g. make social THEME=dark (needs Chrome or Chromium)
	$(PYTHON) -m tools.social $(if $(THEME),--theme $(THEME))

screenshot: ## Build the picture of the READMEs into docs/screenshot/, e.g. make screenshot THEME=dark (needs Chrome or Chromium)
	$(PYTHON) -m tools.screenshot $(if $(THEME),--theme $(THEME))

links: ## Check the links of every Markdown file (needs lychee)
	lychee --config .lychee.toml --no-progress './**/*.md'

notes: ## Print the release notes of VERSION, e.g. make notes VERSION=1.0.0
	@test -n "$(VERSION)" || { echo "usage: make notes VERSION=X.Y.Z" >&2; exit 2; }
	@$(PYTHON) -m tools.changelog notes $(VERSION)

# The two files are read in the folder, and a tag names HEAD: they have to be committed as they
# stand, or the answer is about a commit nobody made.
release-check: ## Check that HEAD can be tagged, e.g. make release-check VERSION=1.2.0
	@test -n "$(VERSION)" || { echo "usage: make release-check VERSION=X.Y.Z" >&2; exit 2; }
	@git diff --quiet HEAD -- pyproject.toml CHANGELOG.md \
		|| { echo "✗ pyproject.toml or CHANGELOG.md has changes that are not committed: a tag names a commit" >&2; exit 1; }
	@test "$$($(PYTHON) -c 'from tools.build import project_version; print(project_version())')" = "$(VERSION)" \
		|| { echo "✗ pyproject.toml is not at version $(VERSION)" >&2; exit 1; }
	@$(PYTHON) -m tools.changelog notes "$(VERSION)" >/dev/null
	@git merge-base --is-ancestor HEAD origin/main \
		|| { echo "✗ HEAD is not a commit of origin/main: a release is tagged on main" >&2; exit 1; }
	@echo "✓ HEAD can be tagged v$(VERSION): pyproject.toml, CHANGELOG.md and main agree"

update: ## Update the rev of the pre-commit hooks and the versions of uv.lock, as Dependabot does
	$(UV) run pre-commit autoupdate
	$(UV) lock --upgrade

clean: ## Remove build outputs and caches
	rm -rf dist .pytest_cache .ruff_cache

github-settings: ## Apply the settings kept on GitHub only: description, topics, Pages, merge methods, security (needs gh)
	gh repo edit $(REPO) \
		--description "Modern Git cheat sheet, from the first commit to history surgery | English · Français · Русский · Українська, with print-ready PDFs" \
		--homepage "https://dmytropalahin.github.io/git-cheat-sheet/" \
		--add-topic git,cheatsheet,git-cheat-sheet,version-control,github,github-cli,gitignore,gitattributes \
		--add-topic documentation,pdf,reference,english,french,russian,ukrainian
	gh api --method POST repos/$(REPO)/pages -f build_type=workflow >/dev/null 2>&1 || \
		gh api --method PUT repos/$(REPO)/pages -f build_type=workflow
	@# a merge commit or a squash: GitHub cannot sign the commits of "Rebase and merge"
	gh api --method PATCH repos/$(REPO) --silent \
		-F allow_merge_commit=true -F allow_squash_merge=true -F allow_rebase_merge=false \
		-F delete_branch_on_merge=true
	@# secrets: an alert for each one in the history, and a push that carries one is refused
	gh api --method PATCH repos/$(REPO) --silent \
		-f "security_and_analysis[secret_scanning][status]=enabled" \
		-f "security_and_analysis[secret_scanning_push_protection][status]=enabled"
	@# Dependabot alerts, then its security updates, which need them
	gh api --method PUT repos/$(REPO)/vulnerability-alerts
	gh api --method PUT repos/$(REPO)/automated-security-fixes
	@# the form SECURITY.md sends a reporter to
	gh api --method PUT repos/$(REPO)/private-vulnerability-reporting
	@# a run that calls an action by tag is refused; the token of a run only reads
	gh api --method PUT repos/$(REPO)/actions/permissions \
		-F enabled=true -f allowed_actions=all -F sha_pinning_required=true
	gh api --method PUT repos/$(REPO)/actions/permissions/workflow \
		-f default_workflow_permissions=read -F can_approve_pull_request_reviews=false

rulesets: ## Send the rulesets of .github/rulesets to GitHub: update each one, or create it (needs gh and jq)
	@set -eu; \
	for file in .github/rulesets/*.json; do \
		name=$$(jq -r .name "$$file"); \
		id=$$(gh api repos/$(REPO)/rulesets --jq ".[] | select(.name == \"$$name\") | .id"); \
		if [ -n "$$id" ]; then \
			gh api --method PUT "repos/$(REPO)/rulesets/$$id" --input "$$file" --silent; \
			echo "updated: $$name ($$id)"; \
		else \
			gh api --method POST repos/$(REPO)/rulesets --input "$$file" --silent; \
			echo "created: $$name"; \
		fi; \
	done

rulesets-check: ## Compare the rulesets GitHub holds with the files of .github/rulesets (needs gh and jq)
	@set -eu; bad=0; \
	for file in .github/rulesets/*.json; do \
		name=$$(jq -r .name "$$file"); \
		id=$$(gh api repos/$(REPO)/rulesets --jq ".[] | select(.name == \"$$name\") | .id"); \
		if [ -z "$$id" ]; then echo "missing on GitHub: $$name ($$file)" >&2; bad=1; continue; fi; \
		if gh api "repos/$(REPO)/rulesets/$$id" \
				--jq '{name, target, enforcement, conditions, bypass_actors, rules}' | jq -S . | \
				diff - <(jq -S . "$$file"); then \
			echo "✓ $$name: GitHub holds the rules of $$file"; \
		else \
			echo "✗ $$name: GitHub (<) and $$file (>) differ" >&2; bad=1; \
		fi; \
	done; \
	exit $$bad
