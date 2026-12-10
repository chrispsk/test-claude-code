---
name: readme-generator
description: Generate or refresh README.md from the actual repository (structure, commands, configuration). Use when the README is missing, stale, or after structural changes.
---

# README generator

Write a README a new contributor can follow without asking questions. Derive everything from
the repository; do not invent features.

1. Gather facts (read, don't guess):
   - purpose: `CLAUDE.md`, existing README, `docs/specs/`
   - stack and commands: `pyproject.toml`, `.pre-commit-config.yaml`, `.github/workflows/`
   - configuration: `.env.example` (variable names only, never values)
   - layout: `git ls-files | cut -d/ -f1-2 | sort -u`
2. Write these sections, in order:
   1. Title and one-sentence purpose
   2. Quick start (clone, install, run, test) as copy-ready commands
   3. Project structure (tree of top-level folders with one-line descriptions)
   4. Configuration (variables from `.env.example` and where secrets go)
   5. Quality checks (what CI enforces and how to run each locally)
   6. Contributing (workflow, commit style, review)
3. Verify every command you list actually runs. Remove any that don't.
4. Keep it under ~250 lines; link to `docs/` for depth.

Never include secrets, internal hostnames, or personal data.
