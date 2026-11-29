# Similora major-improvements execution plan

Status: development branch opened; implementation and verification not yet complete.

## Protected baseline
- Stable Android baseline: `app.similora.mobile`, version 3.0.0, versionCode 1.
- Keep the existing 3.0.0 APK artifact and live website available and unchanged.
- Do not regenerate the Android keystore or update-metadata key.
- Do not run the current first-identity workflow for future builds: it generates fresh keys and pushes identity files to `main`, so it is not a safe repeatable release workflow.
- Keep all implementation isolated on `work/major-improvements-2026` and subsequent feature branches until the complete release gate passes.

## Execution order
1. **Build and source audit**
   - Map the maintained Android build source, recovered web assets, website source, backend/API, data sources, and current automated/device test coverage.
   - Identify differences between the 3.0.0 Android baseline and the current website.
   - Verify signing continuity prerequisites without exposing or copying private key material.
2. **Shared UI/navigation foundation**
   - Improve responsive navigation, visual consistency, themes, accessibility, touch targets, typography, and reduced-motion behavior on both surfaces.
3. **Clinical workflow improvements**
   - Improve repertory search, rubric selection, analysis/matrix evidence, Materia Medica navigation/comparison, and case/consultation workflow.
   - Preserve source hierarchy, original grades, provenance, existing scoring semantics, and existing records.
4. **Data continuity and security**
   - Validate offline behavior, sync/conflict handling where supported, encrypted backup/restore, authentication, approval, and session handling.
5. **Release engineering**
   - Create a repeatable build/test pipeline that uses the existing owner-held signing identity and metadata key; never generate replacement keys.
   - Test APK package/version/certificate, update metadata signature, checksums, install/upgrade behavior, and rollback.
6. **Full verification and coordinated release**
   - Run all regression, feature, migration, security, performance, browser, and real-device checks.
   - Deploy the website and publish the Android update together only after all agreed scope passes.
   - Keep the current stable APK and website as rollback baseline.

## Hard release gate
No production deployment, public release, update-channel metadata change, or merge to the production branch before all work is complete and tests pass. A failed or unavailable test is a release blocker, not a pass. Record test commands, results, device/browser coverage, and remaining limitations. Do not claim real-device verification unless it has actually been performed.

## Initial source findings
- The current Android APK is assembled by `android-rebuild/build.py` from recovered and overlaid web assets using the pinned SDK tools.
- `android-rebuild/prepare_assets.py` reconstructs the clinical web assets from the hash-pinned v1.41 APK and applies the Similora overlays.
- The repository contains a separate website builder and website samples; the exact production website source/build/deployment path still needs mapping.
- `android-rebuild/README.md` contains older package/version/signing documentation and must be reconciled with the current 3.0.0 new-identity build before it is used as release guidance.
- The current first-identity workflow is not a repeatable future release workflow: it creates new signing keys and commits/pushes public identity files to `main`. Do not rerun it for updates.

