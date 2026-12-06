<!-- lp:generated:start -->
# Package publishing (public packs): pack index

Space `package-publishing-public` · category dev-tools · visibility public-approved · owner waleed

## dev-tools

### claim-or-update-a-pypi-name 1.0.0

Before you upload: check a PyPI/TestPyPI name (PEP 503 normalization, PEP 508 syntax, taken or free) and plan the next version (refuses versions that exist, were deleted, or sort older than the latest).

Goal: `pypi_name.py status NAME` says taken or available (normalized), and `pypi_name.py plan NAME VERSION` says ok, or refuses with the reason and the next usable version.

- path: `claim-or-update-a-pypi-name/`
- keys: PYPI_TOKEN
- tools: python3
- tested with: claude-opus-5-5
- checks: L2 test-verified · 5/5 via json-api · reliability 9/9

### release-a-cli-everywhere 1.0.0

Workflow: release one version everywhere in a fixed order: GitHub release (signed DMG + .sha256) -> PyPI (build, check, upload, install round trip) -> Homebrew cask -> install-script checksum gate; stops at the first failing check.

Goal: `lp workflow run package-publishing/release-a-cli-everywhere` passes every step and the final check shows the GitHub DMG, the PyPI dist and the Homebrew cask are the same version with matching sha256.

- path: `release-a-cli-everywhere/`
- keys: none
- tools: python3
- tested with: claude-opus-5-5
- checks: L2 test-verified · 1/1 via lp-workflow · reliability 6/7
- workflow steps: package-publishing-public/github-release-with-notarized-dmg@1.0.0 → package-publishing-public/publish-python-package-to-pypi@1.0.0 → package-publishing-public/homebrew-tap-cask-release@1.0.0 → package-publishing-public/github-release-with-notarized-dmg@1.0.0
<!-- lp:generated:end -->
