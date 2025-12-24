SHELL := /bin/bash

SKILL_NAME := terminal-context
INSTALL_SH := skills/codex/terminal-context/scripts/install.sh

.PHONY: help install reinstall smoke test unit uninstall

help:
	@echo "Targets:"
	@echo "  make install     Install $(SKILL_NAME) into Codex (~/.codex/skills) and link tc-* into ~/.local/bin"
	@echo "  make reinstall   Same as install"
	@echo "  make smoke       Run a quick end-to-end sanity check (requires Kitty running)"
	@echo "  make test        Run unit tests"
	@echo "  make uninstall   Remove installed skill + tc-* links (optional)"

install:
	bash "$(INSTALL_SH)"

reinstall: install

# Quick verification that doesn't rely on PATH (calls the repo scripts directly).
# Requires Kitty remote control to be enabled + a live socket (auto-discovered via /tmp/kitty*).
smoke:
	@echo "Running smoke check (expects Kitty to be running)..."
	env -u KITTY_LISTEN_ON -u TC_KITTY_SOCKET python3 skills/codex/terminal-context/scripts/tc-context --summary >/dev/null
	@echo "OK: tc-context can talk to Kitty"

test unit:
	python3 -m unittest discover -s tests -v

uninstall:
	@echo "Removing installed skill + tool links (if present)..."
	rm -rf "$${CODEX_HOME:-$$HOME/.codex}/skills/$(SKILL_NAME)"
	rm -f "$$HOME/.local/bin/tc-context" "$$HOME/.local/bin/tc-output" "$$HOME/.local/bin/tc-send" "$$HOME/.local/bin/tc-watch"
	@echo "Done"

