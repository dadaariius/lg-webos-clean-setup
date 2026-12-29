# DNS filter

You can send the TV's DNS lookups to AdGuard DNS so many ad and tracker names fail to resolve. This does not need Developer Mode.

AdGuard publishes `94.140.14.14` as a public default resolver that blocks ads, tracking, and phishing. Confirm the current addresses on [AdGuard's public DNS page](https://adguard-dns.io/en/public-dns.html) before you rely on them.

## Why a static address is required

The TV lets you edit the DNS server only after you leave automatic network setup. That means you enter:

- TV address: `<TV-IP>`
- Subnet mask: `<SUBNET-MASK>`
- Gateway: `<GATEWAY-IP>`
- DNS server: `94.140.14.14`

Read the current values first and keep a photo or a private note. Do not put those values in this repository.

## DHCP reservation

Reserve `<TV-IP>` in the router for the TV. A reservation keeps the same address after a reboot, which matters for Developer Mode, the inspector, and SSAP later.

Pick an address that does not collide with another device. If the router already assigned the TV an address, reserving that same address is the least disruptive choice.

## Set DNS on the TV

On webOS 6 and later, including webOS 25:

1. Open **Settings > All Settings > General > Network** (Einstellungen > Alle Einstellungen > Allgemein > Netzwerk).
2. Open the active **Wi-Fi Connection** or **Wired Connection (Ethernet)**.
3. Open **Advanced Wi-Fi Settings** or **Edit**.
4. Turn off automatic setup if the TV requires that before DNS can be edited.
5. Keep the reserved `<TV-IP>`, `<SUBNET-MASK>`, and `<GATEWAY-IP>`.
6. Set the DNS server to `94.140.14.14`.
7. Save and reconnect.

Older webOS versions place Network under **Connection**. LG documents the per-version path in [its DNS help article](https://www.lg.com/us/support/help-library/lg-tv-how-to-manually-change-the-dns-server-settings--20150576570174).

If the TV also receives an IPv6 DNS server, that second resolver can bypass the IPv4 filter. Check the connection details after saving.

## Check and undo

Open a streaming app, the LG content store, and the TV clock. If an app stops working, switch the connection back to **Set Automatically** and reconnect. You can also restore the original manual values from your note.

A DNS filter cannot stop an app that uses a cached address, a direct IP connection, or its own encrypted DNS.

Continue with [why the Android CleanYourTV tool does not apply](03-not-android.md), or skip ahead to [Developer Mode](04-developer-mode.md) if you already know you want a custom home screen.
