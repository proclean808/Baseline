# Desktopless two-phone Desktop Commander topology

Date: 2026-10-22. User reports improved connectivity after letting each phone connect to its own hotspot and wants examination of unconventional Android-to-Android Desktop Commander use.

## Verified
- Two Android Termux devices have been reached via Remote Desktop Commander connector in this conversation.
- The official remote Desktop Commander repository describes Windows/macOS/Linux host systems, and hosted relay flow: AI client -> mcp.desktopcommander.app -> device agent -> local shell -> response.
- Official docs describe controlling a PC from a phone, not specifically the phone-as-host and phone-as-client setup.
- Upstream GitHub issue #673 (Sep 2026) documents another Android/Termux remote experiment with an earlier version, so first-ever use is unproven.

## Architectural distinction
Phone can simultaneously host ChatGPT/Gemini user interfaces, Termux/ADB execution, and the remote agent. Both devices online through the hosted MCP relay does not prove direct phone-to-phone transport. Hotspot selection may change network egress and connection persistence but needs routing and timing measurements.

## Verification plan
Read-only compare per-device Wi-Fi/hotspot network state, assigned addresses, routes, and relay connection status without collecting passwords or private tokens. Measure 20 sequential authenticated round trips and reconnection after idle; distinguish relay latency from peer-to-peer local messaging. Confirm VNC and Portal states separately. Do not claim originality or local-only execution without evidence.

## Sources
https://github.com/desktop-commander/remote-desktop-commander
https://github.com/wonderwhy-er/DesktopCommanderMCP/issues/673
https://desktopcommander.app/mcp/
