# S26 DroidVNC-NG live admin panel inspection

Date: 2026-10-22. Device SM-S948U1. Desktop Commander -> Termux -> ADB launched installed DroidVNC-NG main activity. Foreground verified. Accessibility UI dump read.

Observed: Interface Any, port 5900, intent API access key present and masked, Screen Capturing DENIED, Input DENIED, Notifications GRANTED, Start on Boot DENIED. Password field appeared without a visible value; no claim that a VNC password is set. No screen stream, VNC listener, viewer connection or binary council relay verified.

Safety: upstream warns standard VNC session data is not fully encrypted. Do not expose 5900 on public interfaces; require explicit screen-sharing consent and authenticated encrypted transport. Do not grant MediaProjection/appops or accessibility permission without user approval. Do not print or commit access keys.

Next: with user consent, configure strong VNC password, bind only to appropriate private interface or tunnel, enable screen capture/input through Android's user-facing permission flow, connect local viewer, verify screenshot and one reversible authorized interaction. Compare with Portal and CLI ADB approach.

Source: https://github.com/bk138/droidVNC-NG/blob/master/README.md
