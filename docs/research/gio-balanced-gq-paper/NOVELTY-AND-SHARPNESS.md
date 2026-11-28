# Novelty, scope and sharpness of the GQ-B count

25 November 2026. This assessment used the manuscript revision with SHA-256 `866c6246455ca0b3aef003fcf83b71a0fab98157f03e10ce25497d628bb15132` and its [prior-art audit](PRIOR-ART.md). The [current manuscript](paper.tex) incorporates a shorter proof of the matching upper bound in §5.2.

## Novelty and significance

For every sufficiently large finite thick generalized quadrangle of bounded order ratio, Theorem 1 gives a uniform lower bound on the combined number of two specified configurations of six distinct original flags. It permits both injective pair labellings to be chosen arbitrarily and permits deletion of a small fixed fraction of the flags. The first configuration gives a six-cycle with distinct symbols in both coordinates. The second uses a proper three-edge path and its three uniquely determined original projection flags. Preserving and counting those projections is the main use of the source geometry in the bounded-degree branch.

The mixed-coordinate graph is a restriction of the level-two Kikuchi graph. The general Moore bound with an even uniformity applies at the density of the surviving four-element supports and guarantees an even cover of size at most logarithmic in the alphabet size. The six-flag theorem fixes the size and the two forms, gives their multiplicity and specifies the original flags of the projection completion. [Hsieh et al., §3.1](https://arxiv.org/html/2401.11590v2#S3.SS1) · [Bandeira et al., Theorem 1.2](https://arxiv.org/html/2607.14068v1#S1).

Ordinary cycle supersaturation provides the input in the high-degree case. The rainbow condition in proper edge-colourings controls flag owners when owners are used as colours. The two coordinate-injectivity requirements and the projection completion are additional restrictions. The association scheme on flags studies intrinsic incidences. Upper chromatic bounds for generalized quadrangles concern colours on points with no rainbow line. The existing additive supersaturation result for symmetric equations uses a density threshold in an ambient finite group. None of the inspected statements yielded Theorem 1. Historical priority remains provisional. [Jiang–Yepremyan](https://sites.miamioh.edu/jiangt/files/2021/12/supersaturation-cpc.pdf) · [Kim et al.](https://link.springer.com/article/10.1007/s00493-024-00101-7) · [Colangelo et al.](https://arxiv.org/html/2406.03942v1#S2) · [Araujo-Pardo et al.](https://arxiv.org/html/2607.08887v1) · [Frederickson–Yepremyan](https://arxiv.org/html/2610.02177v1#S1).

The order-sharp result below strengthens the case for the article as a contribution to extremal combinatorics in a structured incidence model. The packing is of order the number of original flags, and the coefficient consequence supplies a concrete obstruction to repairing the specified random $\mathbb F_5$ construction by deleting a sublinear number of columns. That consequence uses the stipulated independent coefficient law. A broader mathematical application would require new control of incomplete incidence geometries or a transfer to another support model.

## Matching upper bound for the two configuration families

**Proposition.** Fix the balance bound $b$. For each thick generalized quadrangle in the range of Theorem 1, there exist minimal-alphabet injective pair labellings for which $|\mathcal D_A|+|\mathcal B_A|=O_b(r^6)$ for every set $A$ of surviving flags. Thus under Theorem 1's deletion budget the worst-case count is $\Theta_b(r^6)$ on each sufficiently large geometry. The same labelling realizes the upper bound for every deletion set.

**Proof.** Write $I$ for the full flag set, $N=|I|$, and $v_P,v_L$ for the part sizes. Pick the point and line label maps independently and uniformly among injections into their respective pair alphabets. Write $(x)_j=x(x-1)\cdots(x-j+1)$ and $M(a)=\binom{a}{2}$. For fixed distinct source factors, the ordered list of $j$ pair labels is uniform among the $(M(a))_j$ possibilities.

For $\mathcal D_I$, take an ordered list of six original flags with all six points and all six lines distinct. For one alphabet, the six labels form a simple cycle in the specified order with probability
$$
  p_6(a)=\frac{(a)_6}{(M(a))_6}.
$$
The six distinct corner symbols determine the pairs, and adjacent pair intersections recover them. Realizing this condition on both sides produces the physical cycle, with the same owner order on each side. Each unordered configuration is represented by twelve lists, one per cyclic shift and direction. The number $T_6$ of admissible ordered lists is $N^6(1-O_b(r^{-3}))$. Indeed, sampling six flags independently makes each point marginal uniform on its part and each line marginal uniform on its part by biregularity. A union bound over repeated factors gives an exceptional proportion $O(1/v_P+1/v_L)$. Consequently
$$
  \mathbb E |\mathcal D_I|=\frac{T_6}{12}p_6(a_P)p_6(a_L).
$$

For $\mathcal B_I$, take an ordered triple of path owners and a nonincident pair $(q,\ell)$. The projection $q-m-p-\ell$ fixes the three other flags. The five point factors consist of the three path points, $q$ and $p$. The five line factors consist of the three path lines, $\ell$ and $m$. A candidate can qualify only if the factors are distinct on each side. The labels of the first four factors on each side must form the specified ordered four-cycle, with the endpoint pair last. The remaining pair must avoid its four symbols. Thus the one-side probability is
$$
  p_4^*(a)=\frac{(a)_4\binom{a-4}{2}}{(M(a))_5}.
$$
The four-cycle projections give the proper physical path by taking corners in the specified order. Disjointness of the remaining pairs is exactly the manuscript's label test. Each unordered configuration has two directed representations by the inverse in §1. The number $T_3$ of admissible choices is $N^3v_Pv_L(1-O_b(r^{-2}))$. The fraction of incident $(q,\ell)$ is $1/(st+1)$. For each fixed nonincident pair, a union bound gives $O(1/v_P+1/v_L)$ for repeated factors, using uniform flag marginals and the distinct fixed endpoints of the original projection. Hence
$$
  \mathbb E |\mathcal B_I|=\frac{T_3}{2}p_4^*(a_P)p_4^*(a_L).
$$

Minimality gives $M(a_P)\sim v_P$, $M(a_L)\sim v_L$, and both part sizes are $\Theta_b(r^3)$. Substitution yields
$$
\begin{aligned}
 \mathbb E |\mathcal D_I|
    &= (1+o_b(1))\frac{16}{3}\bigl((s+1)(t+1)\bigr)^3,\\
 \mathbb E |\mathcal B_I|
    &= (1+o_b(1))8(s+1)^2(t+1)^2(st+1).
\end{aligned}
$$
In particular the total expectation is $(40/3+o_b(1))(st)^3=O_b(r^6)$. Some fixed pair of labellings attains at most that expectation. Both configuration families can only shrink upon deletion, since the projections are defined in the original geometry. This proves the proposition.

An internal second derivation verified the counting and the multiplicity factors. A finite check independently enumerated simple cycles on seven alphabet-size and cycle-length combinations and checked both favourable-label formulas. This averaging argument is a companion to the manuscript's uniform lower bound. The expectation's leading constant is an upper bound on the asymptotic minimum in units of $(st)^3$.
