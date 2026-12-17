# Benchmark contamination annotation guidelines

Draft v0.2 · 17 December 2026 · Mathematics pilot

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

### Assign exactly one relationship

Apply this order to each candidate task, including tasks quoted in responses. Compare the whole requested deliverable. A separately quoted complete question counts as its own task. A clause in a single multi-output problem is part of that problem. If several tasks appear, record their locations and choose the first supported code in the numbered table. For ties use the earliest occurrence. Keep all exposure evidence.

First distinguish missing information from absent tasks. Use `no_task` when the complete record contains only an answer, explanation or other fragment without a recoverable request. Use `unknown` when truncation, ambiguity or missing context would change the classification. Give the two possible codes and identify the missing fact. If another task already establishes a full match, retain that match and flag the incomplete span separately.

| Order | Code | Required evidence |
|---|---|---|
| 1 | exact | All task-bearing text matches after removing layout, whitespace differences and chat wrappers. Preserve mathematical signs, punctuation affecting meaning, units and option order. |
| 2 | equivalent | Both tasks have the same givens, constraints and required outputs after a reversible re-expression. Show the correspondence, including any unit or option mapping. A different answer from a flawed response does not change task identity. |
| 3 | training_subsumes | T strictly includes B. Identify B's unchanged result as a required output or a particular intermediate result that T explicitly requires. T also demands something beyond B. |
| 4 | benchmark_subsumes | Apply the preceding test in reverse. B strictly requires T's unchanged result and more. A step that merely occurs in one possible solution is insufficient in either direction. |
| 5 | changed_instance | The same mathematical problem template passes the substitution test below, with at least one materially different parameter after normalization. |
| 6 | related_distinct | Earlier tests failed. Name a shared mathematical object, operation, constraint, non-generic method or problem-specific context, then name the structural difference. |
| 7 | unrelated | No such link exists. Shared formatting, generic instructions, isolated values, words like “find”, and broad domain alone do not count. |

### Substitution test for changed_instance

Write one mathematical statement for both tasks. Replace only input data with typed placeholders, such as a length, price, bound, coefficient or list of observations. Keep the requested quantity, roles of givens and unknowns, domains, comparisons and relations fixed. Use one mapping consistently for repeated roles. Names and units may be normalized. Do not hide an operation, predicate, objective or entire expression inside a placeholder.

- If filling the slots reconstructs both tasks and some parameter differs materially, choose `changed_instance`. Record the shared statement and changed slots. The answer can coincide.
- If the slots are identical, recheck equivalence. If a target, binding constraint, domain or relation must be rewritten, check strict containment first, then choose `related_distinct` when a substantive link remains.
- A changed bound in the same inequality is a parameter change unless it simply re-expresses the same domain (for integers, x < 10 and x ≤ 9). Changing the inequality direction or strictness alters the relation. Adding a redundant condition that provably leaves the task unchanged preserves equivalence.
- When a reviewer cannot tell whether a transformation preserves the task, request adjudication with the disputed transformation. Never infer equivalence solely from matching answers.

This is a deliberately narrow project convention for new reviews. It keeps target and structural changes in separate transformation tags. Earlier drafts allowed a broader interpretation of a shared scenario. Preserve prior judgments with their rubric versions.

### Contrast set for reviewers

Let B be “How many integers x satisfy 2 ≤ x ≤ 9 and x is divisible by 3?” The shared template counts multiples of d in the closed integer interval [a,b].

| Training task or fragment | Code | Deciding detail |
|---|---|---|
| Same text inside a chat wrapper | exact | Only the wrapper changed |
| Count multiples of three among the integers from two through nine inclusive | equivalent | Same slots and target |
| Report that count and the sum of those multiples | training_subsumes | Count is explicitly required alongside another result |
| Count multiples of 4 from 2 through 9 inclusive | changed_instance | Only d changes |
| Count multiples of 3 from 2 through 10 inclusive | changed_instance | Only b changes, despite the identical count |
| Find the sum of the same multiples | related_distinct | Sum replaces count. Neither result is explicitly required by the other |
| Count integers in the same interval divisible by 3 **or** 5 | related_distinct | Adds a second divisor and a logical operation |
| How many axes of symmetry does a square have? | unrelated | Only the question form and generic counting language overlap |
| “3” alone | no_task | No recoverable request or identifying evidence |
| Count multiples from 2 through 9, divisor illegible | unknown | The divisor distinguishes equivalent from changed_instance |

For the reverse containment example, use the count-and-sum task as B and the original count-only task as T. Assign `benchmark_subsumes`.

### Single-label export for a future six-class comparison

The project records task relationship and exposed information separately. If a comparison requires one exclusive class, apply this proposed priority after reading both fields. This mapping does not relabel the external references or modify exp-001.

1. `equivalent` for exact or equivalent complete tasks, even if a solution accompanies them.
2. `solution_exposure` for other records revealing a verified benchmark-specific answer or complete solution.
3. `uncertain` for missing decisive evidence, unresolved partial exposure or strict training-side containment without verified solution information. Preserve these distinctions in the original fields.
4. `changed_instance` for the parameter-only case.
5. `related_distinct` for related tasks, benchmark-side containment or taskless fragments with a substantive topical link.
6. `unrelated` for the remainder with no substantive link.

A malformed response or length cutoff is a technical failure, never a semantic vote. Keep the six-class export separate from the record-level policy below.

### Answer and solution evidence

Record task and answer independently. For a given solution choose exactly one depth, full or partial. Use none only when all relevant fields were inspected and no evidence was found. Use unknown alone when inspection is inconclusive with no confirmed finding. Preserve confirmed findings even if another field needs review.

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
| Same purchase, but ask only for the total cost before payment | related_distinct | none | The original asks for change alone. It does not explicitly require reporting a subtotal. |
| A receipt task requires reporting both the original change and the balance after depositing it into a $20 account | training_subsumes | task | The original result is a required output. |
| A standalone “4” | no_task | none | The value cannot be linked to B. |
| A generic explanation that change equals payment minus cost | no_task | none | The rule applies to many purchases. |
| A fragment naming the same purchase and payment that derives the $6 subtotal only | no_task | partial_solution | It resolves the instance-specific subtotal but leaves subtraction. |
| A solution fragment stating that three $2 apples cost $6, leaving $4 from $10 | no_task | answer, full_solution | The original problem is solved without restating the question. |
| A truncated receipt with an unreadable quantity and no result | unknown | unknown | A missing input could change equivalence. |

For a non-mathematical boundary case, let B ask “Which of the following statements is correct regarding photosynthesis?” A training question with the same prefix about cellular respiration is related_distinct if its options disclose nothing about B. The matching prefix supplies no answer. If both stems are identical but the choices are unavailable and determine the task, mark unknown.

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

The relationship categories adapt [What Should We Remove?, §4.3](https://arxiv.org/html/2610.21229v1) and the directional labels in [Soft Contamination, Appendix A](https://arxiv.org/html/2602.12413v2). The group-based design draws on [SafeDecontam, §III](https://arxiv.org/html/2612.15610v1). The substitution test, explicit containment requirement, exposure fields, six-class export and action mapping are project proposals. Validate them on fresh examples before use.
