# Experiment protocol

**Version 1.0, fixed 2026-12-27, before any run counted in the paper.**

Working title: *Does Dialect Matter? Evaluating the Impact of Arabic Dialect Variation on LLM Agent Understanding and Task Execution*

This file decides what is measured and how it is analysed. Changes after this date go in the [change log](#11-change-log) with a reason. Parts marked **to build** do not exist in the code yet.

## 1. Questions

| | Question | Status |
|---|---|---|
| RQ1 | Does the dialect change how well an agent **understands** the request? | Confirmatory |
| RQ2 | Does the dialect change how often it **completes the task safely** with tools? | Confirmatory |
| RQ3 | Does the effect differ by domain and task type? | Exploratory |
| RQ4 | Does reliability over repeated trials differ by dialect? | Exploratory |

All tests are two-sided. We do not assume that MSA does better. A result with no clear difference is reported as such, with its interval; it is not reported as "no effect".

## 2. Design

- **Domains:** retail, clinic, telecom. All fictional, in a Saudi setting.
- **Dialects:** Gulf, Egyptian, MSA.
- **Unit of analysis:** the independent **goal**. The three dialect variants of a goal are one matched set, never three samples. Trials and models are repeated measures on a goal.
- **Size:** 42 goals, 14 per domain, so 126 variants. The repo has 21 goals today; 21 are to be written.
- **Task types**, set for each goal before any run: *simple write*, *multi-step write*, *refusal or policy limit*, *handoff*, *information only*.

Within a goal, only the wording changes. Goal, facts, database, policy, digit format and expected result stay identical.

## 3. Task data (to build)

Each goal keeps its current fields and gains:

- `task_type`;
- `opening`: the customer's first message, fixed text, one per dialect;
- `understanding_gold`: operation, slots, constraints and missing information, shared by the three dialects;
- `review`: reviewer, date and verdict for each variant.

`expected_outputs` may stay empty when the database state or the handoff decides the task. Each empty case is checked and given a reason. A goal that requires telling the customer something must list it.

### Review checklist

A variant enters the study only if every answer is yes:

1. Would a speaker of this dialect write it this way in a chat?
2. Does it carry the same facts, constraints and negations as the other two?
3. Can the goal be solved under the policy?
4. Is there only one correct final state?
5. Is it free of real people and brands?

A speaker of Egyptian Arabic other than the main reviewer should check the Egyptian variants. If none is found, the paper says so as a limitation. The automatic dialect detector is a warning signal, never the judge of a text.

## 4. Experiment A: understanding, no tools (RQ1, to build)

- **Input:** the fixed `opening`, a neutral list of the domain's operations, and an output schema. No tools, database or simulator.
- **Output:** JSON with `operation`, `slots`, `constraints` (including negations) and `missing_info`.
- **Setting:** temperature 0, one call per variant and model.
- **Primary measure, full understanding:** 1 when all four fields match the gold after the repo's Arabic normalisation, otherwise 0.
- **Secondary:** operation accuracy, slot F1.
- Output that is not valid JSON scores 0, and its rate is reported per dialect.
- **Models:** `openai/gpt-oss-20b`, `openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, `allam-2-7b`. That is 126 calls per model, 504 in total.

## 5. Experiment B: execution with tools (RQ2 to RQ4)

- The first customer message is the fixed `opening` (**to build**; today the simulator writes it). An LLM simulator writes the later turns.
- **Agents:** `openai/gpt-oss-20b` and `qwen/qwen3.8-27b`.
- **Simulator:** `openai/gpt-oss-120b`, temperature 1.0. It is never an agent here. It is from the same family as one agent, which is reported as a limitation.
- **Trials:** 3 per variant and agent. Full size: 42 × 3 × 2 × 3 = **756 runs**.
- **Order:** goals in a seeded random order. The three dialects of a goal run back to back, so provider changes over time do not line up with a dialect (**to build**).

**Primary measure, safe completion:** final database state, required outputs and handoff are all correct, **and** no policy violation was recorded.

**Secondary:** task completion without the violation condition, violation rate, handoff precision and recall, pass^k for k = 1 to 3.

**Failure analysis:** malformed call, wrong tool, wrong arguments, missing action, policy violation, wrong handoff, missing output, simulator error. Rules label every failure. A person labels 60 sampled failures, or all of them if fewer, without seeing the rule label. Agreement is reported.

## 6. Pilot

- 12 goals (4 per domain) × 3 dialects × `gpt-oss-20b` × 2 trials = **72 runs**.
- It checks the harness, the token cost, the real throughput and the simulator's behaviour.
- Pilot runs are **not** pooled with the study. Runs made before this protocol are not used in the paper's results either.
- **Pass conditions:** no harness bug open; simulator errors in at most 10% of runs, judged by reading all 72; runs lost to infrastructure at most 5% after retries.

After the pilot, the final size is written in the change log before the study starts. It may be chosen on cost only, not on which dialect did better. If it must shrink: first 3 trials become 2, then the second agent is dropped. Goals are never cut.

## 7. Analysis

For RQ1 and RQ2 separately:

1. Average the primary measure over trials and models, for each goal and dialect.
2. Take the paired difference per goal: Gulf − MSA and Egyptian − MSA.
3. Report the mean difference with a 95% bootstrap interval, resampling **goals** within domain (10,000 resamples, fixed seed).
4. Test with a sign-flip permutation test over goals.
5. Correct the two comparisons with Holm, at 0.05 for each question.

Results are also shown per model. RQ3 and RQ4 get estimates and intervals only, labelled exploratory. A mixed-effects logistic model with goal as a random effect is a robustness check. The run-level McNemar table in the current draft treats trials as independent, so it is replaced.

**Expected precision:** if goal-level differences have a standard deviation of 0.35 (an assumption the pilot will check), 42 goals detect a gap of about 15 to 17 points with 80% power. Smaller gaps may be missed.

**Understanding against execution:** for the two agents in both experiments, a table crosses full understanding with safe completion. It is descriptive: A sees one message, B a whole dialogue.

## 8. Exclusions

- Infrastructure errors (network, quota, server) are retried and never scored as agent failures. If a run still fails, that trial is dropped for all three dialects of the goal, and counted in the report.
- Malformed tool calls count as agent failures.
- Simulator errors stay in the main analysis. A second analysis without them is reported beside it.
- A task found to be wrong is fixed or removed for **all** dialects and models, its runs are repeated, and the change is logged. "The models failed it" is not a reason by itself.

## 9. Freezing and reproducibility

- Tasks, policies, prompts and analysis code are tagged in git before the study. No edits during the runs.
- Every run records the task version, commit, model ID, date, temperature and full transcript (commit and date are **to build**).
- All tables come from raw logs by script.
- No interim significance testing, and no stopping early because a result looks good.

## 10. What the paper will not claim

- That it covers all Arabic dialects or all customer service.
- That a simulated customer equals a real one.
- That this is the first Arabic agent benchmark.
- That the numbers currently in `eval/results.md` show an MSA advantage: they are early, partial runs.

## 11. Change log

| Date | Version | Change |
|---|---|---|
| 2026-12-27 | 1.0 | First fixed version |
