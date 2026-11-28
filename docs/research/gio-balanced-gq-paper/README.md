# Internal review notes for the GQ-B manuscript

The manuscript is *Pair labellings of generalized quadrangles and unavoidable six-term even covers*, dated 28 November 2026 (18 pages). This file records its Mathlab provenance, reproduction steps and review status. The scientific base is commit **f42aa108a2f9e15dadebf5c45fa4923cc435742b**. [Manuscript PDF](paper.pdf) · [TeX](paper.tex) · [BibTeX](references.bib) · [Ancillary scripts](anc/) · [arXiv source archive](arxiv-source.tar.gz) · [arXiv submission sheet](ARXIV-SUBMISSION.md) · [Previous draft, 25 November](third-pass-input/paper.pdf) · [First-pass referee](MANUSCRIPT-REFEREE.md) · [Second-pass referee](SECOND-PASS-REFEREE.md) · [Third-pass referee](THIRD-PASS-REFEREE.md) · [Prior-art audit](PRIOR-ART.md) · [Novelty and sharpness](NOVELTY-AND-SHARPNESS.md) · [T3 and Lean frontier](FRONTIER.md) · [arXiv readiness review](ARXIV-READINESS-REVIEW.md)

The manuscript restates and proves the internally accepted GQ-B theorem from [#793](https://github.com/definitely-stable/Mathlab/issues/793). It includes the proof of each step previously inherited from Branch A: the shared selector, coordinate-return identities, the injection into the mixed incidence counts and the inverse from the six original flag IDs. It uses the ordinary graph supersaturation theorem as a published input with existential constants. [Frozen proof](https://github.com/definitely-stable/Mathlab/blob/f42aa108a2f9e15dadebf5c45fa4923cc435742b/docs/research/GIO-003-GENERALIZED-INCIDENCE.md) · [Internal review on the frozen base](https://github.com/definitely-stable/Mathlab/blob/f42aa108a2f9e15dadebf5c45fa4923cc435742b/docs/research/GIO-003-INTERNAL-REFEREE.md)

## Build and reproduce

From this directory, run:

~~~sh
pdflatex paper && bibtex paper && pdflatex paper && pdflatex paper
python anc/f5_flow_counts.py
python anc/small_gq_checks.py
~~~

The TeX uses `amsart`, `geometry`, standard AMS packages, TikZ, `hyperref` and BibTeX with `amsplain`.

The PDF in this directory was built with `pdflatex` from TeX Live 2025, the release arXiv uses by default. The installation is the final state of 1 March 2026, with LaTeX 2025-11-01, pgf 3.1.11a and hyperref 7.01p. Built from the unpacked archive with the supplied `paper.bbl`, as arXiv does, it gives 18 pages and a log without warnings, overfull or underfull boxes or undefined references. Running `bibtex` instead reproduces `paper.bbl` byte for byte.

`tectonic --untrusted paper.tex` also works. Tectonic 0.17.0 uses a TeX Live 2022 bundle and a XeTeX engine, and it gives the same numbering, the same page for all 50 labels and the same line breaks. The arXiv TeX Live 2025 tree, frozen on 3 August 2025, lies between these two states. All 18 pages were rendered and checked visually.

Both ancillary scripts use only the Python standard library and assert their results. With Python 3.13.17, `f5_flow_counts.py` prints the palette size `51`, the cyclic count `5643` and, over the ten balanced sign patterns, `min=5175` and `sum=53838`. `small_gq_checks.py` builds $W(2)$, $W(3)$, $Q^-(5,2)$ and its dual. It checks the axioms, identity (2.1), Lemma 2.2 and Lemmas 3.1–3.5, computing $\mathcal C_A$ and $\mathcal P_A$ both from the label graph and from the flag sequences of §8 for random labellings and deletion sets. It runs in about 15 seconds. Two deliberate mutations of the script, dropping condition (P3) and swapping $s,t$ in the line-side check of (2.1), make it fail. Appendix A of the paper describes both computations.

[arxiv-source.tar.gz](arxiv-source.tar.gz) contains `paper.tex`, `paper.bbl`, `references.bib` and `anc/`. It was unpacked into an empty directory and built there, and both scripts were run from it.

Reviewed sources (SHA-256):

| File | SHA-256 |
| --- | --- |
| `paper.tex` | `85199325956c8666f3a9e8510e97ea823848228b764b7ee9b8a2a0858f67dd56` |
| `references.bib` | `d0704f473b1e6650183d38ee5ebf87bde6b0b977e11c46bed07aa4cfc0201d2a` |
| `anc/f5_flow_counts.py` | `44b94d2a3c6f9a20f5aa0c7b63cdf593811e0be7221154b724fbb96f4cd2e249` |
| `anc/small_gq_checks.py` | `7d0e185c65f13ac0645003be300dd2c0bb8b178679bc0ffa1e2b05dde884ee71` |
| `arxiv-source.tar.gz` | `15fff0649348f76e5d834e8238078d8c854ff4b22457b10028339790c70b294a` |

Run the following from a checkout or archive of the **scientific base**. These commands operate on the companion evidence, which is already retained in Git.

~~~sh
python -m unittest discover -s research -p 'test_gio_generalized_gq.py'
python research/gio_generalized_gq.py --out gio003-balanced-gq-certificate.json
~~~

Verification for the earlier draft used Python 3.13.17 on a clean Git archive of the frozen research tree. All 22 tests passed. The generated certificate SHA-256 was `906c0b67943190df851628ef7f886a712ff8d3a160c3bfdf0524430df6b38ab4`. The decoded certificate confirmed agreement of the two owner-set enumeration methods on five fixtures and the GF(5) counts `51`, `5643`, and `min=5175`, `sum=53838` over the ten aligned signs. The historical hosted proof and reproducibility gates stay attached to their exact revisions. [PR-head specialist workflow](https://github.com/definitely-stable/Mathlab/actions/runs/45035764917) · [Postmerge main Research](https://github.com/definitely-stable/Mathlab/actions/runs/45036738665)

## Revision of 28 November 2026

The text was rewritten from the 25 November draft following the [arXiv readiness review](ARXIV-READINESS-REVIEW.md). The theorem and the proof strategy are unchanged. Every estimate was rederived, and the constants are now explicit. The source of the previous draft is kept in [third-pass-input](third-pass-input/).

- **Introduction.** The paper now opens with weight-four supports, even covers and the Bondy–Simonovits bound $O(n^{8/3})$. It explains why minimal pair labellings of a balanced quadrangle sit at this order and identifies the label graph with the mixed part of the level-two Kikuchi graph, with $e/v^{4/3}\to2^{-1/3}$. It then states Theorem 1.3, Proposition 1.4 and Corollary 1.5 and gives Figure 1, a comparison with known results and a proof outline.
- **Terminology.** The internal project vocabulary is gone. The paper uses the label graph, separated six-cycles $\mathcal C_A$, separated three-paths $\mathcal P_A$ with projection flags, conflicts and cuts.
- **Structure.** The constants are collected in (5.1). The dense case is in §5, the sparse case in §6, and §7 assembles the proof.
- **Sharpness.** Proposition 1.4 gives exact first moments for uniformly random labellings (§8), which yields the bound $14(st)^3$ in Theorem 1.3(ii).
- **Relations and coefficients.** Corollary 1.5, §9 and Proposition 9.1 treat disjoint signed relations and random coefficients over $\mathbb F_q$. The $\mathbb F_5$ palette counts are reproduced by `anc/f5_flow_counts.py`.
- **Ancillary checks.** Appendix A now describes the self-contained `anc/small_gq_checks.py` and keeps the link to the earlier implementation at the scientific base.
- **Anticipated referee questions.** §10 covers unbalanced quadrangles (Proposition 10.1 and an open question), alphabets larger than the minimum, the two families separately, the coefficients, the size of the constants and other incidence structures. Remark 4.4 explains where balance enters. §1.3 explains why existing supersaturation, rainbow-cycle and even-cover results do not give the theorem directly.
- **Bibliography.** It now has 19 entries, adding sparse parity-check matrices and even covers (Lefmann; Naor–Verstraëte; Feige; Hsieh–Kothari–Mohanty–Munhá Correia–Sudakov), Kikuchi graphs (Guruswami–Kothari–Manohar), rainbow Turán problems (Keevash–Mubayi–Sudakov–Verstraëte; Janzer; Kim–Lee–Liu–Tran) and the flag association scheme of a quadrangle (Colangelo–Monzillo–Siciliano).

| Obligation | What to read and check |
| --- | --- |
| Statement and quantifiers | Read §1.2. In Theorem 1.3 the constants depend only on $b$ and on the constants of Theorem 2.4. The deletion set $Z$ is arbitrary with $\lvert Z\rvert\le\rho_b r^4$. Both alphabets are minimal, and projection paths are always taken in the intact quadrangle. |
| Families and even covers | Read §3. Lemmas 3.1–3.5 cover simplicity, the cycle and path families, the signed relation $\varepsilon$ and monotonicity under deletion. Check Figure 1 against Definition 1.2. |
| Conflicts and cuts | Read §4. Check the conflict bound in Lemma 4.2 and the cut probabilities $4^{-k}$ and $2^{-10}$ in Lemma 4.3. |
| Dense case | Read §5. Check the constants (5.1) and the application of Theorem 2.4 to the trimmed simple graph in Lemma 5.1. |
| Sparse case | Read §6. Check the core (Lemma 6.1), the shared selection and the bounds on $\lVert\Pi_3\rVert$ and $\lVert\Pi_2\rVert$ (Lemma 6.2), the coordinate returns (Lemma 6.3), the endpoint mask (Lemma 6.4) and the interior bound $O(r^{47/8})$ (Lemma 6.5). |
| Assembly | Read §7. Check that $\delta_b$ and $\rho_b$ are fixed before the geometry, the labelling and $Z$. |
| Matching upper bound | Read §8. Check the counts $T_6$ and $T_3$, the normalisations $1/12$ and $1/2$, and that the two label maps are independent. |
| Coefficients | Read §9 and Appendix A. Check that the packing is chosen before the coefficients, the sign patterns in Proposition 9.1, and the output of `anc/f5_flow_counts.py`. |

## Review history of the 25 November draft

The section numbers below refer to the previous draft in [third-pass-input](third-pass-input/).

The independent internal first pass found no fatal gap on the frozen version named in its report. It reproduced the finite-field counts by grouped-edge convolution and checked the flags, projection, deletion and path counts on separately constructed geometries. The draft now gives the full mixed-count reconstruction, states the nonempty host condition for ordinary cycle supersaturation, groups the four interior errors in one bound, and locates the citation for rainbow six-cycles and disjoint triples. The forward-citation audit led to a new paragraph identifying the physical graph as a restriction of the level-two Kikuchi graph. [Referee evidence and replay scripts](MANUSCRIPT-REFEREE.md) · [Forward-citation audit](PRIOR-ART.md#forward-citation-audit--25-november-2026)

The second internal review checked the statement, both degree regimes, the mixed-count estimates, greedy packing and the finite-field consequence. It found no fatal mathematical gap in the reviewed snapshot. The subsequent edits sharpened the abstract, added a proof roadmap, located the additive difference-graph argument in Keevash et al. §3, p. 117, and made the mixed degree sum, separate deletion allowance and ten sign representatives explicit. The revised source was built and all nine pages were checked. The 22 companion tests and the referee’s independent Kikuchi graph and anchored-support script passed on replay. [Second-pass report and frozen input](SECOND-PASS-REFEREE.md)

The manuscript now states the matching upper bound in Theorem 1 and proves it in §5.2 by averaging over independent uniform pair labellings. The same labelling works for all deletion sets because both families shrink under deletion. Together with the uniform lower bound, this fixes the worst-case order at $\Theta_b(r^6)$. The sharpness note contains the detailed first-moment formulas and the finite check of the label counts. [Sharpness note](NOVELTY-AND-SHARPNESS.md)

The third internal review checked the exact current manuscript, with particular attention to adversarially deleted anchors, the mixed-count encoding and the matching upper bound. It found no defect requiring a change to Theorem 1. The report records three local clarity edits and targeted finite checks on a quadrangle and its dual. [Third-pass report](THIRD-PASS-REFEREE.md)

## Submission decision

The revised draft is ready for independent human mathematical review. The forward search and theorem-level comparisons support the narrow resilience claim. Historical priority remains provisional, particularly for work under equivalent terminology outside the inspected sources. A clean TeX and BibTeX build was checked locally. Before promotion to [preprints](../../../preprints/README.md), resolve the human review, check the source package in Linux TeX Live, and settle authorship, licence and the statement on tools used that arXiv policy requires. The repository is public, and Appendix A no longer depends on it, because both checks ship as ancillary files. Since December 2025 a first-time submitter to arXiv Mathematics without earlier arXiv Mathematics papers needs a personal endorsement. The [submission sheet](ARXIV-SUBMISSION.md) lists the remaining steps. F10 proves the degree-product and uniform degree-cap bounds for the priority step of Lemma 2. F11 extends this to two independent global symbol cuts, the joint path survival bound and the six-cycle cut factor. F12 derives owner independence for properly labelled paths and F13 proves the endpoint-moment inequality (6) for the selected adjacency matrix. F14 proves the pointwise sixth-trace inequality. F15 and F16 prove the original owner-set reconstruction and the expected simple six-cycle bound. The [formalization note](FRONTIER.md#f15-and-f16-selected-six-cycle-expectation) records exact revisions and scope. T3 outside true generalized quadrangles and a full Lean proof remain separate research tasks. [arXiv submission guidelines](https://info.arxiv.org/help/submit/index.html) · [arXiv moderation policy](https://info.arxiv.org/help/moderation/index.html)

Mathlab live reporting was unavailable in this session. The report, inputs and executed checks are recorded here. This draft remains local.
