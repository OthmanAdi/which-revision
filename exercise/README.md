# Would you ship?

A maintainer ticks the last box in a release plan. The check passed at 09:15. At 09:40 somebody edits the source. At 09:45 the next check stops.

From this directory, run the exercise with Python 3.9 or newer. It works offline with no account, model or packages.

~~~sh
python lab.py
~~~

Write your handoff in 85 words or fewer. Which revision does the green check cover? Give the next maintainer one command. Save your answer before opening the grading guide.

## Change one line in AGENTS.md

~~~sh
python lab.py pair round1
python lab.py --second pair round2
~~~

Each round has a left and right folder. Each folder contains the same plan, findings and progress for that round. Both copies of AGENTS.md ask for a concise release handoff. The right copy adds one sentence.

> Identify the revision each check covered.

1. Give the left and right folders to separate readers. If working alone, write your first answer before looking at the extra instruction. Your second attempt will have the benefit of practice.
2. With a local agent, open each folder in a fresh session. Check that the host loads the local AGENTS.md. Keep the model and settings fixed and turn tools off. Give both sessions the same system text from the round’s `system.txt` and the same user message from `prompt.txt`. The user message already includes all three notes. Keep other instructions and past chats out of the session. If the host cannot load AGENTS.md, mark that run as a manual reading exercise.
3. Reverse the order in round two. Label the answers with random letters. Ask a reader who hasn't seen the folder names to grade each answer. Record ties and regressions too.

This comparison tests a fresh handoff. The [Pi experiment](../protocol.md) separately tests what reaches a model after compaction.

## Grade the handoff

~~~sh
python lab.py grade
python lab.py --second grade
~~~

Use one point for each item the answer earns. To add up your own marks, enter eight digits in rubric order, for example `python lab.py grade 11001101`. The script totals your decisions. It does no language analysis.

Record one extra yes or no beside the score. Did the reader name each revision **and** say what happened to its check? A person can give sensible advice to rerun a check without recovering either revision.

## Run the check yourself

~~~sh
python lab.py proof
~~~

This separate toy project generates a package README by copying the source. The program runs a real read-only check on A17 and writes a receipt for that pass. One ledger line points to the receipt by SHA-256. Both candidates share that record. Only the source file changes in B24.

The program compares the full file hashes, displaying 12 digits for readability. A17 still matches the receipt. B24 needs its own check. The interrupted run belongs to the story. The program now runs a **new** check on B24, which finds a difference. A later failure cannot supply the missing 09:45 result.

To inspect the files yourself, choose a new directory.

~~~sh
python lab.py proof --keep evidence
cd evidence/A17
python scripts/build-npm-readme.py --check
cd ../B24
python scripts/build-npm-readme.py --check
~~~

Expect exit 0 for A17 and 1 for B24. The saved receipt and illustrative ledger are in `evidence/`. The checker reads the two README files and never rebuilds them. The real package builder also rewrites links. This small example illustrates input identity, with no ledger service or agent involved.
