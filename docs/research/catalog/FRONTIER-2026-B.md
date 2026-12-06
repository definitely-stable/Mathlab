# Frontier 2026 B — canonical source intake

Parent A: PR #852 at `0be0ffe3938fb174cda9c86b9fa3ef2c9a6d984c`. Its Research and INDEX workflow runs 47626091817 / 47626091791 were both SUCCESS. This is a stacked research-input PR, not final acceptance of A.

401→409 canonical works; 8 additional identities LIT-403..410, all preprint/abstract or publisher metadata only, no proof reproduction. First preprint year retained where verified; journal dates separate. Main and GIO untouched.

Dedup: checked all 401 base canonical IDs/aliases/URLs and title search; separately checked old open bibliography PRs #132 (208 entries; max 208) and #250 (389 entries; max 390). No candidate identity found there; those PRs already contain historical LIT-ID overlap with main and must reconcile independently. This is not exhaustive proof of absence across every unpublished branch; recheck current main and competing PRs before merge.

| Frontier | Canonical | Primary | Scope |
| --- | --- | --- | --- |
| F26-PFR | [LIT-403](LITERATURE.md#lit-403) | [Marton’s conjecture in abelian groups with bounded torsion](https://doi.org/10.5802/afst.1839) | GIO #794: фиксировать t=5 и измерять малое удвоение конкретного локального множества; signed nontrivial energy или произвольный набор столбцов не дают гипотезу автоматически. Не доказано улучшение ASET. |
| F26-MATCH | [LIT-404](LITERATURE.md#lit-404) | [Conflict-free hypergraph matchings](https://doi.org/10.1112/jlms.12899) | GIO #792/#795: сначала доказать near-regularity, codegree и conflict-system inequalities для actual six-ID family. Resilience и линейная упаковка не влекут покрытие 1-o(1). |
| F26-INDEP | [LIT-405](LITERATURE.md#lit-405) | [Independent Sets in Hypergraphs](https://arxiv.org/abs/2409.19908) | Отличается от классической одноимённой работы LIT-367 Balogh–Morris–Samotij (2015). Для #794 mixed 4/6 нужны отдельные предпосылки; лог-фактор не улучшает степенной показатель. |
| F26-WEIGHTED | [LIT-406](LITERATURE.md#lit-406) | [Supersaturation for Hypergraph-Weighted Independent Sets](https://arxiv.org/abs/2607.14022) | GIO #794/#795: задать F как запрещённые события, H как сохраняемую структуру, проверить условия отдельной теоремы. Не утверждать валидность конкретных оценок без полного source review; authors/version metadata требует уточнения. |
| F26-GQ | [LIT-407](LITERATURE.md#lit-407) | [Primitive flag-transitive generalized quadrangles](https://arxiv.org/abs/2610.38819) | GIO #793: класс ограничен группой автоморфизмов; не классификация всех GQ и не доказательство абстрактного T3. Не заменять дефект проекций групповой симметрией. |
| F26-SUMPRODUCT | [LIT-408](LITERATURE.md#lit-408) | [The sum-product conjecture is false for real numbers](https://arxiv.org/abs/2605.28781) | GIO #794: не переносить growing field или алгебраические целые на фиксированную GF(5), checksum и support-4. Нужна явная редукция и полная проверка all-order signed trades. |
| F26-QLDPC | [LIT-409](LITERATURE.md#lit-409) | [Explicit Capacity-Achieving Quantum LDPC Codes List Decodable in Near-linear Time](https://arxiv.org/abs/2609.40313) | GIO #797: AEL-усиление и weak regularity не дают автоматической CSS конструкции из GQ. Проверять GF2 commutation, bounded weights, distance и модель декодирования; не приравнивать GF5 signed trades к logical operators. |
| F26-KAKEYA3 | [LIT-410](LITERATURE.md#lit-410) | [A streamlined proof of the Kakeya set conjecture in $\mathbb{R}^3$](https://arxiv.org/abs/2601.14411) | GIO #793: только методологическое пересечение через multiscale и HEAVY/LOW. Евклидова оценка размерности не доказывает дискретный Gram envelope. |

Metadata: PFR and conflict-free matching primary author text/abstract and publisher identity; Verstraete–Wilson arXiv v3, sum-product v1, qLDPC v1, Kakeya v2 author pages. Weighted independent sets and GQ arXiv abstract surfaced by search; direct page open failed, so no exact version pin or full theorem extraction yet. Weighted authors omitted until direct source confirmed. No new proof accepted. All new records point to immutable A provenance, not an invented citation.

## Transfer disposition

- PFR: Theorem 1.1 small-doubling hypothesis mandatory; fixed torsion distinct from dimension. No signed collision implication without BSG/energy bridge.
- Matching: degree/codegree/conflict conditions mandatory; resilience alone cannot imply almost-perfect matching.
- INDEP: distinct same-title work from LIT-367; no mixed 4/6 or polynomial exponent improvement implied.
- Weighted: audit theorem numbers and assumptions before use. No reliance on unverified claims.
- GQ: symmetry-restricted classification; no general T3.
- Sum-product: field/characteristic/support checks mandatory.
- qLDPC: commutation and exact code model.
- Kakeya: analogy only.
- LIT-366..369: reuse, not duplicated. All other A claims and open problems stay quarantined or watch-only; no RH/GRH, VP/VNP, LP or MM proof promotion.

## Acceptance

Exact-head GitHub-hosted Research and INDEX, title/identity pins, independent review, no prior entry deletion or silent alteration; regenerate both indexes with canonical Python renderer (JS port verified byte-for-byte against parent before producing candidate documents; hosted Python check authoritative). No root theorem changes. Next C: primary theorem statements + explicit hypothesis ledger for PFR, matchings, independent sets and weighted supersaturation.

## B1 — exact hosted CI regression repair (2026-12-06)

Original B head `395395210e22630ae4293672947e27fb2706dad5`: INDEX SUCCESS, Research and IMPORT-013/014/015 FAILURE. Original job logs 146012011792, 146012011671, 146012011776, 146012011721 identify seven failing tests, all stale fixed 401 totals after intentional 401→409 expansion. Additional latent exact-ID universe and IMPORT-015 unbounded suffix predicate found by reading tests. Repair keeps exact count 409, exact historical ID set (including the LIT-205 gap), identity uniqueness and existing cohort-specific assertions; restrict IMPORT-015 to 398..402. New frozen 401-entry identity manifest independently records parent A primary and alternate IDs; direct parent/child comparison confirmed all 401 full historical records unchanged. No gate removed, no CI configuration changed. New exact-head hosted results pending. Direct arXiv pages for PFR v2 and matching v1 plus SODA alternate DOI rechecked; LIT-406/407 remain metadata-only; no theorem promoted. No merge or C1 acceptance before gates pass.
