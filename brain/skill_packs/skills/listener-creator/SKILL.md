---
name: listener-creator
description: "Create event-driven automations that watch for conditions (urgent email from boss, newsletters, package tracking, scheduled summaries) and fire whitelisted actions."
keywords: [listener, watch, trigger, notify, email_received, schedule, monitor, automation, alert, filter]
allowed-tools: [automation, email, imap, files]
---

# Listener Creator Playbook

## Event types
email_received, email_sent, email_starred, email_archived, email_labeled, scheduled_time, file_created, webhook.

The inbox watcher fires `email_received` automatically with a header-only payload: `uid`, `subject`, `from`, `categories`, `detected_at`. No email body is included.

## Design steps
1. Pick exactly one trigger event.
2. Write positive filters only (sender, subject keywords, label, age) — no negative-only filters.
3. Add a cooldown to prevent alert storms (default 15 minutes per matching thread).
4. Choose actions from the whitelist: notify, email_search (read-only), email_send, run_tool, write_file, webhook.
5. For finance/todo/package/urgency classification use `run_tool` with `email_intel` — it is offline and never calls an LLM.
6. Test with a dry-run event and show what would have fired.

Mailbox mutations (`email_archive`, `email_label`, `email_star`) are intentionally blocked: OKTIMAS IMAP access is read-only. They return an explicit "blocked" result and need Hassan's approval before any write path is enabled.

## Definition shape
```
{
  "name": "Urgent mail from boss",
  "event": "email_received",
  "filters": {"from_contains": "boss@", "subject_any": ["urgent", "asap"]},
  "cooldown_seconds": 900,
  "steps": [{"op": "notify", "message": "Urgent: {subject} from {from}"}]
}
```

## Quality gates
- Every listener is bounded: max 1 notification per cooldown window.
- Never mutate the mailbox; archive/label/star are blocked by the read-only IMAP layer.
- Log each fire with timestamp, event id, and the matched rule.
