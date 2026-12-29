# Why CleanYourTV by Gathin23 does not work on LG

[CleanYourTV by Gathin23](https://github.com/Gathin23/cleanyourtv) is a tool for Android TV and Google TV. It talks to the set over ADB, the Android debug bridge.

LG webOS is a different operating system. It has no ADB service, so that tool cannot connect, disable packages, or install its launcher.

The same project says so on its own site: Samsung, LG, Roku, Vizio, and Hisense VIDAA sets are outside the Android TV flow. For those brands it points people at remote-control privacy settings instead.

For an LG webOS TV, use:

1. The [privacy checklist](01-privacy.md) and optional [DNS filter](02-dns.md).
2. If you want a replacement home screen, [Clean Your TV for LG webOS](https://github.com/Razdva122/clean-your-tv-lg-webos), described in [the custom home screen guide](05-custom-home.md).

Those are separate projects. This repository is not affiliated with either one.
