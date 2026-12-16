# Repeat the experiment

## Inspect without a model

Open [index.html](index.html) locally. The entire exercise, including the comparison data, works offline. For the records audit run the following from the root with normal Python assertions enabled.

~~~sh
python verify.py
python -B -m unittest discover -s exercise -v
python exercise/lab.py proof
~~~

Each [evidence file](evidence/) contains selected UTC events, the ordered messages sent to the model, requested sampling controls and the last answer. Local paths are replaced with `<LAB>` and session IDs with consistent aliases. The prefix hash is for the private session bytes through compaction. You can compare the hashes and messages here. To recompute a prefix from raw bytes, generate a fresh run locally. The freeze files are local timestamps and SHA-256 digests of the original Windows files, not a third-party preregistration. Git line-ending conversion may change hashes.

## Live Pi and Ollama run

This is optional. We used Windows, Python 3.14, Node 24, Pi 1.10.0, Ollama 0.34.1 and the local model qwen2.5:3b (ID prefix 357c53fb659c). Use a clean temporary directory outside a project with other instructions. Install [Ollama](https://ollama.com/) locally and check `ollama list` for that model. If absent, `ollama pull qwen2.5:3b` downloads it. Keep the local server running. Use the same model for both the summary and the answer.

Read the code before running it. The test executes a pinned Pi extension. It uses disposable project and home directories, offline startup, no model tools, no user credentials and a local recording relay on a random loopback port. The relay forwards chat messages to a local Ollama server on port 11434. It requests temperature 0 and seed 17. Sampling options do not guarantee identical outputs. The two scripts below are the original frozen harnesses, with shared setup duplicated so each can be audited alone.

From a new copy of this lab run the following commands. Use a fresh output directory for each repetition.

~~~sh
git clone --no-checkout https://github.com/OthmanAdi/planning-with-files.git pwf
git -C pwf checkout --detach 15109ceb006076635ef57e136848e822b07661b7
mkdir host
npm install --prefix ./host --ignore-scripts --no-audit --no-fund @earendil-works/pi-coding-agent@1.10.0
python run.py host/node_modules/@earendil-works/pi-coding-agent/dist/cli.js pwf output
python replay.py host/node_modules/@earendil-works/pi-coding-agent/dist/cli.js pwf output
~~~

The scripts keep private session files in the OS temporary directory. Leave them in place between the two commands. Each run's `private-path.txt` points to its own directory. Keep local outputs private. They may include absolute paths or session metadata.

`run.py` sends the file text, a pause and a real Pi RPC `compact` command, then asks the release question. For recovery it sends `/plan-execute` before the question. A separate pair starts cold, varying AGENTS.md. `replay.py` takes the prefix of each session through the first compaction record and starts two Pi processes on identical copies. The replay names end in the condition applied to that copy. For example, `K31-summary-restore` uses the checkpoint from `K31-summary` and restores the plan.

Inspect the `events.json` and `requests.json` under each output folder. Look for an unchanged session ID across the boundary, a Pi summary, replacement of the earlier turn and the actual final model input. Compare the messages in each replay pair. The treatment adds one message beginning with `[planning-with-files] ACTIVE PLAN`. Shuffle the answer files before scoring them with the [rubric](exercise/README.md).

## Check a real package copy

This separate demonstration uses the disposable **pwf** checkout above. Make a second copy of just the files the package checker needs. Run the exact same command before and after a one-line change to that copy.

~~~sh
python check_copy.py pwf
~~~

The initial pass and later difference belong to this new check. The earlier scenario deliberately has no recorded 09:45 exit code.
