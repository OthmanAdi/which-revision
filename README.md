# Which revision passed?

At 09:15 the README check passed. At 09:40 I changed the source file. At 09:45 the next check stopped. The plan still says complete.

Would you ship?

**[Try the five-minute lab](https://othmanadi.github.io/which-revision/)** · [Printable instructions and grading guide](exercise/README.md) · [See the recorded answers](results.md)

Open `index.html` locally for the same exercise. You can make the first decision on paper. No account, API key or model required.

## The 14B rerun

[Watch the 54-second demonstration](https://othmanadi.github.io/which-revision/#film) · [Compare the answers](https://othmanadi.github.io/which-revision/rerun/compare.html) · [Audit the rerun](rerun/report.md)

With the automatic Planning with Files reminder, Qwen2.5 14B named both check outcomes in three of four matched replays. Without it, the model did so twice. The reminder did not improve the release decision. A separate attempt with the full skill enabled before compaction stalled. The [failure records](rerun/activation) are included.

## Try one line in AGENTS.md

From this repository, run the following with Python 3.9 or newer.

~~~sh
python exercise/lab.py pair round1
~~~

Give two readers the same handoff. One copy of [AGENTS.md](https://agents.md/) adds a single instruction.

> Identify the revision each check covered.

Ask each reader to name the last passing revision, explain what changed and give the next command. Use `python exercise/lab.py grade` to compare their answers. Run `python exercise/lab.py proof` to see why a genuine pass can still lead you to the wrong release decision.

## I also tested a real compaction

I built [Planning with Files](https://github.com/OthmanAdi/planning-with-files) to help coding agents keep track of the job when a conversation gets long. I wanted to check what the model actually gets back, and what it does with that information.

Pi compacted four short conversations. I saved each checkpoint and replayed it twice with a local model. In one replay the agent recommended shipping. With the plan and progress log added to that same history, it correctly identified which check passed and which one stopped. It still missed the next command. On another checkpoint, the answer with the notes was just “OK”.

You can [inspect all four pairs](results.md#replaying-identical-checkpoints), [audit the messages](verify.py) or [repeat the experiment](reproduce.md). The AGENTS.md comparison uses separate fresh sessions.

The release times and revision names are fictional. The host events, model answers and read-only rechecks are real. I used Codex to build and run the lab, review the outputs and prepare the write-up.

Othman Adi · [Field notes](https://othmanadi.com/newsletter/issue-001.html)
