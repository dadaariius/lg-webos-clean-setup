# Developer Mode

The no-root edition of Clean Your TV for LG webOS needs LG Developer Mode. Developer Mode can install and remove apps. Use it at your own risk.

Official LG instructions: [App Testing with Developer Mode App](https://webostv.developer.lge.com/develop/getting-started/developer-mode-app).

## Install and sign in

1. On the TV, open the LG content store and install **Developer Mode**.
2. Open the app and sign in with an LG developer account. Create one at [webostv.developer.lge.com](https://webostv.developer.lge.com) if needed.
3. Turn on **Dev Mode Status**. The TV restarts.
4. Open Developer Mode again.
5. Turn on **Key Server** when an installer asks for it. Leave Developer Mode open while a computer tool is connecting.
6. The six-character **Passphrase** on that screen is the TV code. It is not your LG account password. Match upper and lower case.

## Country pitfall

The LG developer account country must match the TV's **LG Services Country** (LG-Dienstland).

The account country cannot be changed later. If sign-in fails with a region mismatch, change the TV's LG Services Country to the country of the existing account.

Changing the TV service country can hide regional apps from the content store. Note the current country before you change it.

On recent sets the country path is **All Settings > General > System > Location > LG Services Country**.

## Session length and renewal

Community documentation, including [webOS Homebrew](https://www.webosbrew.org/devmode/), describes a Developer Mode session of up to 1000 hours. LG's own page says the session is limited and shows the remaining time in **Remain Session**.

Before the timer reaches zero, connect the TV to the internet, open Developer Mode, and press **EXTEND**. LG staff have said there is no fixed limit on how many times a session can be extended. If the timer has already run out, it cannot be extended.

When Developer Mode turns off, LG uninstalls apps that were installed through Developer Mode. That includes a no-root Clean Your TV installation.

LG also turns Developer Mode off after repeated reboots while the TV has no network.

Clean Your TV offers optional auto-renewal under **Home settings > Developer Mode**. That option is off by default. Keep watching the official timer even if auto-renewal is on. Auto-renewal cannot extend a session after the TV has been offline past the limit.

## Keep the address stable

Developer Mode tools use the TV address. A [DHCP reservation](02-dns.md#dhcp-reservation) avoids a silent address change.

Continue with [the custom home screen](05-custom-home.md).
