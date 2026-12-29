# Privacy checklist

Do these steps with the remote. They do not need Developer Mode.

Paths below start at **Settings > All Settings** (Einstellungen > Alle Einstellungen). Labels differ by model and firmware. After each change, leave the menu and open it again to confirm the value stuck.

Some telemetry, including cast statistics and crash reporting, has no off switch on the tested set.

## 1. Live Plus

Turn **Live Plus** off if the TV shows that switch.

On many 2021–2024 sets the path is **All Settings > General > System > Additional Settings > Live Plus**. On webOS 25, also open **User Agreements** (Benutzervereinbarungen) and withdraw **Viewing Information** if that item is listed. Some sets omit the Live Plus switch; the agreement is then the control that remains.

## 2. User Agreements and the consent banner

Open **User Agreements** (Benutzervereinbarungen). A common path on recent sets is **All Settings > Support > Privacy & Terms > User Agreements** (Unterstützung > Privatsphäre & Bedingungen > Benutzervereinbarungen).

- Keep the items the TV marks as required, usually the terms of use and the privacy policy.
- Decline the optional agreements.
- If a consent-management screen appears, choose **Reject all** (Alle ablehnen).

If an app later asks for an agreement, read which item it needs and restore only that consent.

## 3. Restricted Ad Tracking

Open **Advertisement** (Werbung). On recent German firmware this sits under **Support > Privacy & Terms > Advertisement**. Older sets place it under **General > System > Additional Settings**.

1. Turn **Restricted Ad Tracking** (Eingeschränktes AD-Tracking) **on**.
2. Choose **Reset Ad ID** (AD ID zurücksetzen).

Ads can still appear. These switches limit personalised tracking.

## 4. Home screen promotions

Open **Home Settings** (Startseiten-Einstellungen), often under **General > System > Additional Settings**.

- Turn **Home Promotion** off.
- Turn **Content Recommendations** (Inhaltsempfehlungen) off.

## 5. Screen saver ads and Stingray ambient channels

After a long idle period, some LG sets start Stingray Moodscapes ambient channels, including **Zen LIFE by Stingray**. Those channels are ad-supported. They are not a normal installed app, so they cannot be uninstalled from the app list.

The reported fix is to turn the promotional screensaver off. Afterwards LG shows a plain clock. Menu paths below were reported by sources and may vary by model and firmware.

1. Open **Settings > All Settings > General > System > Additional Settings > Screen Saver Settings** (Einstellungen > Alle Einstellungen > Allgemein > System > Zusätzliche Einstellungen > Bildschirmschoner-Einstellungen).
2. Turn **Screen Saver Ads** (Bildschirmschoner-Werbung) **Off**. Some firmware labels this **Screen Saver Promotion** or **Screen saver advertising**.
3. Leave the screen saver itself enabled if you want the idle clock. Turning the whole screen saver off is a separate choice.

If Clean Your TV Home is installed, it has its own screensaver. Open **Home settings > Screensaver** and switch **Ambient glow** to **Clock only**. That setting applies to the custom Home idle screen. LG's own idle screen still follows the LG Screen Saver Ads switch.

Fallback reported by sources, and may vary: open **LG Gallery+**, select the icon in the top right, open the screensaver settings, and choose the clock. LG documents that top-right control as **My Page**, where Always Ready and screensaver settings can be reviewed.

## 6. AI recommendations

Turn **AI Recommendations** (AI-Empfehlungen) off. The usual path is **General > AI Service > AI Recommendation** (Allgemein > AI-Dienst > AI-Empfehlungen). Also turn off **Smart Tips** if that item is listed.

## 7. Turn on via mobile

Turn **Turn on via mobile** (TV Ein mit Mobilgerät) off, including the Wi-Fi and Bluetooth options under it. This stops the TV from waking because of a phone on the network.

## 8. SDDP

If the TV shows an **SDDP** switch, turn it off. On some recent sets this lives under **Support > IP Control Settings**. On others the control is only in a hidden installer menu. Skip this step if you cannot find the switch.

## 9. Unneeded apps

Delete apps you do not use. Open the app list, select an app, and remove it if the TV offers that action. System apps that cannot be removed can stay.

## 10. After a firmware update

Walk through this checklist again. Firmware updates can restore promotional or tracking options.

Continue with [DNS filtering](02-dns.md).
