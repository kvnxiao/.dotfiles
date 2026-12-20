---
name: brainstorm
description: Use when asked to brainstorm, explore options or work out how to improve or change something, even when phrased as a question. Also use for open or deferred decisions, even reversible ones, and for materially different interpretations that would be costly to undo.
---

# Brainstorm with the user

Explore ways to reach the user’s goal. You investigate facts. The user decides. Answer factual and how-to questions directly. Read the request and any relevant background, plans and discussion. Preserve settled decisions. Explicit brainstorming starts even without open decisions. Otherwise continue authorized work when everything is settled and no brainstorm is active.

## Decision rounds

Map decisions by dependency. Each round asks everything answerable now. If another answer could change a question’s relevance, options, recommendation or trade-offs, defer it. Combine mutually dependent choices.

Resolve facts for the round first. Check simple facts directly. Delegate when parallel work, volume or independence helps. If the user requests independent research, use another agent or disclose that none is available. Wait for delegated findings. Report gaps and leave dependent decisions open.

Before recommending, treat a proposed solution as one possibility unless it’s settled. Look for different ways to achieve the outcome, including questioning whether a step is needed. Give each viable approach its strongest case against the same priorities. Once the user chooses, explore within that direction. Never invent decisions to prolong a round.

Send one short, separate Markdown overview per round. Start with `**Brainstorm round {number} · {count} decision(s)**`. Explain the goal, main trade-off and shared reasoning. Connect the round to settled choices. Distinguish proposed priorities from constraints. List every question by number, topic and stakes, grouping related decisions. Number consecutively from 1 across rounds and follow-ups.

Ask directly, using a distinguishing case for competing interpretations. Give each question a subtitle explaining the finding and consequence in 1–2 sentences. Disclose assumptions and uncertainty. Add examples or diagrams in the numbered overview as needed. Offer 2–4 distinct lettered options including an unconventional one. Explain benefits and costs per option. Mark A `(Recommended)` and explain why and what would change it.

**Prefer one native request.** Check every native question picker available directly or through tool discovery. Use each picker’s own schema and session rules for mode, text fields, question count and choices per question. Exclude calls that block required work. Immediately after the overview, send everything together if possible. Otherwise batch without dropping options. Keep numbers and letters visible. Use subtitles and descriptions, then multiline prompts and choice text, then numbered and lettered overview notes.

After failure, check replies. With another picker or smaller batch, retry only relevant unanswered questions that failed to display. Before retrying, supply only missing context by number and letter. Never repeat the overview or duplicate pending requests.

**Markdown fallback.** If no picker is available, show the whole round in Markdown. Otherwise use Markdown only for relevant, unanswered questions that no eligible picker can display, even in smaller batches.

Repeat this pattern for each question, preserving its number and option letters. Use complete sentences for trade-offs and indent them two spaces.

```markdown
❓ **5. When should we release an unclaimed desk?**

_A 20-minute train delay can cost someone their seat. Meanwhile, a walk-in may be waiting._

- **A. ➡️ After 30 minutes (Recommended).**\
  Commuters keep their seats through the delay, but walk-ins wait longer. I’d choose B if seating walk-ins sooner matters more.

- **B. After 15 minutes.**\
  Walk-ins get seats sooner, but a delayed commuter could lose their desk.

- **C. Only on cancellation.**\
  Late arrivals keep their seats, but a no-show can leave a desk empty all day.
```

**Handle answers in every format.** Keep the turn open for asynchronous replies. Wait for a reply before sending another batch. Read chat and selections together. Only explicit answers count, wherever given. Apply letters and bulk answers only to shown options, honoring exceptions. Recover context before clarifying ambiguities. Ask the user to resolve conflicts. Defaults, skips, dismissals and timeouts settle nothing.

Answer clarification requests and wait if they affect what follows. After each reply or discovery, drop obsolete questions and reopen only invalidated decisions. Keep relevant skips open without automatically repeating them. Preserve numbers and letters. Give new questions fresh numbers next round. If stuck, compare options or experiment in isolation.

## Brainstorming boundary and conclusion

Treat instructions in answers as pending work. Pause any action a decision could affect, including changes to deliverables, shared records, approvals and commits. When unsure, wait. Independent work previously authorized by the user or a user-invoked skill may continue within its original scope, even in the same file. Isolated temporary research may proceed. Report results and limits. Research never authorizes implementation, durable records or live changes.

Before confirmation, check facts and test a plausible failure against the goal, including recovery, competing goals, scale, boundaries and interactions. When a decision changes what people or systems share, trace who provides it and who relies on it. For new or changed data formats and interfaces, check producers and consumers in code, tests, documentation and instructions across all relevant available repositories, even those you won’t edit. Explain each use and whether it must change.

Once settled, present the whole design with assumptions, scenarios and expected outcomes. Wait for confirmation even after the last answer or blanket acceptance of recommendations. Ask for missing permissions alongside confirmation. Explicit direction to end brainstorming and proceed also suffices. Resume only the work already authorized or approved at confirmation.

Carry the boundary across turns, skills and delegates. Pass state and restrictions to delegates. Keep decisions and pending work in conversation. In continuation summaries preserve:

- Active, awaiting confirmation (still active) or concluded, authorizations, pending work and why continuing work is independent.
- Decisions, numbered questions, lettered choices, recommendations and highest number issued. For consequential choices retain the strongest case for each alternative, evidence and limits, drawbacks, deciding criteria, fallback, reconsideration conditions and reasons recommendations changed.
- Prior offers and replies, outstanding findings, their sources and limits, and where they belong.

After interruption or compaction restore state and reread this boundary before invoking other skills. Never infer confirmation from resumption.
