# Frontier 2026 — карта современных результатов и переносов Mathlab

Срез 06.12.2026; base main `f42aa108a2f9e15dadebf5c45fa4923cc435742b`. [Machine-readable atlas](frontier-2026.json). Это входной слой библиотеки, **не** каноническое утверждение о доказанности, не полный proof review, не новый theorem и не разрешение на Rust. Существующий canonical literature.json (401 запись на base) и generated indexes не изменены на этапе A. LIT-366..369 переиспользуются; одноимённая работа 2409.19908 НЕ отождествляется с LIT-367.

## Статусы и правила

PRIMARY_METADATA — первичная аннотация/издательская страница проверена, доказательство не воспроизведено. AUTHOR_CLAIM — заявление автора или институции, включая формальные артефакты; quarantine до проверки точного statement и provenance. WATCH_ONLY — требуется отдельная проверка первоисточника/версии. OPEN_PROBLEM — задача, не предпосылка доказательства. CLASSICAL_BASELINE — стандартный инструментарий, не новая теорема. EXISTING_LIT — переиспользовать каноническую запись. Ссылки на issue показывают целевую область, не доказанный перенос. Ссылки на moving upstream README требуют фиксации версии перед promotion.

## Реестр направлений (49)

| ID | Приоритет | Доказательность | Источник | Связь |
| --- | --- | --- | --- | --- |
| F26-RH: Гипотеза Римана | P2 | AUTHOR_CLAIM | [source](https://www.claymath.org/news/millennium-prize-problems-update/) | [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-GRH: GRH для функций Дирихле и общих L-функций | P2 | WATCH_ONLY | [source](https://www.claymath.org/news/millennium-prize-problems-update/) | [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-NS: Навье–Стокс | P3 | AUTHOR_CLAIM | [source](https://www.claymath.org/news/millennium-prize-problems-update/) | DEFER |
| F26-PNP: P versus NP | P1 | OPEN_PROBLEM | [source](https://www.claymath.org/millennium-problems/) | [#794](https://github.com/definitely-stable/Mathlab/issues/794), [#105](https://github.com/definitely-stable/Mathlab/issues/105) |
| F26-BSD: Бёрч–Свиннертон-Дайер | P3 | OPEN_PROBLEM | [source](https://www.claymath.org/millennium-problems/) | DEFER |
| F26-HODGE: Гипотеза Ходжа | P3 | OPEN_PROBLEM | [source](https://www.claymath.org/millennium-problems/) | DEFER |
| F26-YM: Янг–Миллс и массовая щель | P3 | OPEN_PROBLEM | [source](https://www.claymath.org/millennium-problems/) | DEFER |
| F26-POINCARE: Гипотеза Пуанкаре | P3 | CLASSICAL_BASELINE | [source](https://www.claymath.org/millennium-problems/) | DEFER |
| F26-SIDORENKO: Контрпример Сидоренко | P0 | AUTHOR_CLAIM | [source](https://github.com/openai/math/blob/main/history.md) | [#793](https://github.com/definitely-stable/Mathlab/issues/793), [#795](https://github.com/definitely-stable/Mathlab/issues/795) |
| F26-DEGENERACY: Дегенерация и компактность экстремальных чисел | P0 | AUTHOR_CLAIM | [source](https://github.com/openai/ten-proofs) | [#793](https://github.com/definitely-stable/Mathlab/issues/793), [#795](https://github.com/definitely-stable/Mathlab/issues/795) |
| F26-PFR: Marton / Polynomial Freiman–Ruzsa, bounded torsion | P0 | PRIMARY_METADATA | [source](https://doi.org/10.5802/afst.1839) | [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-UNIT: Единичные расстояния Эрдёша | P2 | AUTHOR_CLAIM | [source](https://openai.com/index/model-disproves-discrete-geometry-conjecture/) | [#793](https://github.com/definitely-stable/Mathlab/issues/793), [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-SUMPRODUCT: Sum-product над R и другими полями | P1 | PRIMARY_METADATA | [source](https://arxiv.org/abs/2605.28781) | [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-KAKEYA3: Какея R^3 | P2 | PRIMARY_METADATA | [source](https://arxiv.org/abs/2601.14411) | [#793](https://github.com/definitely-stable/Mathlab/issues/793) |
| F26-KAKEYA4: Какея R^4 и максимальная R^3 | P3 | WATCH_ONLY | [source](https://github.com/openai/math/blob/main/history.md) | [#793](https://github.com/definitely-stable/Mathlab/issues/793) |
| F26-KLS: Kannan–Lovasz–Simonovits | P2 | AUTHOR_CLAIM | [source](https://www.microsoft.com/en-us/research/blog/solving-a-31-year-old-grand-challenge-in-mathematics-the-kls-conjecture/) | [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-SUNFLOWER: Экспоненциальная граница подсолнечников | P1 | AUTHOR_CLAIM | [source](https://github.com/openai/math/blob/main/preprints/An-exponential-bound-for-sunflowers-November-24-2026/README.md) | [#792](https://github.com/definitely-stable/Mathlab/issues/792), [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-CODES: Новые двоичные и сферические границы / MRRW | P1 | AUTHOR_CLAIM | [source](https://github.com/openai/ten-proofs) | [#95](https://github.com/definitely-stable/Mathlab/issues/95), [#797](https://github.com/definitely-stable/Mathlab/issues/797) |
| F26-SPHERES: Упаковка сфер, Delsarte / Cohn–Elkies | P2 | AUTHOR_CLAIM | [source](https://github.com/openai/ten-proofs) | [#795](https://github.com/definitely-stable/Mathlab/issues/795) |
| F26-VPVNP: VP versus VNP | P1 | AUTHOR_CLAIM | [source](https://github.com/openai/math/blob/main/preprints/VP-and-VNP-are-different-November-23-2026/README.md) | [#794](https://github.com/definitely-stable/Mathlab/issues/794), [#105](https://github.com/definitely-stable/Mathlab/issues/105) |
| F26-MM: Показатель матричного умножения 9/4 | P2 | AUTHOR_CLAIM | [source](https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/README.md) | [#793](https://github.com/definitely-stable/Mathlab/issues/793) |
| F26-LP: Сильно полиномиальное LP | P1 | AUTHOR_CLAIM | [source](https://github.com/openai/math/blob/main/preprints/Strongly-polynomial-linear-programming-November-24-2026/README.md) | [#792](https://github.com/definitely-stable/Mathlab/issues/792), [#795](https://github.com/definitely-stable/Mathlab/issues/795), [#105](https://github.com/definitely-stable/Mathlab/issues/105) |
| F26-RAMSEY: Многоцветные числа Рамсея и новые границы | P1 | WATCH_ONLY | [source](https://github.com/openai/math/blob/main/history.md) | [#793](https://github.com/definitely-stable/Mathlab/issues/793), [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-LANGLANDS: Геометрическая программа Ленглендса | P3 | WATCH_ONLY | source audit pending | DEFER |
| F26-CVP: Closest Vector Problem и решётки | P2 | WATCH_ONLY | [source](https://github.com/openai/ten-proofs) | [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-EHRHART: Гипотеза объёма Эрхарта | P3 | WATCH_ONLY | [source](https://github.com/openai/ten-proofs) | DEFER |
| F26-SOFIC: Несофические группы | P3 | WATCH_ONLY | [source](https://github.com/openai/math/blob/main/history.md) | DEFER |
| F26-CONNES: Жёсткость Конна | P3 | WATCH_ONLY | [source](https://github.com/openai/math/blob/main/history.md) | DEFER |
| F26-QREPEAT: Квантовое параллельное повторение | P3 | WATCH_ONLY | [source](https://github.com/openai/math/blob/main/history.md) | [#797](https://github.com/definitely-stable/Mathlab/issues/797) |
| F26-QLDPC: Explicit Capacity-Achieving Quantum LDPC Codes List Decodable in Near-linear Time | P1 | PRIMARY_METADATA | [source](https://arxiv.org/abs/2609.40313) | [#797](https://github.com/definitely-stable/Mathlab/issues/797) |
| F26-CONTAINERS: Optimal hypergraph container lemma | P0 | EXISTING_LIT | [source](https://doi.org/10.1007/s00493-026-00214-1) | [#251](https://github.com/definitely-stable/Mathlab/issues/251), [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-INDEP: Independent sets in hypergraphs: современные локальные оценки | P0 | WATCH_ONLY | [source](https://arxiv.org/abs/2409.19908) | [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-MATCH: Conflict-free hypergraph matchings | P0 | PRIMARY_METADATA | [source](https://doi.org/10.1112/jlms.12899) | [#792](https://github.com/definitely-stable/Mathlab/issues/792), [#795](https://github.com/definitely-stable/Mathlab/issues/795) |
| F26-WEIGHTED: Supersaturation for Hypergraph-Weighted Independent Sets | P0 | PRIMARY_METADATA | [source](https://arxiv.org/abs/2607.14022) | [#794](https://github.com/definitely-stable/Mathlab/issues/794), [#795](https://github.com/definitely-stable/Mathlab/issues/795) |
| F26-GQ: Primitive flag-transitive generalized quadrangles | P0 | PRIMARY_METADATA | [source](https://arxiv.org/abs/2610.38819) | [#793](https://github.com/definitely-stable/Mathlab/issues/793) |
| F26-ZARANK: Заранкевич / Kővári–Sós–Turán | P0 | CLASSICAL_BASELINE | source audit pending | [#793](https://github.com/definitely-stable/Mathlab/issues/793), [#795](https://github.com/definitely-stable/Mathlab/issues/795) |
| F26-TURAN: Рациональные показатели Турана | P1 | OPEN_PROBLEM | source audit pending | [#95](https://github.com/definitely-stable/Mathlab/issues/95), [#795](https://github.com/definitely-stable/Mathlab/issues/795) |
| F26-BES: Браун–Эрдёш–Шош | P1 | OPEN_PROBLEM | source audit pending | [#793](https://github.com/definitely-stable/Mathlab/issues/793), [#795](https://github.com/definitely-stable/Mathlab/issues/795) |
| F26-BH: B_h / Sidon / cap sets | P1 | CLASSICAL_BASELINE | source audit pending | [#95](https://github.com/definitely-stable/Mathlab/issues/95), [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-PRIMES: Простые близнецы и бинарный Гольдбах | P3 | OPEN_PROBLEM | source audit pending | DEFER |
| F26-COLLATZ: Коллатц | P3 | OPEN_PROBLEM | source audit pending | DEFER |
| F26-EXPECT: Integral vs fractional expectation thresholds | P1 | AUTHOR_CLAIM | [source](https://github.com/openai/math/blob/main/preprints/Integral-and-fractional-expectation-thresholds-are-equivalent-September-23-2026/README.md) | [#792](https://github.com/definitely-stable/Mathlab/issues/792), [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-SPECTRAL: Gram, girth, Moore defect, Weil / Ramanujan | P0 | CLASSICAL_BASELINE | source audit pending | [#793](https://github.com/definitely-stable/Mathlab/issues/793) |
| F26-FOURIER: Конечный Fourier / additive energy / BSG | P0 | CLASSICAL_BASELINE | source audit pending | [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-LLL: Janson, LLL, Moser–Tardos, nibble | P0 | CLASSICAL_BASELINE | source audit pending | [#792](https://github.com/definitely-stable/Mathlab/issues/792), [#794](https://github.com/definitely-stable/Mathlab/issues/794) |
| F26-DYNAMIC: Cell-probe / dynamic lower bounds / proof complexity | P1 | CLASSICAL_BASELINE | source audit pending | [#105](https://github.com/definitely-stable/Mathlab/issues/105), [#223](https://github.com/definitely-stable/Mathlab/issues/223), [#140](https://github.com/definitely-stable/Mathlab/issues/140) |
| F26-RESOURCE: Дробные упаковки, LP/SDP, allocation | P1 | CLASSICAL_BASELINE | source audit pending | [#795](https://github.com/definitely-stable/Mathlab/issues/795), [#105](https://github.com/definitely-stable/Mathlab/issues/105) |
| F26-CSS: CSS, HGP, balanced/lifted products, Tanner codes | P1 | CLASSICAL_BASELINE | source audit pending | [#797](https://github.com/definitely-stable/Mathlab/issues/797) |
| F26-FORMAL: Lean / kernel / proof provenance | P0 | CLASSICAL_BASELINE | source audit pending | [#796](https://github.com/definitely-stable/Mathlab/issues/796), [#793](https://github.com/definitely-stable/Mathlab/issues/793), [#474](https://github.com/definitely-stable/Mathlab/issues/474) |

Для каждой записи JSON содержит предметную область, проверяемый gate и границу применимости. Ни один внешний результат не активирован как предпосылка принятого доказательства.

## Следующая последовательность

A1 — повторная сверка source IDs (DOI/arXiv/alternate identities, включая все открытые IMPORT PR), canonical promotion только после pinned source review, обновить generated indexes штатным research/literature.py --write. Не резервировать новые LIT номера заранее.

A2 — #793: оригинальные Gram/second-walk и дефект Мура. В простом бирегулярном incidence graph girth >=8, A_P=BB^T-d_P I, diagonal (A_P²)_pp=d_P(d_L-1), adjacent (A_P²)_pq=d_L-2, nonadjacent <=d_P. Отдельно dual. Число отсутствующих paths длины 1 или 3 от точки: |L|-d_P-d_P(d_L-1)(d_P-1). Это стандартные локальные следствия, не закрытый T3; нужно связать actual F17 kernel и bad endpoint ledger. Не менять текущий стек #850.

A3 — #792: resilience уже принята, matching consequence есть в merged T1/T2; не повторять доказательство как новую теорему. Проверить `nu <= tau <= 6nu`, фиксированный source packing до независимых GF5 coefficients, probability scope; занести существующее следствие, затем исследовать degree/codegree и дробную упаковку.

A4 — #794: full signed trade CSP; локальные Fourier moments и energy с точным исключением повторений. Для 4/6 events разные uniformities; PFR требует small doubling, LLL требует фактического dependency graph. Не утверждать exponent >12/5 без совместной доказанной конструкции/извлечения. Gate: b4<52/15 и b6<4 на одной конструкции для прежнего alteration, либо отдельный доказанный метод.

A5 — #795: balanced supersaturation, weighted independent sets, codegrees Delta_j, dual certificates. C6 ordinary graph theorem не заменяет source motif mapping. Near-perfect matching не следует из linear resilience alone.

A6 — #797: CSS H_X H_Z^T=0, GF2 vs GF5, check weights и distance, trapping/stopping definitions. Сначала model-preserving reduction или scoped NO-GO.

A7 — #105/#223/#140: арифметические схемы, LP, cell-probe и authenticated physical cost — отдельные модели. Никаких новых совместных нижних границ без priced same-model transcript.

A8 — обзор низкоприоритетных фундаментальных задач, ежегодная переоценка статуса; открытые задачи не используются как теоремы.

## Acceptance

- JSON и index проверяются offline; фиксированный base SHA, уникальные F26 IDs, существующие LIT IDs, явный disposition и отсутствие proof/transfer promotion.
- Проверка библиографии не доказывает мировую теорему. Внешние свежие claims не становятся accepted Mathlab results.
- GitHub-hosted CI; точный head, независимый review, no merge до acceptance. Никаких изменений main, GIO proof stack, ROOT статусов или anti-rediscovery registry.
