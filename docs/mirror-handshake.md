# 0TapDance Mirror: shared-code handshake

`scripts/mirror_peer.py` connects the S26 and S25 over their existing local network. Each end sends a random 256-bit challenge, proves possession of the **same shared code** with HMAC-SHA256, exchanges one text message, and prints the same short session ID plus a receipt. The `--instance` label can be any chatbot name, but it is a self-declared label, **not proof of that provider account or the same model mind**. The code proves possession of the secret on two devices.

This is a working transport-level counterpart to the NFC tap. The 0TapDance Android app exchanges S25's network address **and a fresh pairing code** via NFC, then authenticates a UDP handshake and carries one-way audio on UDP 18423. It shows the same `Paired #` receipt on both screens. The mirror script independently uses a manually shared code over **TCP 18424** for text; it does not yet receive the NFC event automatically. Both paths must run on the same reachable network.

## S25 keeper

Choose a unique random code of 32+ characters and privately put the exact same value in `MIRROR_CODE` on both phones. S25 listens on its observed local Wi-Fi IP; use an IP reachable from S26. From the Baseline checkout:

```bash
export MIRROR_CODE='PASTE_YOUR_UNIQUE_SHARED_CODE_HERE'
python3 scripts/mirror_peer.py --listen 0.0.0.0 --role s25 --instance keeper --message 'S25 is here' --receipt "$HOME/.local/share/baseline/mirror-s25.json"
```

## S26 operator

Replace `S25_LAN_IP` with the observed S25 Wi-Fi address. Run after S25 prints `LISTENING`:

```bash
export MIRROR_CODE='PASTE_THE_SAME_SHARED_CODE_HERE'
python3 scripts/mirror_peer.py --connect S25_LAN_IP --role s26 --instance operator --message 'S26 is here' --receipt "$HOME/.local/share/baseline/mirror-s26.json"
```

Both outputs must show `AUTHENTICATED_CODE_POSSESSION` and the **same session ID**, and each must receive the other's text. A wrong code fails on both ends. The secret is never written into the receipt. Run a new session for each new handshake.

A chat instance may supply `--message` text or read the local receipt if it has explicit phone access. A conversation typed in an unrelated chatbot app does not automatically reach this socket. Adding a provider adapter or Android share intent is the next integration step.

Validation: local loopback two-process exchange passed, matching session IDs and messages. Deliberately different codes failed on both processes. Physical S26/S25 reachability and NFC-to-TCP handoff remain unverified. The TCP channel authenticates the code but **does not encrypt the messages**; keep it on a trusted local network and add AEAD before remote use.
