---
name: action-creator
description: "Create reusable, user-triggered one-click automations (send payment reminder, forward bugs, archive newsletters) with typed parameters and a whitelisted operation set."
keywords: [action, automate, one-click, template, reminder, forward, archive, workflow, button, recurring]
allowed-tools: [automation, email, files]
---

# Action Creator Playbook

Actions are user-triggered automations. Listeners are event-triggered; use action-creator only when the user clicks something.

## Design steps
1. Identify the recurring operation and the user-specific constants (vendor, team, mailbox, label).
2. Separate constants from parameters: parameters are what changes per run.
3. Choose operations from the whitelist only: notify, email_search, email_send, email_archive, email_label, email_star, run_tool, write_file, webhook. `email_search` is read-only; `email_archive`, `email_label` and `email_star` are blocked by the read-only IMAP layer until Hassan explicitly approves mailbox writes.
4. Provide a dry-run default — first execution previews the effect, second confirms.

## Definition shape
```
{
  "name": "Payment reminder - ACME",
  "description": "...",
  "params": [{"name": "invoice", "type": "string", "required": true}],
  "steps": [{"op": "email_search", "query": "from:acme invoice {invoice}"},
            {"op": "notify", "message": "..."}]
}
```

## Quality gates
- Every step must be idempotent or explicitly marked destructive.
- No credentials, tokens, or full email bodies inside the definition.
- Confirm destructive steps with the user before enabling.
