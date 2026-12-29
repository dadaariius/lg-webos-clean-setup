# Custom home screen

[Clean Your TV for LG webOS](https://github.com/Razdva122/clean-your-tv-lg-webos) installs a personal Home screen. This guide uses the **No-root** edition, which needs an active [Developer Mode](04-developer-mode.md) session. The computer can be switched off after setup.

The project README and installer docs were checked while this guide was written. Current published release at that time: **v1.36.0**. Always read the project's own install and recovery pages before you run a newer release.

Corrections against an older short description of that project:

- The hide control is labelled **Hide from Home**, not "Hide on Home".
- Triple Home must be three presses **within two seconds**, releasing between presses.
- After that emergency exit, open **Home Helper** and choose **Start Helper**. Opening Home alone does not resume control.
- `tvhome.layout` is more than `{ids, hidden}`. Current Home requires `version: 1` and a `catalog` array as well. The layout script keeps those fields from the live value.
- `cytv restore` returns LG Home behaviour and leaves the apps installed. Use `cytv uninstall` only when you want the packages removed.
- `--non-interactive` needs a previously trusted connection. Use the interactive installer for first setup.

## Download and verify the installer

Download the console installer for your computer from the [latest release](https://github.com/Razdva122/clean-your-tv-lg-webos/releases/latest):

| Computer | Console file |
| --- | --- |
| Linux x64 | `cytv-linux-x64` |
| macOS Apple Silicon | `cytv-macos-arm64` |
| macOS Intel | `cytv-macos-x64` |
| Windows x64 | `cytv-windows-x64.exe` |

The same release also publishes graphical packages. This guide uses the console binary.

Download `SHA256SUMS` from that same release and verify the file:

```sh
scripts/verify_sha256.sh ./downloads/cytv-linux-x64 ./downloads/SHA256SUMS
chmod +x ./downloads/cytv-linux-x64
```

On Linux or macOS, restore the executable bit if the download lost it. Do not skip the checksum check.

## Install the No-root edition

Turn the TV on. Enable Developer Mode and Key Server. Then run:

```sh
./cytv install --host <TV-IP> --edition no-root
```

The installer asks for the Developer Mode passphrase and then asks you to accept a pairing prompt on the TV. Approve pairing with the remote.

Optional wrapper that prompts for the passphrase with hidden input:

```sh
scripts/cytv_passphrase.sh --host <TV-IP> --cytv ./cytv -- install --edition no-root
```

The wrapper needs `expect`. If the prompt text does not match, run `cytv` yourself and type the passphrase when asked. Never put `<PASSPHRASE>` in a script or in this repository.

Check status after install:

```sh
./cytv status --host <TV-IP> --edition no-root
```

`--non-interactive` is available after the computer already trusts the TV and has usable credentials:

```sh
./cytv status --host <TV-IP> --edition no-root --non-interactive
```

On a first run, omit `--non-interactive`.

To return to LG Home without removing the apps:

```sh
./cytv restore --edition no-root
```

Add `--host <TV-IP>` if more than one saved TV exists.

## Everyday use

- Short **Home** opens Clean Your TV while Home control is on.
- **Hold OK** on a tile to pick it up, then move it with the arrows and press OK to place it.
- To hide a tile, pick it up, move to **Hide from Home**, and press OK. The app stays installed. Restore it later with **+ / Add app**.
- Short presses also work: **Home settings > Tiles and grid > Edit tiles**.
- Press **Home three times within two seconds** to stop Home control and return to LG Home. Saved preferences stay.

Do the triple-Home check once after installation so you know the recovery path works.

## Optional readout of app IDs

Tile order uses app IDs, not the names on the icons. The optional readout pairs over SSAP and prints those IDs:

```sh
python3 scripts/list_apps.py --host <TV-IP>
```

Accept the pairing prompt on the TV. The client key is stored in `.tv-client-key`, which `.gitignore` excludes. Do not copy that file into the repository.

The script tries `wss` on port 3001, then `ws` on port 3000. Current Home pins an HDMI input as `input:` plus the input app ID, for example `input:com.webos.app.hdmi1`. Use the `layoutId` column from the readout when you edit a layout file.

This script was not re-run against a TV when this repository was published.

## Tile order in localStorage

Home keeps the layout in localStorage key `tvhome.layout`. Current Home, checked in `launcher/app-library.js`, stores JSON of this shape:

```json
{
  "version": 1,
  "ids": ["netflix", "youtube.leanback.v4"],
  "hidden": [],
  "catalog": [],
  "showAddApp": true
}
```

`ids` is the order. `hidden` is the list of IDs kept off Home. `catalog` is inventory metadata. A file that contains only `ids` and `hidden` is not enough for Home to load; the helper script copies `catalog` and the other fields from the live value.

Developer Mode exposes a web inspector on `<TV-IP>:9998`. Open Home on the TV first. Then:

```sh
python3 scripts/tv_layout.py --host <TV-IP> --dump
```

Edit [`examples/layout.example.json`](../examples/layout.example.json). The example lists `netflix`, `sky`, `youtube.leanback.v4`, `com.apple.appletv`, and `com.webos.app.hdmi1`. Replace those IDs with the ones from your TV. If the readout shows an HDMI tile as `input:com.webos.app.hdmi1`, use that form.

Apply the file:

```sh
python3 scripts/tv_layout.py --host <TV-IP> --layout examples/layout.example.json
```

The script writes a backup under `backups/`, which is gitignored, then reloads Home.

Restore a backup:

```sh
python3 scripts/tv_layout.py --host <TV-IP> --restore backups/tvhome.layout.<timestamp>.json
```

You can also edit the same key by hand: open `http://<TV-IP>:9998` or add `<TV-IP>:9998` in `chrome://inspect`, then use the console. The helper script exists so you do not have to paste JSON into that console.

If Home rejects a damaged layout, restore the backup. If that fails, use [recovery](06-recovery.md).

If the custom Home feels slow on an entry-level set, see [performance](07-performance.md).
