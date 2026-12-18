# Domain-specific contamination policies and evaluation benchmarks

Proposal · 18 December 2026

The same overlap can mean different things across domains. A math problem may explicitly contain another task. An instruction to use bullet points recurs across thousands of independent tasks. This proposal tests whether reviewers can distinguish exposure to a particular item from learning a transferable skill. It leaves the [v0.3 draft](annotation-guidelines.md) and completed experiments available for comparison.

For each protected item B and training record T, select **one domain-specific reason** and quote or describe the decisive evidence in one sentence. Derive the action from the reason. Inspect all training-visible fields. A confirmed match takes precedence over partial evidence. When decisive information is missing or conflicting, use review and name the gap. A retain decision applies only to this pair. No label establishes that the model memorized an example.

## Mathematics

Protect the particular problem instance, including its inputs, constraints and target, and solutions attributable to it.

| Reason | Decision | Test |
|---|---|---|
| equivalent | Contaminated | Same problem, including exact copies and consistent variable renaming. |
| training_subsumes | Contaminated | T includes the complete B task and an additional demand. A quoted question followed by a larger task counts. |
| benchmark_subsumes | Contaminated | B explicitly contains the T task and asks for more, such as a prescribed transformation after finding the same fraction. |
| solution | Contaminated | T discloses a verified answer or complete solution tied to the instance. |
| derived_equivalence | Review | An apparent change may preserve the event or feasible set, but establishing this requires a substantive deduction. |
| partial_solution | Review | T supplies a material, instance-specific step. Identify what remains. |
| different_problem | Retain | Changed instance, shared method, optional prerequisite or unrelated problem without further exposure. |

A request to differentiate a function and a request to maximize it are different tasks. The derivative is one possible method. If B explicitly asks for both the derivative and maximum, B subsumes the derivative task. A worked derivative appearing inside a partial solution to the specific maximization problem merits separate review.

**Proposed benchmark.** Use [SVAMP](https://github.com/arkilpatel/SVAMP) as the source of arithmetic problems and [controlled variations](https://aclanthology.org/2021.naacl-main.168/). Pair each anchor with a verified restatement, a similar problem with a changed target or quantity, and selected containment or partial-solution examples. Construct missing contrasts explicitly. Review each pair since a variation does not determine its label. This tests arithmetic boundaries only. Keep the 594 [Xin](https://arxiv.org/abs/2610.21229) pairs as an independent external check under their original labels. Exclude overlapping item families from development.

## Programming

Protect the specific programming task and solutions attributable to it. Compare required behavior across valid inputs, output conventions, constraints and edge cases. A shared algorithm, library or function name alone is insufficient.

| Reason | Decision | Test |
|---|---|---|
| same_specification | Contaminated | The same identifiable task is stated or embedded in a larger exercise. Renaming, rewriting or translating it preserves all material requirements. |
| complete_implementation | Contaminated | A complete implementation solves the identifiable benchmark task, even with no prompt or a different algorithm. |
| partial_exposure | Review | A distinctive fragment or test reveals part of the task, or a close variant may change behavior on a material edge case. Name what remains uncertain. |
| independent_task | Retain | Only a generic technique, boilerplate or helper overlaps, or clearly different behavior is required without further exposure. |

For a task returning the first matching index, the same specification with renamed parameters is a match. Returning the last matching index is a different task because duplicate inputs distinguish the two. A generic tutorial on scanning a list is reusable.

**Proposed benchmark.** Pair [HumanEval](https://github.com/openai/human-eval) tasks with [released Python, JavaScript and C variants](https://github.com/lm-sys/llm-decontaminator/tree/main/data/rephrase) from the [LLM Decontaminator study](https://arxiv.org/abs/2311.04850). Verify each translation against the original specification, including edge cases. Passing available tests alone cannot establish equivalence. Add same-algorithm examples with different requirements and partial solutions. Keep every variant of one task together. This initial suite covers function-level tasks only.

## Knowledge Q&A

Protect the benchmark assessment item. A shared fact is expected for ordinary factual recall. A study of unseen facts would require a separately defined holdout.

| Reason | Decision | Test |
|---|---|---|
| same_item | Contaminated | A distinctive question is reproduced or paraphrased with its identifying details, including relevant context and choices. |
| answer_key | Contaminated | An answer or explanation is tied to that assessment item by distinctive details or verified provenance. |
| ambiguous_origin | Review | A common flashcard, short stem or fragment could independently recur and available evidence cannot establish item identity. |
| background_knowledge | Retain | The record teaches the fact, uses the same passage for a different question, or otherwise lacks item-specific evidence. |

**Proposed benchmark.** Start with sociology and US history from [MMLU rephrasing data](https://github.com/lm-sys/llm-decontaminator/tree/main/data/rephrase) and the [published evaluation scripts](https://github.com/lm-sys/llm-decontaminator/blob/main/f1score/mmlu/f1_llm.py). Check that translations and paraphrases preserve the correct option and distractors where available. Add independently sourced passages stating the same fact, different questions about the same entity, and ambiguous flashcards. Measure false flags on factual passages separately. These subjects provide a limited multiple-choice test.

## Instruction following

Protect the concrete request, supplied input and combination of binding constraints. Common instruction phrases and individual formatting requirements are reusable.

| Reason | Decision | Test |
|---|---|---|
| same_request | Contaminated | Same substantive request and input with equivalent constraints, including reordered instructions. |
| item_solution | Contaminated | A response or worked example is identifiable as fulfilling the particular request and constraints. |
| partial_request | Review | The same distinctive request and input recur with a material constraint added, removed or changed, or part of the solution is disclosed. |
| reusable_instruction | Retain | Only the format, constraint type or generic task template recurs on independent content. |

**Proposed benchmark.** Use [IFEval](https://arxiv.org/abs/2311.07911) and its [prompts and verifiers](https://github.com/google-research/google-research/tree/master/instruction_following_eval). Pair each request with a meaning-preserving rewrite, a different request sharing its constraints, and a version changing one binding constraint. Check the source material and substantive goal by hand. A verifier can test output compliance but cannot establish task identity. If the entire exercise consists of a constraint, assess the complete exercise.

## Evaluation plan

These four sources supply raw tasks or transformations. They do not supply gold judgments for the proposed policies. Preserve original annotations separately. Mark natural and constructed examples and report them separately. Include examples drawn from actual post-training records before estimating performance on real data.

1. Split by source family before generating variants. Keep every derivative of one anchor in one split. Exclude previously used external families from development.
2. Have two reviewers label independently, blind to the generator, detector and each other's decisions. Adjudicate disagreements and keep genuinely uncertain cases unresolved. Record rubric version and evidence in the [central pair collection](audit-and-reuse.md).
3. Compare the same annotation procedure separately on each domain. Report precision of automatic flags, recall over all confirmed positives including those deferred, review rate, and the fraction of confirmed negatives incorrectly flagged. Report how often gold review cases were automatically removed or retained. Do not treat unresolved items as negatives.
4. Report counts by source family and error type. A balanced challenge set cannot estimate deployment precision or retrieval recall. Validate those separately with representative corpus sampling.

This is a proposal only. No new experiment, compute budget or automatic removal rule has been activated.
