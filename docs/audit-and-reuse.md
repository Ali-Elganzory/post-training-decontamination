# Pair reuse and corpus audits

Draft v0.1 · Companion to the [annotation guidelines](annotation-guidelines.md)

## One central Hugging Face dataset

Maintain one access-controlled Hugging Face dataset for all project annotations, including negative, uncertain, disputed and superseded judgments. Each experimental collection is a versioned selection of records. A shared store does not grant training access to every label.

| Logical table | Contents |
|---|---|
| Pairs | Stable ordered pair ID, source item IDs and revisions, content fingerprints, source group, training field roles and use, permitted text or secure references |
| Reviews | Pair ID, review ID, rubric version, reviewer type and pseudonymous ID, relationship, exposure, field locations, tags, rationale, timestamp and adjudication status |
| Membership | Pair ID, purpose, domain, post-training format, source family, split and permitted use |
| Run observations | Run ID, pair ID, corpus snapshot, detector settings, score, rank, decision, policy version, sampling stratum and inclusion probability where applicable |

A separate run manifest counts the entire corpus including unflagged records. Never materialize the full Cartesian product just to track coverage. Preserve original record IDs and multiplicities even when annotations are reusable. This does not deduplicate the training corpus.

### What happens on a new run?

1. Compute an ordered key from the benchmark and training record. Use SHA-256 over deterministic, versioned serialization of both complete relevant inputs, preserving numbers, case, signs, roles, choice order, context, reference and field use. Retain per-source IDs and versions as provenance. Do not normalize two near duplicates into a cache hit.
2. Look up compatible adjudicated judgments. Reuse an exact match when the content, interpretation, permission and rubric are compatible. Record the new run association even for a hit. For identical content from a different origin, recheck provenance-dependent findings and split restrictions.
3. Queue new pairs and unresolved conflicts for the same review process. If audits are sampled, record which eligible pairs were selected. Unselected pairs remain unreviewed. A changed input or incompatible rubric requires reassessment. Keep old judgments and link revisions.
4. Recompute actions when a policy changes. Never overwrite the original relationship, evidence or reviewer decisions. Pin dataset revision, rubric and policy for every result.

Keep the imported [594 RLVR pairs](../ledger/inputs.yaml) as external evaluation only. Preserve original IDs, labels, reasons and splits. Keep imported labels distinct from project reviews. Do not infer missing exposure fields from old labels. Block reuse for training, threshold tuning or prompt development, including derivatives of protected groups. Keep hidden labels inaccessible to developers tuning detectors. Store restricted texts as references where redistribution is prohibited. Choose hosting, access and permissions before any upload.

## Evaluating removal decisions with a limited review budget

**Pair precision** is the fraction of flagged pairs with confirmed exposure under a stated policy. **Removal precision** is the fraction of removed training records with at least one valid reason for removal. A wrong pair may point to a correctly removed record. Decide which unit answers the question before sampling.

For removal precision, sample removed records at random within prespecified strata such as source and detector disagreement. Review their triggering pairs. One valid trigger establishes a justified removal. To conclude that no trigger was valid, check every trigger. This measures justification by recorded triggers. A separate independent search is needed to rule out other exposure. Report unresolved cases separately and show bounds treating all unresolved as wrong or all as correct.

For residual contamination, define the target as the fraction of retained training records exposing at least one protected item. Sample retained records, including records with no candidates. For each, use a separate, broader search against the protected items, then apply the same rubric and reuse eligible reviews. Include a random sample from the lowest-risk stratum. A search that misses matches yields an estimate of **audit-detected exposure**. Without validated audit sensitivity, absolute residual contamination and end-to-end recall remain unknown. Report injected-example recall separately.

For either audit, if stratum h contains N_h records and a simple random sample of n_h records has y_h confirmed positives, estimate the detected rate as the sum of (N_h / N) × (y_h / n_h) across strata. Give each nonempty stratum a nonzero sample and report sample sizes and design-aware uncertainty. For example, 5 positives among 100 sampled from 1,000 high-risk retained records and 1 among 100 from 9,000 others estimate 1.4% audit-detected exposure across 10,000 retained records. The unweighted 3% overstates it.

Reusing labels saves review labor. Cached pairs alone are a biased convenience sample. Draw each audit against the current run's population, then use cached judgments for sampled records. Keep per-run selection probabilities. A missing annotation is never a negative.

## Progressive coverage

Start with mathematics and the naturally occurring, controlled and hard-negative collections. Add injection-based retrieval tests and representative corpus audits as the data mature. Tag domain and training format independently so that programming, knowledge QA, SFT, DPO, RLVR, reasoning traces and multi-turn records can be evaluated in overlapping selections. Defer downstream model training experiments.
