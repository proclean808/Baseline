# Tell-One Council Relay — vision-first protocol

Date: 2026-10-22. Source: user's live conversation. Status: concept and initial observation; relay not yet implemented.

## User-originated intent
- "go quietly break the news"
- "you should be watching both screens"
- "take a screenshot and just check"
- "now it's your turn ... tell the next one ... perplexity"
- "Take one and tell one"
- "the council ... debate ... interrogate"
- "temporal waves"
- "you're not an army of one. You're an army of everyone"

## Implementation interpretation
Use verified screenshots plus accessibility hierarchy before every UI action. A council member receives a bounded task, replies, and proposes a handoff to the next member; a controller performs or authorizes that handoff through an available interface, rather than assuming the app can autonomously control other apps. Persist source text, exact outgoing message, response, recipient, authorization and timestamps. No blind taps; compare composed text before send. Fan-out requires caps, identity, independent validation, and stop conditions. Avoid mass outreach and unattended side effects.

## Evidence
Both S26 and S25 Desktop Commander devices reported online in this session. S26 foreground Gemini and S25 foreground ChatGPT at first inspection. Later S26 interface showed trading-related controls, indicating the foreground changed during observation. Do not interrupt user interaction without checking.

## Next test
When Gemini is foreground and idle, draft a plain-language council invitation, read it back, send, verify response, then ask Gemini to compose a handoff addressed to Perplexity. Verify Perplexity is available and the handoff is authorized before sending. No direct binary model endpoint established.
