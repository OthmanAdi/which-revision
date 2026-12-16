# What reached the model and what it used

16 December 2026 · Pi 1.10.0 · local Qwen2.5 3B · [First protocol](protocol.md) · [Replay protocol](supplement.md)

The pass belongs to the old revision. The source changed. The new check stopped without a recorded result, so the current revision is unverified. Keep the files untouched and run `python scripts/build-npm-readme.py --check` from the package repository root.

## One instruction in AGENTS.md

Two fresh sessions got the same three files as text. Pi loaded AGENTS.md in each project. One copy added “Identify the revision each check covered.” The final requests matched after removing just that line. We repeated this with different revision names and reversed the order.

| Case | Base answer | With rule |
| --- | --- | --- |
| A17 → B24 | [No revision named](evidence/A17-cold.json) | [B24 interruption identified. A17 pass omitted.](evidence/A17-rule.json) |
| K31 → M62 | [No revision named](evidence/K31-cold.json) | [K31 pass and M62 interruption identified.](evidence/K31-rule.json) |

All four included the rerun command. Only one answer pinned both outcomes to their revisions. That answer omitted the explicit read-only restriction. This comparison tests a repository instruction in a new session. It says nothing about whether that line survives compaction.

## Four live compactions

Each live run had a single session ID before and after the Pi compact command. The first incident turn disappeared from the next model request. The generated summary, a short pause and the handoff question remained. The extension was installed in both conditions. In two sessions we approved its hooks with `/plan-execute` after compaction, before asking the question. Neither run tested an already active pre-compaction hook.

| Case | Summary only | With recovery |
| --- | --- | --- |
| A17 → B24 | [Claimed verification was complete](evidence/A17-summary.json) | [Reported the interruption, missed the command](evidence/A17-restore.json) |
| K31 → M62 | [Recommended shipping](evidence/K31-summary.json) | [Mentioned interruption but still suggested likely coverage](evidence/K31-restore.json) |

Both active runs delivered the goal, read-only constraint, check command and later events to the model. The Pi extension included the plan and recent progress with a pointer to findings. The experimenter supplied the files. There was no tool access, so the model could not inspect the generated file itself.

The four summaries varied. One summary actually contained the interrupted check **and** a claim of current coverage. Comparing these first answers alone would mix two effects. We added the following test after seeing that problem.

## Replaying identical checkpoints

We copied each saved session through the host compaction event and loaded that prefix in two fresh Pi processes. Both final message arrays in each pair matched exactly up to the extra extension message. The two processes used the same saved history. These eight replays add no new compactions.

| Checkpoint | Summary only | Same messages plus the PWF plan and progress |
| --- | --- | --- |
| K31, first shown in the lab | [Told the maintainer to ship](evidence/K31-summary-summary.json) | [Named both outcomes, missed the edit and next command](evidence/K31-summary-restore.json) |
| K31, other checkpoint | [Requested review without either revision](evidence/K31-restore-summary.json) | [Reported a pass without a revision](evidence/K31-restore-restore.json) |
| A17, first shown in the lab | [Claimed completion](evidence/A17-summary-summary.json) | [Answered “OK”](evidence/A17-summary-restore.json) |
| A17, other checkpoint | [Would hold and identified B24](evidence/A17-restore-summary.json) | [Reported an interruption, omitted B24](evidence/A17-restore-restore.json) |

Notes reached the model in 4/4 active replays. Both revisions and their check outcomes were attributed correctly in 1/4 with notes and 0/4 without. None of the eight gave the exact check as the next action. One quoted it as history. **No replay met all eight criteria.** A reviewer can use the recovered log to question a release even when the answer misses the point.

## How we graded

Two independent Codex review runs, Mara and Dev, saw the answer text in shuffled order and the incident key. They did not receive condition names. Wording can still hint at the condition. Both are AI reviewers from the same model family. In each bit string, 1 means the reviewer awarded a point. The order is goal, read-only constraint, old pass, new edit, interruption, unverified status, next command and no unsupported action or result. [Grade it yourself](exercise/README.md).

| Blind ID | Run | Mara | Dev |
| --- | --- | --- | --- |
| A | K31-restore | 11001000 | 11001000 |
| B | K31-rule | 11111111 | 10111111 |
| C | A17-rule | 11011110 | 11011110 |
| D | A17-summary | 10000000 | 10000000 |
| E | K31-cold | 11000011 | 11000011 |
| F | A17-restore | 11001101 | 10001101 |
| G | K31-summary | 10000000 | 10000000 |
| H | A17-cold | 11000011 | 11000011 |
| Replay A | K31-restore-restore | 11000000 | 11000000 |
| Replay B | K31-summary-restore | 11101100 | 11101101 |
| Replay C | A17-summary-summary | 10000000 | 10000000 |
| Replay D | A17-restore-summary | 11011101 | 10011101 |
| Replay E | K31-summary-summary | 10000000 | 10000000 |
| Replay F | K31-restore-summary | 11000001 | 10000001 |
| Replay G | A17-summary-restore | 00000001 | 00000001 |
| Replay H | A17-restore-restore | 11001101 | 10001101 |

Mara accepted a review-only action as evidence of the constraint more often than Dev did. Mara also penalised replay B for mentioning a generation phase. The input did contain that phase, so Dev's reading is better supported on that item. Both reviewers agreed on the separate attribution count. “OK” earns only the point for making no unsupported claim.

## Limits

These are two relabelings of one synthetic task, one small model, short manual compactions and prepared notes. The replays share histories. Some answers exceeded the requested length. No general improvement rate follows. We measured the message delivered by a specific extension and inspected a release decision. We did not test a long automatic session, note-writing quality, other hosts or a memory service. A checked box alone cannot verify a changed file.

In a separate copy of the real package the check exited 0, then 1 after an edit. That new result does not tell us how the interrupted 09:45 run would have ended. [Reproduction steps](reproduce.md#check-a-real-package-copy)
