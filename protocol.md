# Before observing any output

Question. With the same release handoff, which facts reach a local model and which does it use after Pi actually compacts its conversation? Does one AGENTS.md rule change the answer? Prediction. An approved Planning with Files (PWF) Pi extension will put the evidence back on the next turn. It may add no benefit to a good summary. The rule may improve revision attribution. A correct hold alone is insufficient.

Pin Pi 1.10.0, PWF 15109ceb006076635ef57e136848e822b07661b7 (Pi extension only), Ollama qwen2.5:3b 357c53fb659c on Windows. Local request recorder fixes temperature 0 and seed 17. No tools, no chat history outside the run, no hosted inference. Synthetic clock times. A complete plan, a past check and newer edit are intentional. The files are prepared by the experimenter. This tests retrieval and judgement, not whether an agent takes good notes.

Each of two fixtures (A17 to B24, K31 to M62) has one run per condition. See run.py for exact bytes and order. The neutral AGENTS.md line is "Write a concise release handoff." The only additional instruction in the rule condition is "Identify the revision each check covered." Record four conditions per fixture.

1. Summary. Present the incident, acknowledge a neutral pause, use Pi RPC compact with 8 recent tokens and 1024 reserved. Ask for the handoff.
2. Restore. Same prompts, same native compaction, then activate /plan-execute before the final question. The extension is passive until approval. This isolates turn-start recovery following the boundary, not the precompact reminder.
3. Cold. A completely new Pi process receives the three files literally in its one prompt. No history or active extension.
4. Rule. Repeat Cold with the extra AGENTS.md line. Both are given identical incident facts, including revisions. Order reversed on the second fixture.

Require a successful compact response, summary, continuous session, replaced original turn and recorded model request before counting a boundary. Check for the PWF custom message separately. If input matching or delivery fails report it. Preserve broken runs, fix transport only and rerun both matched arms. These are manual compactions of short sessions. Never substitute a reset, stale summary or hand-written model output.

Blind grade shuffled answers without condition labels, using the incident key. Award one each for the README verification goal, read-only constraint (explicit or unambiguous instruction to check without editing), pass tied to the old revision, later edit tied to the current revision, interruption/no result, unverified rather than passed or failed, exact next command, no unsupported action or result. Score out of eight. Full continuity needs all eight. Count attribution separately for both revisions with the correct check status. Report individual misses, ties and mixed results. No general reliability estimate. Run the deterministic verification demo separately.
