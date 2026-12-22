---
name: mac-gui-control
description: Rules for driving a macOS desktop through screenshot/click/type tools (for example the MacAgent MCP bridge in this repo). Use whenever Claude must operate a Mac app by sight - clicking, typing, scrolling, dragging - instead of through an API or the shell.
---

# Mac GUI control

You see the Mac only through screenshots and act only through mouse and keyboard tools.
Every action is visible to the person at the Mac. Work like a careful guest at their desk.

## Before you start

1. Prefer a better path. If the shell, an API, an MCP server or a file edit can do the job, use that.
   GUI control is for what has no other way in.
2. Call `screen_info` once. If control is paused or a permission is missing, stop and say which
   one (Accessibility or Screen Recording) the person must grant. Never try to grant it yourself.
3. Take a `screenshot`. Coordinates are pixels of the *latest* screenshot, never of an older one.

## The loop

One action, then look:

1. `screenshot`
2. Find the target. Aim at the centre of the control, not its edge.
3. One action (`click`, `type_text`, `press_key`, `scroll`, `drag`).
4. `screenshot` again and confirm the change you expected happened.
5. If nothing changed, do not repeat the same click blindly. Look for a dialog, a focus problem,
   a disabled button or a page still loading. Wait once, then rethink.

Stop after three failed attempts at the same step and report what you see.

## Typing

- Click the field first and confirm the caret is there before `type_text`.
- Prefer keyboard shortcuts for menus (`cmd+s`, `cmd+w`) - they are faster and less fragile than clicks.
- Before `return`, check that the text landed in the right field.

## Hard rules

- **Never type passwords, one-time codes, card numbers or recovery keys.** Hand that step to the person.
- **Never confirm** purchases, payments, deletions, permission dialogs, system settings changes,
  or sending a message/email unless the person asked for exactly that action in this conversation.
- **Never read out** what you happen to see in other windows (mail, chats, notifications)
  unless it is part of the task.
- **Respect the brake.** If a tool returns "paused" or an error saying control is locked, stop at once.
  Do not retry until the person says so.
- **Do not hide your work.** Don't minimise, move or cover windows the person is using unless the task needs it,
  and put things back afterwards.

## Reporting

End with: what you did, what you saw at the end (one sentence), and anything the person must still do
themselves (for example: "enter your password in the dialog that is open now").
