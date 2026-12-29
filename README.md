# LG webOS clean setup

A reusable guide for reducing ads and tracking on an LG webOS TV, then optionally installing a custom home screen. The steps use the TV remote where possible. Helper scripts take addresses and secrets as arguments or prompts. Nothing in this repository stores a real TV address, account, or key.

**Tested on:** LG UR76 series, webOS 25. Menu names move between models and firmware versions. If a label is missing, search the TV user guide for the English name.

On-screen labels are given in English, with the German label from a German-language TV in parentheses when that label was checked.

## Disclaimer

This project is provided as-is, with no warranty. Developer Mode, sideloaded apps, DNS changes, and a factory reset can interrupt apps or remove sideloaded software. Use them at your own risk. This project is not affiliated with LG, AdGuard, or the Clean Your TV authors.

Do not commit client keys, backups, logs, or virtualenvs. `.gitignore` already excludes those files.

## What this guide covers

1. [Privacy checklist](docs/01-privacy.md) — turn off optional tracking and ads with the remote.
2. [DNS filter](docs/02-dns.md) — point the TV at AdGuard DNS `94.140.14.14`.
3. [Why CleanYourTV by Gathin23 does not run on LG](docs/03-not-android.md) — that tool uses ADB, and webOS has no ADB.
4. [Developer Mode](docs/04-developer-mode.md) — required for the no-root custom home screen.
5. [Custom home screen and tile order](docs/05-custom-home.md) — install Clean Your TV for LG webOS, then arrange tiles.
6. [Recovery](docs/06-recovery.md) — return to LG Home, undo DNS, and factory-reset only as a last resort.
7. [Performance](docs/07-performance.md) — memory pressure, swap, DNS delays, and a read-only Developer Mode diagnostic.

An optional [app and input readout](docs/05-custom-home.md#optional-readout-of-app-ids) lists the IDs you need for a layout file.

## Before you start

- Write down the current values of any setting you change.
- Keep the TV and the computer on the same trusted local network.
- Use placeholders such as `<TV-IP>`, `<GATEWAY-IP>`, and `<PASSPHRASE>` in your own notes. The scripts ask for these values. They are not stored in this repository.
- After a firmware update, walk through the privacy checklist again. Some options return to their defaults.

## Suggested order

1. Complete the privacy checklist.
2. Set DNS if you want network-level filtering. Switch back to automatic DNS if an app stops working.
3. If you want a custom home screen, set up Developer Mode, then install the no-root edition of Clean Your TV for LG webOS.
4. Learn the recovery gestures before daily use: press Home three times within two seconds to return to LG Home.

## Scripts

| Script | Purpose |
| --- | --- |
| [`scripts/verify_sha256.sh`](scripts/verify_sha256.sh) | Check a downloaded `cytv` file against the release `SHA256SUMS`. |
| [`scripts/cytv_passphrase.sh`](scripts/cytv_passphrase.sh) | Optional wrapper that prompts for the Developer Mode passphrase with hidden input. |
| [`scripts/list_apps.py`](scripts/list_apps.py) | Optional SSAP readout of app IDs and inputs. Stores the client key in a gitignored local file. |
| [`scripts/tv_layout.py`](scripts/tv_layout.py) | Back up, apply, or restore the Home layout through the web inspector. |

The helper scripts in this repository were not re-run against a TV when the repository was published. Confirm each script on your own set before you rely on it.

```sh
python3 scripts/list_apps.py --self-test
python3 scripts/tv_layout.py --self-test
scripts/cytv_passphrase.sh --help
scripts/verify_sha256.sh --help
```

## License

[MIT](LICENSE). Copyright the contributors.
