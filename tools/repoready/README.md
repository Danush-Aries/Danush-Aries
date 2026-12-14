# RepoReady

A dependency-free, read-only repository readiness checker for students and developers. Python 3.10+.

```sh
python tools/repoready/repoready.py .
python tools/repoready/repoready.py . --json --strict
```

Checks README, license, gitignore, CI, test folders and common JavaScript/Python dependency files. JSON output can be consumed by CI or an agent. Strict mode exits 1 when a check needs review. No files are modified or commands executed. Presence checks are not proof a build works; run the repository's real build and tests separately.

## Tests

```sh
cd tools/repoready
python -m unittest -v
```
