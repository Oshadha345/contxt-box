# Security Policy

ConTXT BOX is local-first and reads files with the permissions of the current user.

## Supported Versions

Only the latest `main` branch is supported until the first stable release.

## Reporting

Report security issues privately through GitHub security advisories when available, or open a minimal issue that does not include sensitive file contents.

## Local Safety

- Do not run extraction on untrusted files without understanding the selected engine.
- Generated context is written only under `.contextbox/`.
- User files must never be overwritten by ConTXT BOX.
- MCP clients should point `--root` at the narrowest folder needed for the task.
