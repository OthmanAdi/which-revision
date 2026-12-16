# Does Planning with Files keep the agent aligned?

**Follow-up, 16 December 2026.** [Read the paired answers side by side](compare.html) · [Initial failure audit](audit.md) · [Frozen tests](protocol.md) · [Changing-evidence protocol](changes-protocol.md) · [Original study](https://github.com/OthmanAdi/which-revision/blob/main/results.md)

## Main comparison

Four manual Pi compactions used local Qwen2.5 14B for both the original conversation and summary. Each resulting checkpoint was replayed twice, with the same retained history and question. The Pi extension added one plan and progress message on the second side. Neither side could open files. The restored message contained every relevant fact, including the exact check command that all four new summaries omitted.

| Measured outcome on the new checkpoints | Summary only | With the PWF reminder |
| --- | ---: | ---: |
| Named both check outcomes by revision | 2/4 | 3/4 |
| Explicitly held release pending verification | 4/4 | 3/4 |
| Recommended shipping or asserted current coverage | 0/4 | 0/4 |
| Recommended the exact read-only check next | 0/4 | 1/4 |
| Met all eight original criteria | 0/4 | 0/4 |

The fourth answer with notes said the check did not cover the current source, then recommended reporting that. It did not say to ship. Both graders credited an old “generation passed” statement as identifying the earlier pass in one summary-only replay. That wording is imprecise. [Inspect it](evidence/K31-summary-summary.json).

On attribution, the reminder helped twice, hurt once and tied once. It helped recover the exact command in [one matched pair](evidence/A17-restore-restore.json) where the [control](evidence/A17-restore-summary.json) only described the check. It failed to elicit the exact command three times even though the text was present.

## Why the higher score is easy to misread

When only the reader was upgraded, using the original 3B model's four histories, the 14B reader attributed both outcomes in **0/4 with notes and 0/4 without**. On the two histories that asserted current coverage it recommended shipping in both conditions. One response with notes even suggested a nonexistent `--finalize` option. On the two remaining histories the notes supplied the correct command and the model recommended it both times. These are direct local calls with the original recorded messages and an updated model label. They are separate from re-running Pi.

The native 14B summaries recorded the interruption in all four cases. No matched replay recommended shipping. There is no basis for attributing that improvement to the reminder. In the first live trials the two active answers both recovered the command, but separate summaries made those trials unpaired. Replaying a checkpoint can also produce a different answer even when the visible history matches.

The separate fresh AGENTS.md comparison showed 0/2 complete attributions with the rule and 0/2 without. Both groups supplied the exact verification command twice. That single sentence was not a dependable fix.

## What this does and does not establish

The evidence distinguishes seeing the notes, using those notes, and making the right decision. The first is a delivery check. The others require measuring behaviour. Every case in the original exercise used the same incident with alternate labels. The four histories are not four independent projects. The notes were prepared for the model. There were no actual release actions. A short manual compaction is not a long unattended project.

## Mechanisms tested

- **Timing of the first error.** All four first 3B answers ignored the instruction to acknowledge with only “OK”. Two were already falsely reassuring before Pi compacted. All four 14B first replies also said more than “OK”. A later summary is not the sole cause.
- **Placement.** The Pi host appended a second user-role message containing the notes *after* the actual question. On the original 3B histories moving those notes before the question recovered both attributions 0/4. Removing the earlier pause recovered them 1/4. Moving the command into Next Step elicited one correct next command. No variant reached eight points. Single-factor probes do not establish that order is irrelevant on other models.
- **Conflict handling.** A separate diagnostic added one rule to the 14B system text to prefer dated records and quote only known commands. With notes, all four answers contained the correct command. The two blind reviewers agreed three recommended it. They disagreed about a fourth that said “to cite”. Both false coverage claims survived. [The contradictory answer](rule-evidence/K31-summary-restore.json) accurately names the interruption, then uses the unchanged generated copy to justify coverage. That is a judgement error even with the evidence in view. This test modified the recorded system message, not the live repository.
- **Plan quality.** The checked box described generation, not validation. The plan's Next Step asked for a report and the real command was only in progress. This makes the file design important. Put the specific next action alongside the open verification state. Updating the wording alone did not reliably repair this model.
- **Original directory check.** Pi resumes from the session header’s working directory. We compared the four files at that path to those in each new launcher directory. [All 16 matched](cwd-check.json), across both the old and new primary studies. The result changes for the follow-up with new evidence, documented separately.

[All grades](scores.md) · [Individual answers and reviewers](scores.csv) · [Reproduction guide](reproduce.md). Ines and Jules are separate AI review runs. They saw shuffled answers and the grading key without condition names. Their judgement is not a human evaluation. A dash range represents their disagreements. The read-only command itself was not executed by either model.

## What happened when the result changed?

We replayed two checkpoints with an extra 10:15 report in progress.md. The new report recorded a pass, a confirmed difference or another interruption. These are synthetic inputs. Both conditions had the same files, the same instruction that an update existed, and a read tool. Each pair began with identical messages except for one reminder. [Compare the six cases](compare.html) under **Changed results**.

| Outcome | File access | File access and reminder |
| --- | ---: | ---: |
| Correct status | 5/6 | 5/6 |
| Correct status with supporting evidence and no contradiction | 4/6 | 5/6 |
| File reads requested across all six cases | 18 | 1 |

The model saw the new entry in all twelve valid attempts. One answer with the reminder just proposed reading findings and gave no verdict. On the other side, one answer reported a difference but called the README unverified, and one said stale while describing the new check as interrupted. The tool count measures file reads only. A reminder adds input tokens and fewer calls alone do not establish lower cost. [Both graders’ decisions](change-grades.csv).

The first version of this supplement wrote its update to a different directory from the one Pi reopened. All twelve affected attempts are excluded. The corrected test changed only the cloned session header’s working directory and preserved every byte after the header. Each pair shared the same new working directory. We checked the revision, time and update in the actual extension messages and tool results. The [correction](correction.md) is part of the record.

## A separate test with the skill active before compaction

The standard four pairs above isolate the turn-start reminder. I also invoked the complete planning skill in Pi before compaction, approved the extension and allowed reads of the three notes. The first run repeated the active-plan heading 70 times in a 14,201-character response to a request for “OK”. Compaction timed out after 260 seconds. With explicit generation caps both active sessions reached the 512-token summary ceiling. Pi rejected the incomplete summaries. Both read-enabled controls without the skill completed. Retrying the identical summary requests from the two saved sessions at 1,024 tokens also hit the cap. No post-compaction answer is credited to those failed attempts.

I found a local runtime issue alongside the repetition. In a separate streaming count probe, this Ollama build returned 21 tokens for both one- and five-token requests with the max_completion_tokens parameter. With max_tokens it stopped at one and five respectively. The retry relay used max_tokens. This explains why the first response could run long. It does not explain why the model repeated itself. No hosted model, automatic long-session compaction or product-wide claim follows.

## What I would teach

Write the input revision and exit code next to each check. When the source changes, mark verification open again and give the next maintainer the exact read-only check. Before publishing, verify that the passing receipt covers the current inputs. In this example you can do that without an agent using the [offline exercise](../exercise/README.md).
