# Hosted CI status

- `.github/workflows/evidence.yml` (`generate-evidence`, manual):
  runs harness, clean-copy byte-compare, pin check, manifest
  generation, tamper-abort, commits logs + MANIFEST.sha256.
- `.github/workflows/verify.yml` (`verify-evidence`, push/dispatch):
  harness rerun byte-compare, `sha256sum -c MANIFEST.sha256`,
  tamper-abort, pin check.

No hosted run is claimed beyond what the repository Actions tab
shows. Committed `logs/` and `MANIFEST.sha256`, when present, are
the output of the generate-evidence run that produced them.
