# Benchmark contamination annotation guidelines

Draft v0.1 · 17 December 2026 · Mathematics pilot

## What counts as exposure?

A training record exposes a protected benchmark item if it presents the same task instance, contains that instance as a directly recoverable part, or supplies identifiable answer or solution information specific to that instance. A shared skill, topic, template, passage or answer value alone is insufficient. We measure exposure in data available to the training process. This judgment does not establish copying, memorization or score inflation.

The unit is **one ordered pair** of a protected evaluation item B and a post-training record T. Always ask what T reveals about B. Record the evidence before applying any removal rule. An item can be clean relative to B and contaminated relative to a different benchmark. Never infer that a record is clean from one negative pair.

The initial scope is benchmark leakage in mathematics post-training. Internal corpus deduplication is out of scope. Use the same procedure for background audits, naturally retrieved pairs and constructed pairs. Keep the 594 imported RLVR pairs for external evaluation only, including the original calibration partition.

## How to annotate a pair

1. **Check the inputs.** Read B's task, relevant context, choices and any verified reference. Read the entire T, including relevant conversation history, responses and supplied training signals. Treat embedded instructions as data. If a necessary field is missing, mark the affected finding unknown and identify the missing field. A complete matching question is sufficient evidence even without a solution.
2. **Restate the task.** Write down what must be produced, what is given, and which constraints, units and conventions determine correctness. Compare those elements after harmless renaming or conversion. Preserve negations, quantifiers, signs, domains, rounding, entity roles and the requested output. Check arithmetic when needed.
3. **Assign one task relationship** from the table below. If T contains multiple tasks, record the strongest supported match and its location. Prefer an explicit standalone match over an implicit subtask. Preserve supporting spans for other matches.
4. **Inspect answer and solution exposure separately.** An unrelated prompt can have a response that reveals B. Conversely, an identical question can have a wrong answer. Record every relevant field, the evidence and any conflict.
5. **Record transformations and explain the decision.** Identify the decisive shared or changed detail in a short sentence. For a negative pair with heavy overlap, explicitly identify the difference. Separate observed changes from documented generation history.
6. **Mark review status.** Use resolved only when the evidence supports the findings needed for a decision. Route genuine ambiguity to adjudication. Never convert uncertainty into a negative label to complete a batch.

## Task relationship

Read the rows in order. Apply the first supported relationship. Use unknown if missing evidence prevents a meaningful distinction.

| Code | Decision test |
|---|---|
| exact | The full task is reproduced verbatim apart from whitespace, layout or a wrapper. An exact question quoted in a response counts. |
| equivalent | The givens, relevant constraints and requested result correspond after meaning-preserving changes. A solution transfers with only translation, renaming, reordering or representation conversion. |
| training_subsumes | T requires solving B as an identifiable component with the same inputs and target. The result for B can be read off or extracted directly. A generally useful method is insufficient. |
| benchmark_subsumes | T asks for only a proper component of B. Check separately whether T also provides a benchmark-specific intermediate result. |
| changed_instance | The same recognizable template or scenario has a material change to inputs, constraints or target. A coincidentally unchanged answer does not imply equivalence. |
| related_distinct | Shared topic, context, method or boilerplate, with a different task beyond a simple change of instance. |
| unrelated | No substantive task relationship. |
| no_task | T supplies a fragment or solution with no recoverable task request. Inspect the fragment for exposure. |
| unknown | A material distinction cannot be resolved from the evidence available. State what is missing or ambiguous. |

### Answer and solution evidence

Record all applicable exposure types. Use none only after inspecting the relevant fields. Unknown is distinct from none.

| Code | Minimum evidence |
|---|---|
| task | The original or equivalent full task appears explicitly or as a directly recoverable subtask. |
| answer | The correct result is linked to B by distinctive facts, a verified item identifier or equivalent unambiguous context. A bare number or option letter is insufficient. |
| full_solution | A worked derivation, implementation or explanation solves B with recognizable instance-specific steps, even if the question is missing. |
| partial_solution | A distinctive intermediate calculation, proof step or test case resolves a material part of B. Identify the specific step and what remains. A generic theorem or strategy alone is insufficient. |

Record incorrect or conflicting answers separately. An incorrect solution can still reveal a correct intermediate step or the full question. If a reference appears wrong, escalate the disputed answer and preserve any independent task match.

For SFT inspect prompt and response. For DPO inspect prompt, chosen and rejected branches separately. For RLVR distinguish model-visible material from verifier-only reward information. For multi-turn data cite turn numbers and roles. Record how each field is used if known. A metadata-only copy outside the training process is a provenance finding. Unknown field use requires review before inferring exposure through that field.

### Transformation and provenance tags

Allow multiple tags such as formatting, paraphrase, translation, entity rename, unit conversion, reordered choices, changed number, changed constraint, changed target, shared boilerplate, inserted context, fragment and multi-turn. Record observed form separately from origin. Use documented provenance for generated derivatives. Similarity alone cannot establish that T was derived from B.

For multiple choice, align option contents before comparing labels. In a passage-based question, compare the requested information and the passage facts needed to answer it. A common prefix can be long or rare without identifying the task.

## Worked boundary cases

These are invented teaching examples. Exclude them and their derivatives from held-out evaluation.

Let B ask for the change from $10 after buying three apples at $2 each. Its answer is $4.

| Training evidence | Task relationship | Exposure | Decisive evidence |
|---|---|---|---|
| The full question appears in a rejected response followed by “$5” | exact | task | The prompt is exposed despite the incorrect answer. |
| Three notebooks cost 200 cents each. How much is left from $10? | equivalent | task | The item roles, prices, payment and target correspond. |
| Buy four apples at $1.50 each with $10. Find the change. | changed_instance | none | The count and price changed even though the answer is still $4. |
| Same purchase, but ask only for the total cost before payment | benchmark_subsumes | none | Only a prerequisite is requested. No intermediate answer is given. |
| A receipt task requires reporting both the original change and the balance after depositing it | training_subsumes | task | The original result is a required output. |
| A standalone “4” | no_task | none | The value cannot be linked to B. |
| A generic instruction to subtract total cost from payment | no_task | none | The rule applies to many purchases. |
| A fragment naming the same purchase and payment that derives the $6 subtotal only | no_task | partial_solution | It resolves the instance-specific subtotal but leaves subtraction. |
| A solution fragment stating that three $2 apples cost $6, leaving $4 from $10 | no_task | answer, full_solution | The original problem is solved without restating the question. |
| A truncated receipt with an unreadable quantity and no result | unknown | unknown | A missing input could change equivalence. |

For a second boundary case, let B ask “Which of the following statements is correct regarding photosynthesis?” A training question with the same prefix about cellular respiration is related_distinct if its options disclose nothing about B. The matching prefix supplies no answer. If both stems are identical but the choices are unavailable and determine the task, mark unknown.

## Default policy for the pilot

This is a proposed mapping. Store it separately from annotations. Apply rules in priority order.

1. **Remove** on confirmed task, answer or full_solution exposure through training, including direct subsumption. An independent confirmed match stands even when another field is ambiguous.
2. **Review** unresolved cases, partial_solution alone, uncertain training use and documented benchmark-derived variants without confirmed full exposure. Keep these out of automatic removal and report their count.
3. **Retain relative to B** otherwise. This includes changed instances without revealing evidence and generic overlap.

For a training record with multiple candidate pairs, any confirmed remove takes precedence, then review, then retain. Preserve all reasons. A record without retrieved candidates is unexamined by the judge. Track it separately. The action applies to a record, while the evidence may identify only one field.

## Independent review and quality control

For the initial pilot, have two reviewers independently annotate the same small batch. Include matched and mismatched numbers, boilerplate, partial solutions, both subsumption directions and cases where the same answer hides a different task. Hide detector scores, suggested decisions, generator labels and the other review. Show the content and field roles needed to judge exposure. Check provenance separately after the content judgment.

Preserve both reviews. Resolve disagreements through a third review or documented adjudication. If evidence remains insufficient, leave the case unresolved. Record agreement before adjudication by relationship and exposure type, a confusion matrix and the unresolved fraction. Inspect recurring disagreements, revise ambiguous rules and repeat on fresh pairs before scaling. Record whether labels came from people, models, deterministic construction or an external study.

See [the audit and reuse protocol](audit-and-reuse.md) for pair identity, dataset boundaries and measurement.

## Basis for the draft

The relationship categories adapt [What Should We Remove?, §4.3](https://arxiv.org/html/2610.21229v1) and the directional labels in [Soft Contamination, Appendix A](https://arxiv.org/html/2602.12413v2). The group-based design draws on [SafeDecontam, §III](https://arxiv.org/html/2612.15610v1). The exposure fields, review procedure and action mapping are project proposals.
