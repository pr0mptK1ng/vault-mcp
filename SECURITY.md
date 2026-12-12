# Security policy

## Supported versions

Only the latest release receives fixes.

## Reporting a vulnerability

Please do not open a public issue for security problems. Use GitHub's private vulnerability reporting on this repository (Security tab, then "Report a vulnerability").

Include the version, the steps to reproduce, and what an attacker could read or change.

## What the server protects

- Every note path is resolved and must stay inside the vault folder. Tests cover `../`, absolute paths and mixed separators.
- Hidden folders such as `.obsidian` are never listed or searched.
- The server only reads and writes `.md` files through the functions in `vault.py`.
