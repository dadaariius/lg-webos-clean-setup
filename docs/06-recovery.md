# Recovery

Use the least destructive step that restores a usable TV.

## Return to LG Home

Press **Home three times within two seconds**, releasing between presses. Home control stops and LG Home opens. Preferences stay.

To resume Clean Your TV later, open **Home Helper** and choose **Start Helper**.

From a computer, with the same installer and TV:

```sh
./cytv restore --host <TV-IP> --edition no-root
```

`restore` puts LG Home back in control. It does not uninstall the apps.

## Developer Mode expired

If the Developer Mode timer reaches zero, LG turns Developer Mode off and removes apps that were installed through it. The custom home screen then disappears.

1. Open Developer Mode and sign in again.
2. Turn **Dev Mode Status** on and wait for the restart.
3. Reinstall the no-root edition if the apps were removed.
4. Press **EXTEND** before the next expiry. Optional auto-renewal does not replace checking the official timer.

A TV that reboots many times with no network can also lose Developer Mode.

## Reset DNS to automatic

1. Open **Settings > All Settings > General > Network**.
2. Open the active Wi-Fi or wired connection.
3. Turn **Set Automatically** back on, or restore the original manual values from your private note.
4. Reconnect and open a streaming app.

Do this if a filtered DNS server breaks an app, the store, or Developer Mode renewal.

## Layout went wrong

If you still have a backup from `scripts/tv_layout.py`:

```sh
python3 scripts/tv_layout.py --host <TV-IP> --restore backups/<backup-file>.json
```

Home must be open and Developer Mode must still be active for the inspector on port 9998.

You can also rearrange tiles on the TV: hold OK, or use **Home settings > Tiles and grid > Edit tiles**.

## Remove Clean Your TV

If you want the packages gone, not just LG Home restored:

```sh
./cytv uninstall --host <TV-IP> --edition no-root
```

Follow the installer's prompts. Keep the computer connection until it reports that removal was verified. Read the project's [recovery notes](https://github.com/Razdva122/clean-your-tv-lg-webos/blob/main/docs/RECOVERY.md) if removal stops.

## Factory reset

Use a factory reset only when the TV is unusable and the steps above failed. A reset erases accounts, apps, network settings, and Developer Mode. You will set the TV up again from the beginning.

The reset path is usually **All Settings > General > System > Reset to Initial Settings**. Confirm the label on your firmware before you continue.

After the reset, repeat the [privacy checklist](01-privacy.md). DNS, Developer Mode, and the custom home screen are gone until you set them up again.

If the TV is usable but slow, try the [performance](07-performance.md) steps before a factory reset.
