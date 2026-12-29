# Performance on entry-level models

This note is for entry-level LG sets. It was observed on the tested UR76 series, which has about 1.3 GB of RAM. Other models can behave differently.

On that set, LG's own Home stays loaded behind the custom Home. The process is the Flutter client `com.webos.app.home`. It used about one third of a CPU core while the custom Home was in front. Memory pressure then caused swapping, and the TV felt slow.

These checks and tips do not need a factory reset. Menu names may vary.

## Compare with LG Home

Press **Home three times within two seconds** to stop the custom Home and open LG Home. Use the TV for a few minutes. If LG Home is also slow, the cause is more likely memory pressure, a stuck background process, or the network filter than the custom launcher alone.

Resume the custom Home later with **Home Helper > Start Helper**.

## Clear swap with a cold restart

1. Turn **Quick Start+** off if the TV shows that switch. A reported path is **All Settings > General > System > Additional Settings > Quick Start+**. The path may vary.
2. Unplug the TV from power for about one minute.
3. Plug it back in and wait for a full start. Standby is not a cold restart.

Quick Start+ keeps more of the previous session in memory. Turning it off makes the next start slower and can free memory that was held across standby.

## Lighten the custom Home

- If the installed Home offers reduced motion, turn it on.
- Choose a lighter theme if one is available. Classic is the built-in default.
- Hide unused tiles. Hidden apps stay installed and use less work on the Home grid.

A Classic theme focus-glow redraw issue was reported as addressed in upstream **v1.37.0**. When this note was written, the latest published Clean Your TV release was **v1.36.0**, and no `v1.37.0` tag was present. Treat that fix as unverified until the upstream release notes say so.

## DNS can delay app launches

AdGuard DNS can delay or fail an app launch when the app needs a blocked host. If launches stall after the [DNS filter](02-dns.md) is enabled, switch the TV back to automatic DNS and try the same app again. Keep the filter only if the apps you use still start normally.

## Read-only diagnostic over Developer Mode SSH

This snippet only reads status. It does not change the TV. Developer Mode and **Key Server** must be on. Use the developer key file from your computer, not the six-character passphrase, as the SSH identity after the key has been unlocked.

Replace the placeholders. Do not paste a real address or key path into this repository.

```sh
ssh -i <PATH-TO-DEVELOPER-KEY> -p 9922 prisoner@<TV-IP> \
  'uptime; echo; free; echo; cat /proc/loadavg; echo; ps -eo pid,pcpu,rss,etime,comm --sort=-pcpu'
```

What to look for:

- `free` shows whether swap is in use.
- `ps` sorted by CPU shows whether `com.webos.app.home` or another process is busy.
- Load average on webOS is often inflated by driver threads in uninterruptible sleep (`D` state). A high load average alone does not prove the TV is CPU-bound. Compare it with `%CPU` from `ps` and with how the remote actually feels.

If SSH asks for a passphrase, unlock the developer key first with the code shown in the Developer Mode app. Keep that code and the key file off this repository.

This diagnostic command was not re-run against a TV when this note was written.
