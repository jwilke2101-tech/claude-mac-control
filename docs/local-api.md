# Local agent API

The bridge talks to a small app on your Mac that does the real work (screen capture, synthetic mouse
and keyboard events, a visible pointer). Any app that answers these endpoints works with the bridge.

## Rules every implementation must follow

- Listen on `127.0.0.1` only. Never on `0.0.0.0`, never forwarded to the internet.
- Require the header `X-Agent-Token` and compare it in constant time. Store the token in a file
  with mode `600` inside a folder with mode `700`.
- Offer a pause switch the person can reach in one click (menu bar). While paused, answer every
  request with `423 Locked`.
- Show that control is happening: a coloured border around the screen and a labelled pointer
  that moves to each target. `X-Actor: claude` tells the app who is acting.
- Log actions without content: for typed text, log the length, never the text.

## Endpoints

Coordinates are normalised to `0..1` of the screen (the bridge converts from screenshot pixels).

| Method | Path | Body | Result |
|---|---|---|---|
| GET | `/info` | – | JSON: screen size, mouse position, permissions, paused |
| GET | `/screen?w=1280&q=0.6` | – | JPEG, headers `X-Img-W`, `X-Img-H` |
| POST | `/move` | `{x, y}` | `200` |
| POST | `/click`, `/doubleclick`, `/rightclick` | `{x, y}` | `200` |
| POST | `/drag` | `{x1, y1, x2, y2}` | `200` |
| POST | `/scroll` | `{x, y, dy, dx?}` | `200` |
| POST | `/type` | `{text}` | `200` |
| POST | `/key` | `{key, mods?}` | `200` |

## macOS building blocks

- Screen: ScreenCaptureKit (`SCScreenshotManager`) – needs *Screen Recording* permission.
- Input: `CGEvent` (mouse, scroll, keyboard, `keyboardSetUnicodeString` for text) – needs *Accessibility*.
- Server: `Network.framework` `NWListener` bound to the loopback interface.
- Overlay: a borderless, click-through `NSWindow` at `.screenSaver` level for border and pointer.
