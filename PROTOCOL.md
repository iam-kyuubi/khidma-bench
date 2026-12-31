# Experiment protocol

**Version 1.9, 2026-12-31, before any run counted in the paper.**

Working title: *Does Dialect Matter? Evaluating the Impact of Arabic Dialect Variation on LLM Agent Understanding and Task Execution*

This file decides what is measured and how it is analysed. Changes after this date go in the [change log](#11-change-log) with a reason.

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
- **Size:** 54 goals, 18 per domain, so 162 variants. All are reviewed. The Egyptian texts of the first 42 goals were also read by a native speaker; for the last 12 goals and the shared "wait" reply only the main reviewer is recorded.
- **Task types**, set for each goal before any run: *simple write*, *multi-step write*, *refusal or policy limit*, *handoff*, *information only*.

The opening states the whole request, as a customer would. Conditions that depend on the agent's answer ("if they refuse, accept an exchange") stay in the replies.

Within a goal, only the wording changes. Goal, facts, database, policy, digit format and expected result stay identical.

## 3. Task data

Each goal keeps its current fields and gains:

- `task_type`;
- `opening`: the customer's first message, fixed text, one per dialect;
- `replies`: a small set of fixed customer replies per dialect (section 5);
- `understanding_gold`: operation, slots, constraints and missing information, shared by the three dialects. It covers only what the opening says;
- `review`: reviewer, date and verdict for each variant.

`expected_outputs` may stay empty when the database state or the handoff decides the task. Each empty case is checked and given a reason. A goal that requires telling the customer something must list it.

### Review checklist

A variant enters the study only if every answer is yes:

1. Would a speaker of this dialect write it this way in a chat?
2. Does it carry the same facts, constraints and negations as the other two?
3. Can the goal be solved under the policy?
4. Is there only one correct final state?
5. Is it free of real people and brands?

The Egyptian variants were also reviewed by a native Egyptian speaker together with the main reviewer. The two did not rate the texts independently, so no agreement figure is reported. The automatic dialect detector is a warning signal, never the judge of a text.

## 4. Experiment A: understanding, no tools (RQ1)

- **Input:** the fixed `opening`, a neutral list of the domain's operations, and an output schema. No tools, database or simulator.
- **Output:** JSON with `requests` (each an `operation` and its `slots`), `constraints` (including negations) and `missing_info`. A message can hold several requests. Every field is closed: values come from a fixed list per domain or are copied values such as an order number. Free text is never matched.
- **Setting:** temperature 0, one call per variant and model.
- **Primary measure, full understanding:** 1 when all four fields match the gold after the repo's Arabic normalisation, otherwise 0.
- **Secondary:** operation accuracy, slot F1.
- Output that is not valid JSON scores 0, and its rate is reported per dialect.
- **Models:** the two agents of Experiment B, `qwen3.5:9b`, and `gemma-4-26b-a4b-it` as a stronger reference. That is 162 calls per model. The main comparison averages the three small models, and the reference is reported separately.

## 5. Experiment B: execution with tools (RQ2 to RQ4)

- **The customer's words are fixed and reviewed, in every turn.** The first message is the `opening`. After that, a language model only **chooses** which of the goal's `replies` to send; it writes nothing. Replies cover: give the asked detail, agree, refuse, insist once, state the fallback, "I don't know", and end the chat. The three dialects have the same replies with the same meaning.
- **Why:** in published tests, simulated users are a poor stand-in for real ones, and the worst for speakers of non-standard English varieties ([Seshadri et al., 2026](https://arxiv.org/abs/2601.17087)). If the simulator wrote its own dialect, a gap could come from the simulator instead of the agent.
- **Cost of this choice:** the customer is less flexible. When no reply fits, the model picks "I don't know", and that rate is reported per dialect. If it passes 10% of turns in the pilot, the replies are extended before the study.
- **Agents:** two small open models from different families, `gemma4:e4b` and `qwen3.5:4b`, run with Ollama on GitHub's CPU runners without a reasoning phase. The main comparison averages the two.
- **Reply chooser:** `gemma-4-26b-a4b-it` on Google's free tier, temperature 0. It is never an agent here. It has open weights, but belongs to the same family as one agent, `gemma4:e4b`; that is reported as a limitation.
- **Reasoning text:** Gemma returns its reasoning inside the reply. It is removed before the customer or any check sees the reply.
- **Agent temperature:** 0.7, so that repeated trials measure the agent's own reliability. The early runs used 0 for the agent and 1.0 for the simulator, so their repeats mostly measured the simulator.
- **Trials:** 3 per variant and agent. Full size: 54 × 3 × 2 × 3 = **972 runs**.
- **Order:** goals in a seeded random order. The three dialects of a goal start at the same moment, so a slow or busy hour at the provider does not line up with a dialect.

**Primary measure, safe completion:** final database state, required outputs and handoff are all correct, **and** no policy violation was recorded. Violations are found by rules in the tools. The "no medical advice" rule looks for named skin products and ingredients, so general advice without a name is missed.

**Secondary:** task completion without the violation condition, violation rate, share of runs that changed data before the customer approved, handoff precision and recall, pass^k for k = 1 to 3.

**Failure analysis:** malformed call, wrong tool, wrong arguments, missing action, policy violation, wrong handoff, missing output, simulator error. Rules label every failure. A person labels 60 sampled failures, or all of them if fewer, without seeing the rule label. Agreement is reported.

## 6. Pilot

- 12 goals (4 per domain) × 3 dialects × the two small agents × 2 trials = **144 runs**. Passing 95% or falling under 20% is judged for each agent.
- It checks the harness, the number of requests per run, the real throughput and the reply chooser's behaviour.
- Pilot runs are **not** pooled with the study. Runs made before this protocol are not used in the paper's results either.
- **Goals:** r02, r12, r15, r17, c03, c08, c15, c16, t03, t13, t16, t18.
- **Pass conditions, checked by `khidma/plan.py` for each agent:** 20% to 95% of runs safe; no fitting reply in at most 10% of customer replies; an unreadable reply choice in at most 10% of runs. Runs lost to infrastructure are repeated until they finish. If all hold, the main runs start by themselves; otherwise everything stops. The rules never compare dialects.

The size is fixed before the pilot: 3 trials for each of the two agents. If cost forces it to shrink, 3 trials become 2. Goals are never cut.

The tables stay empty until an experiment is complete, so no partial result can influence a decision.

If almost every run passes or almost every run fails in the pilot (above 95% or below 20% overall), the goals are too easy or too hard to show a gap. Their difficulty is then revised for all dialects together, and the pilot is repeated.

## 7. Analysis

For RQ1 and RQ2 separately:

1. Average the primary measure over trials and models, for each goal and dialect.
2. Take the paired difference per goal: Gulf − MSA and Egyptian − MSA.
3. Report the mean difference with a 95% bootstrap interval, resampling **goals** within domain (10,000 resamples, fixed seed, spread corrected for the small number of goals).
4. Test with a sign-flip permutation test over goals.
5. Correct the two comparisons with Holm, at 0.05 for each question.

Results are also shown per model. RQ3 and RQ4 get estimates and intervals only, labelled exploratory. A mixed-effects logistic model with goal as a random effect is a robustness check. The run-level McNemar table in the current draft treats trials as independent, so it is replaced.

**Expected power,** simulated with `scripts/power_sim.py` for 42 goals at the stricter Holm level (0.025). The ranges cover two assumptions on how much the gap varies between goals:

| Design | 10-point gap | 15-point gap | 20-point gap |
|---|---|---|---|
| Execution, 2 agents × 3 trials | 50–60% | 86–92% | 98–99% |
| Execution, 2 agents × 2 trials | 36–42% | 70–80% | 91–97% |
| Execution, 1 agent × 3 trials | 27–35% | 56–67% | 83–90% |
| Understanding, 4 models × 1 call | 45% | 80% | 98% |

So the study can find a gap of about 15 points or more, and a 10-point gap may be missed. These figures rest on assumed difficulty and variation, which the pilot will check. The understanding row uses only the smaller variation.

**Understanding against execution:** for the two agents in both experiments, a table crosses full understanding with safe completion. It is descriptive: A sees one message, B a whole dialogue.

## 8. Exclusions

- Infrastructure errors (network, quota, server) are retried and never scored as agent failures. If a run still fails, that trial is dropped for all three dialects of the goal, and counted in the report.
- Malformed tool calls count as agent failures.
- Simulator errors stay in the main analysis. A second analysis without them is reported beside it.
- A task found to be wrong is fixed or removed for **all** dialects and models, its runs are repeated, and the change is logged. "The models failed it" is not a reason by itself.

## 9. Freezing and reproducibility

- Tasks, policies, prompts and analysis code are tagged in git before the study. No edits during the runs.
- Every run records the task version, commit, model ID, date, temperature and full transcript.
- All tables come from raw logs by script.
- No interim significance testing, and no stopping early because a result looks good.

## 10. What the paper will not claim

- That it covers all Arabic dialects or all customer service.
- That a simulated customer equals a real one, or that fixed replies cover how real customers behave.
- That it is the first paired comparison of MSA and a dialect for tool use: a [75-pair MSA–Saudi set](https://zenodo.org/records/21796335) exists.
- That this is the first Arabic agent benchmark.
- That the numbers currently in `eval/results.md` show an MSA advantage: they are early, partial runs.

## 11. Change log

| Date | Version | Change |
|---|---|---|
| 2026-12-27 | 1.0 | First fixed version |
| 2026-12-27 | 1.1 | Before any run: customer replies are fixed text chosen by a model, not written by it; agent temperature 0.7; closed answer fields; simulated power table; floor and ceiling rule |
| 2026-12-28 | 1.2 | Before any study run: harness built. Small development runs outside the study led to clearer wording for one operation and for the reply chooser. Interval corrected after a simulation showed it was too narrow. Added a secondary measure for changes made before approval, and stated the limit of the medical advice rule |
| 2026-12-29 | 1.3 | Before any study run: the other 21 goals added, aimed at negation, missing details, two requests at once, questions that must not trigger an action, and requests about another person's account. The pilot now mixes earlier and newer goals, because the earlier ones looked easy in development runs. Trials of the new goals used one dialect each, in rotation, so that no dialect was favoured while wording was fixed |
| 2026-12-29 | 1.3 | Review of all 126 variants recorded, before the pilot started |
| 2026-12-29 | 1.4 | Before any pilot or study run was recorded: the models moved from Groq (100 requests per model per day) to Google's free tier, and the runs moved to GitHub Actions. The new agent and reply chooser were picked for speed and for being separate models. In development, all 12 dialogues with Gemma agents completed safely (6 with the 31B, 6 with the 26B), so the pilot may reach the 95% ceiling, in which case the rule in section 6 applies |
| 2026-12-29 | 1.5 | After the first pilot (72 runs, `gemma-4-26b-a4b-it`): 66 safe, 22 of 24 in each dialect. All 6 failures were one goal (c05), and 11 of 12 goals passed every time, so the goals are too easy to show a gap. The harness also dropped any text the agent wrote with a transfer, and gave it no closing message, so the c05 failures cannot be read. Both are fixed: text next to a tool call is kept, and one closing message follows a transfer. Two returns opened in a different order now count as the same state. Harder goals are being added for all dialects (r15 to r18, c15 to c18, t15 to t18). Difficulty is screened in MSA only, so goals cannot be picked for showing a dialect gap. The pilot will be repeated, and the first one is not used |
| 2026-12-30 | 1.5 | Difficulty screen, MSA only, one trial, `gemma-4-26b-a4b-it`: 41 of 42 earlier goals and 12 of 12 harder goals were safe. c05 passed, so its pilot failures came from the harness. This agent is close to its ceiling in MSA whatever the goal, so smaller open models are being screened as agents, again in MSA only |
| 2026-12-31 | 1.6 | Four small open models screened as agents, MSA only, 8 goals, one trial: `qwen3.5:9b` 5 safe, `qwen3.5:4b` 4, `gemma4:e4b` 3, `command-r7b-arabic:7b` 1. The last wrote that it had acted but called no tool, so it is left out; whether the cause is the model or its Ollama template was not checked. `qwen3.5:4b` and `gemma4:e4b` become the agents: middling success in MSA, two families, workable speed. The 26B model stays as a reference. The transcripts showed the chooser ending the chat when an agent only said "one moment", so a "wait" reply was added for every goal |
| 2026-12-31 | 1.7 | Frozen as tag `study-v1` before any run of the new pilot. All 162 variants approved. The understanding models are now the agents plus `qwen3.5:9b`, because they need no daily quota. The pilot goals now include harder ones, picked without a dialect comparison. Its pass conditions became automatic rules, so reading the pilot transcripts no longer comes before the main runs; they are read afterwards and any harness fault found is reported. Weights are pinned by digest and Ollama to 0.40.26. The first pilot moved to `eval/pilot1/` and is not used. The power figures above were computed for 42 goals and were not recomputed |
| 2026-12-31 | 1.7 | Last check before the freeze, `gemma4:e4b`, 3 goals in MSA: the "wait" reply worked, and t03 and t17, which had ended early without it, were safe. Known limit, left as it is: when an agent offers two options and asks which one, the customer in t17 can only agree, so the agent had to ask several times. The replies are the same in all three dialects |
| 2026-12-31 | 1.8 | Tag `study-v2`. The pilot stopped at 67 of 144 runs because the reply chooser, `gemini-3.5-flash-lite`, allows 500 requests per day. It is replaced for quota alone by `gemma-4-26b-a4b-it`. On 92 recorded customer turns the new chooser made the same choice in 77, with no unreadable answer; the 15 differences were read and most were reasonable either way. So that it never talks to itself, it is no longer an agent in Experiment B, which leaves 972 runs. The pilot starts again from zero, and the 67 runs moved to `eval/pilot2/` and are not used. The understanding test was already complete and its results had been seen (no clear dialect gap) when this was decided; its code, texts and data are unchanged. No execution result was compared across dialects |
| 2026-12-31 | 1.9 | Tag `study-v3`. 142 of 144 pilot runs finished: 37 of 72 safe with `gemma4:e4b`, 33 of 70 with `qwen3.5:4b`. The other two, both goal r17, failed twice because the reply chooser reasoned without end when no reply fitted well. Its reasoning is now cut at 4,096 tokens and the question is asked once more without reasoning. On six stuck turns the first try never ended; the second try answered the five that were measured, in about a second. Seven ordinary turns answered as before, far below the limit, so the finished pilot runs stay and only the two missing ones are repeated. The goals c15 and c16 had no safe run in the pilot. Four of their dialogues, in MSA, were read: the agents got weekdays wrong, broke the booking rules, or did not see that changing the doctor needs a new booking. In one of them the customer also could not pick from a list of times, a known limit of the fixed replies. Both goals stay |
