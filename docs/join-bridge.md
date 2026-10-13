# Private Join notification bridge

This standard-library Python client provides device inventory and one-device status notifications. It exposes no clipboard, SMS, app-opening, URL, file, media, or arbitrary action fields. No Join connector was available during discovery on October 13, 2026.

Vendor references, read October 13, 2026:

- [Join API](https://joaoapps.com/join/api/): credential acquisition, URL encoding, inventory endpoint and notification fields.
- [Vendor notification example](https://joaoapps.com/hrf_faq/how-can-i-send-a-message-to-a-join-device-from-eventghost/): exact HTTPS sendPush endpoint.

The operator must validate that the credential belongs to the intended account before the first live request. This implementation and its tests do not retrieve a live inventory or send a push.

Store the Join API key in a private file owned by the current user, exact mode `0600`, outside Git and shared Android storage. The script accepts `--key-file`; alternatively supply `JOIN_API_KEY` through an existing private credential loader. There is no API-key command-line argument. Do not paste credentials into shell history or turn on shell tracing.

Inventory command, after the account credential has been validated:

```bash
python3 scripts/join_bridge.py --key-file "$HOME/.config/statestack/join.key" list-devices
```

The inventory output includes only device ID/name/type, API level and model. Registration tokens, account identifiers and unexpected API response fields are omitted. Store one verified device ID in a second owned mode-`0600` file. Groups, multiple IDs, partial names and a device that differs from that file are refused.

Notification command, once the intended receiving device has been verified:

```bash
python3 scripts/join_bridge.py --key-file "$HOME/.config/statestack/join.key" notify \
  --allowlist-file "$HOME/.config/statestack/join-device-id" \
  --device-id VERIFIED_EXACT_DEVICE_ID --text 'PlatFormula.One connection test.'
```

Text is limited to 160 printable characters; use only non-sensitive status messages. The title is fixed. The vendor API uses a credential-bearing HTTPS query URL: this client never prints it, disables environment proxies and refuses redirects. HTTP timeout is 15 seconds. Response data is capped at 1 MiB, and exceptions/API errors are replaced by fixed messages. Successful API acceptance does not prove the phone displayed the notification; target-device confirmation remains separate.

Join's own API documentation describes the `text` field as usable by Tasker/EventGhost. A notification may therefore be observed by existing receiving automation. Review that device's Join/Tasker configuration before the first test; this client cannot guarantee that an existing profile will not react to a notification.

Fixture-only validation:

```bash
python3 -m unittest discover -s tests -p test_join_bridge.py -v
python3 -m py_compile scripts/join_bridge.py
```

Tests mock transport and use synthetic credentials; no network, phone actions or paid APIs occur.
