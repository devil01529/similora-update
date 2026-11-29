# Similora first release under a new Android identity

## Why this is a new app

The original private Android signing keystore and update-metadata private key were not recovered. Android will not accept a replacement-signed APK as an update to existing `org.similora.app` installations. The first replacement therefore uses package `app.similora.mobile`, version name `3.0.0`, version code `1`. It installs alongside the old app. Do not uninstall the old app or clear its data until migration is verified.

## Functionality preservation

The build uses the existing native Java source, Android resources, existing app WebView/account implementation, and the same pinned clinical asset recovery/branding preparation pipeline. The intended changes are limited to:
- new Android package ID and matching update-provider authority;
- fresh Android APK signing certificate;
- fresh update-manifest signing key and embedded public key;
- version 3.0.0 / version code 1 for the new package lineage.

The build must not delete or replace the original clinical source, data, user interface, account approval, encrypted local vault, backup/restore, AI provider, repertory search, or update logic. Repository regression tests and release identity checks run before artifact upload.

## First build

1. Add a GitHub Actions repository secret named `SIMILORA_BACKUP_PASSPHRASE`, with a strong unique passphrase of at least 20 characters. Store it in your password manager. It encrypts the owner-only signing backup artifact.
2. Open Actions → **Build first Similora APK (new identity)** → Run workflow.
3. Wait for all tests and build steps to pass. The workflow does not publish a GitHub Release.
4. Download the artifact `Similora-3.0.0-new-identity-and-owner-backup` within 30 days. Keep the APK, SHA256SUMS and encrypted backup.
5. Decrypt the backup using the passphrase, then store two offline copies. The archive contains `similora-release.p12`, `store-password`, `update-private.pem`, and `release-config.json`.
6. Configure future-release repository secrets: `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS` (value `similora`), and `UPDATE_PRIVATE_KEY_PEM`. Do not commit secret values.
7. Install the APK as a separate app. Test login/approval, repertory books and searches, offline workflows, patient/case records, notes, encrypted storage, backup export/import, AI configuration, update checks, print and file pickers on the actual phone.
8. Export an encrypted backup from the old app and test importing a copy into the new app. Verify records before deciding whether to retire the old app.

## Test limits

The workflow runs the repository's Python regression tests, pinned source/asset preparation, native Android compilation, APK package/version/signature checks, and signed update metadata/hash checks. It does not by itself prove every Android device interaction, server-side account state, AI provider account, or full data migration. A physical-phone acceptance test is mandatory before calling this production-ready.

The first workflow creates a fresh signing identity once, uploads its private components only inside an encrypted owner backup, then commits only the public identity configuration and signed update manifest so the installed app can verify its update channel. It does not publish an APK release or write private keys into Git. The generator refuses to run again after the new identity is initialized; future releases must reuse the owner-backed keys.
