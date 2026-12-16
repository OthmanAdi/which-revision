# Repeat the larger-model comparison

First run `python verify.py` from this directory. The offline checks cover all 16 primary 14B answers. Inspect the [paired replies](https://othmanadi.github.io/which-revision/rerun/compare.html), [blinded scores](scores.md), [changing evidence](changes-evidence) and [failed compactions](activation). The two AI graders received answer text in shuffled order and the incident key, without arm labels.

For local inference follow [the original setup](../reproduce.md) using the same Pi installation and pinned project. Use qwen2.5:14b in Ollama. The model digest and measured runtime allocation are in [model14.json](model14.json) and [fit14.json](fit14.json). From this directory use a fresh output directory for each run. Keep local outputs private. These scripts execute the pinned extension and write local temporary folders.

~~~sh
python run.py ../host/node_modules/@earendil-works/pi-coding-agent/dist/cli.js ../pwf live
python replay.py ../host/node_modules/@earendil-works/pi-coding-agent/dist/cli.js ../pwf live
python corrected.py ../host/node_modules/@earendil-works/pi-coding-agent/dist/cli.js ../pwf live
~~~

The primary drivers differ from the original in model identifier. The third script runs the [changing-evidence supplement](changes-protocol.md). It changes only the working directory in a copy of the session header before starting each pair. The original turn entries and compaction event remain unchanged. The earlier attempts using the wrong directory are excluded. Compare [both sets of grades](change-grades.csv) and the [correction](correction.md).

For the model-only diagnostics, run `python fixed.py 3b`, `python fixed.py 14b`, then `python repair.py`. The public driver reads the sanitized arrays from the first study. The recorded experiment used the corresponding private paths. The path placeholder and a different computer can affect outputs. The original request hashes refer to the unredacted input, not the public copy. The system-text intervention is [described here](repair-protocol.md).

The optional full-skill experiment exposed repetition and failed compactions. [workflow.py](workflow.py) is the original driver. It can take several minutes to time out. [bounded.py](bounded.py) uses 96 tokens for the first reply and 512 thereafter. [retry.py](retry.py) reloads a copy of an incomplete session in a directory named bounded and tries the summary again at 1,024 tokens. Pass the CLI path, pinned project, separate output directory and one case name (A17-summary, A17-restore, K31-summary or K31-restore) to each script. Run one case at a time because a rejected summary terminates that invocation. Incomplete runs are failures, never credited as handoffs. [Probe the limits](limits.py) or inspect the [recorded result](limits.json).
