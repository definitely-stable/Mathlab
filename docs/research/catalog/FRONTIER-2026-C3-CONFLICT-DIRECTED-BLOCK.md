# C3-conflict-directed-block — exact bounded minimum-change repair

RESEARCH_INPUT. Strict child #910 251a63810eb440b92dc00799cf38e5d815bb1dfa; all three exact-head CI SUCCESS.
Original #910 artifact 16447261122 SHA256 c08e7f5b9c5dd6ae87e794568f242f06ed49045e3f36deeb09aa6d2d213e8794
and ZIP CRC independently rechecked. No sibling/main edits.

## Literal witness branching and minimality

Certified old assignment I, distinct typed weight-four supports. Each
mutable owner has finite nonbaseline replacement domain; keeping I is
always allowed except forced replacements. A state C is a partial map
of changed owners, with all remaining owners at I. Already chosen
values are immutable within this branch. For an old disjoint balanced
2/3 collision, any successful extension of C must change at least one
as-yet unchanged mutable owner in its literal witness, otherwise the
same GF5 equality survives. For a collision involving the new anchor
at a required palette value, same statement holds with anchor locked.
Branch over all residual witness owners and all their replacement
values. Empty residual means no extension. This is complete for
existence under a Hamming budget: any successful final assignment
extending C includes some branch child by witness persistence.
If current assignment satisfies all required conditions, stop.
Depth iteration from number of forced changes to max_changes proves
minimum distance by exhausting each smaller bound, regardless of
branch order. Deduplicate literal changed maps within each bound.
Do not claim lexicographic minimum among minimizers.

For any collection of live witnesses, residual mutable-owner sets
must all be hit. Pairwise disjoint nonempty residual sets require
distinct additional changes. A deterministic greedy disjoint packing
gives certified lower bound (not necessarily maximum packing). Prune
when current changes plus packing size exceeds bound. Keep literal
representatives in trace; never use stale witnesses without rechecking
actual GF5 equality. An empty set proves branch infeasible.

## Exact oracle composition and anchor scope

Delete all changed owners from I; hereditary uniqueness certifies
complement. Insert changed owners, forced first then sorted IDs,
using complete #884 spectra on only certified prefixes. If insertion
fails, map returned literal witness to original IDs, independently
recheck in current full assignment, retain it as reusable nogood.
If all insertions pass, old assignment certified. A cached spectrum
is keyed by exact ordered prefix IDs/coefficients and pivot, so reuse
does not cross assignments. A learned equality may be used at any
state only if still true. No invalid-prefix spectrum call.

Complete #906 unweighted census supplies all anchor signed events.
Precompute baseline events and per-owner incidence lists. At state
C only events touching C can change; evaluate those literally, retain
unaffected baseline target witnesses. Target may be entire palette or
explicit subset (empty means old-only). This is exact satisfaction,
not minimizing mass among all candidates. Final independent #880 full
old verification and #884 full anchored spectrum vs literal census
are mandatory. Distinct supports and checksum separate orders, so
disjoint 2/3 equality avoidance suffices. No global optimum beyond
specified domains, forced values, target and bound. No claim that
every full palette can be repaired within four changes.

## Independently checkable lower-bound certificate

An exhausted round is a finite directed acyclic graph of changed maps.
Every BRANCH node must include all children (exact residual owner
set times all specified alternatives); leaf is either a literal locked
witness or a verified disjoint packing whose cardinality exceeds
remaining budget. Strictly increasing changed count prevents cycles.
Independent checker reconstructs each state and verifies every witness
with dense GF5 sums, validates domain/forced values, checks packing
and branch coverage/reachability, and rejects omitted nodes even if
node counts are adjusted. Thus a negative round can be certified
without trusting spectrum completeness, search caches or the anchored
census; only the literal witness equalities are required. The found
round may stop early; the positive assignment still requires separate
complete #880/#884 gates. Check all smaller exhausted rounds and the
reported solution distance. Mutation tests remove a child and duplicate
a packing member. No assertion about global UNSAT.

## Resource contract and tests

n<=768, d<=84, maximum four changes, explicit 20k node, 128 guard
queries, 200M native guard work, 50M literal event/witness eval and
200k signed-event caps. Caps stop with UNKNOWN and no assignment or
minimum. Census/final verification have their own inherited caps;
exceptions fail closed; actual walltime not claimed. NO_FEASIBLE
only after all bounded rounds exhaust. Receipt includes exact domains,
trace, rounds, guards work, learned literal witnesses, assignment,
verification and independent final 51-bin spectrum.

Two independent atomic swaps require four changes in restricted
domains; verify disjoint packing, locked negative, exact boundary
and resource caps. Random small Cartesian product vs literal subset
sums; initial restricted-domain genuine W33-79 and W38-768 both
qualified minimum two, two CI receipts byte-identical across members
16479090722 and 16478691566. Strengthen final qualification to ALL old
owners and ALL nonbaseline palette replacements (except forced 335=31).
W33-79 two disjoint old witness sets {20,21,23,47,64} and
{26,65,67,70,78}, anchor patterns 25 and 27, prove unrestricted
minimum >=2; construct exactly two changes. W38-768 original forced
335:22->31, witness residual {42,43,336}; search discovers repair
owner without preselecting it. Minimum two conditional on forced value,
all-palette target. Both final assignments compare #909/#910. Full old verification
before/after. No W38-1344 continuation or new ASET exponent.
Independent scientific review required.
