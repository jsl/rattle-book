# Adversarial review: Chapters 10 and 11

How I checked: I extracted every quoted string and blockquote in both chapters and searched for each one in a whitespace-normalised corpus of Rattle's repository, github.com/anthropics/rattle (`.md`, `.rt`, `.antt`, `.sh`, NOTICE files), with comment markers stripped. Then I read every cited source file by hand. **Every verbatim Rattle quote in both chapters was found in the repository, apart from ordinary trimming at the ends.** I found no fabricated quotes. The problems are in interpretation, overclaims and a few omitted caveats. I web-checked the history items that looked shakiest (Alive's figures, Turing 1949, "bound function"). The rest I checked against my own knowledge, and I say "unverified" where that applies.

---

## Chapter 10: Proving that things finish

### Findings

**10-1. Major: §10.5 "Weak fairness is a design choice, and it shows". The weak-vs-strong reasoning is wrong.**
- *Location:* §10.5: "the comment above the record says outright that a thread can lose the race for a lock forever. That is exactly what weak fairness permits and strong fairness forbids." Also: "A thread waiting for a lock that is free every so often … Weak fairness doesn't promise it will ever get the lock. Strong fairness does." And the conclusion that the TAS/ticket split is a weak-fairness effect.
- *Problem:* Reading `to_threads` as weak fairness relative to `is_runnable` is right. The justification is a conflation, though. `IsFair` is *process* fairness: it promises that a thread *takes steps*, and says nothing about which *action* succeeds. In `Fifo/Starving.antt` the starving `main` is spinning, so it is runnable all the time and it *does* move. Each move just reads the word while it is held. A *strongly* fair scheduler at the thread level allows exactly the same run. A futex sleeper that wakes spuriously also moves each time it is woken. "Losing the race forever" is ruled out only by strong fairness on the *acquire action* (TLA's `SF` on the lock-taking step), not by strong fairness on threads. So the comment in `Fairness.antt` does not show that the assumption is weak rather than strong. It shows that fairness is about threads, not actions. The TAS-versus-ticket contrast would survive under strong thread fairness too.
- *Evidence:* `rattle/logic/semantics/machine/src/Fairness.antt` (`HasTurn`, `IsFair`, `is_runnable`, about l.58–85). `rattle/logic/contracts/tests/src/Threads/Fifo/Starving.antt` l.4–6 ("it always looks while the lock is held"). Its theorem `starves : (sleeps : Bool) → Lasso …` (l.103) is a fair run in which `main` keeps stepping.
- *Fix:* Keep "In my reading, `to_threads` is weak fairness relative to `is_runnable`." Replace the next two sentences with: "More important than weak versus strong is *what* is treated fairly: threads, not actions. A spinning or repeatedly woken thread keeps getting turns, so it is treated fairly, yet it may lose every race for the lock. Ruling that out would take strong fairness on the lock-taking step itself, which no real scheduler provides." Fix the lock example in "Why threads need an assumption" to match: the distinction you describe there is action-level WF versus SF.

**10-2. Major: §10.6 "A lighter alternative: levels as types" overstates the author's concurrency experiment and contradicts Chapter 5.**
- *Location:* "lock levels as linear capability tokens, so a wrong order is a type error" and "It proves that a *model* of a lock hierarchy is acyclic and uses types to keep callers on it."
- *Problem:* The types do not keep callers in order. `enter_root()` is public and mints a `Level0` at any time, and every `acquire_*` takes its token by *shared borrow*. So `l2 = acquire_hub_root(&l0); l1 = acquire_app(&l0);` compiles: it takes level 1 while holding level 2. Only the particular misuse in the bad-lock-order program (passing `&Level2` where `&Level1` is expected) is a type error. Chapter 5 (ch05.md l.322–324) says exactly this ("That is less than 'lock order is enforced'… calling `acquire_app(&l0)` *after* `acquire_hub(&l1)` compiles"). So the two chapters contradict each other. Also, `no_lock_cycle` is a lemma about the spec function `lock_path` over naturals, not about the tokens or the code. The `HeldLock` API checks order *at run time* (it returns `None ↔ valid_edge ≡ false`), not by type. The facts the chapter reports (proved, 0 axioms, levels rise, no threads) do match the experiment's status notes.
- *Evidence:* the concurrency experiment's source (public `enter_root`, `acquire_app(_held: &Level0) -> Level1`; `acquire_lock` returns `Option`), its specs (`lock_path`), its status notes ("acquire_* returns None ↔ valid_edge ≡ false") and its bad-lock-order program.
- *Fix:* "…lock levels as capability tokens, so *some* wrong orders are type errors (the experiment's `bad_lock_order.rt` is refused). Tokens can be minted and are only borrowed, so others compile (Chapter 5 gives one). Its lemma `no_lock_cycle` shows that the *specification's* order on levels has no cycles. It has no threads or mutexes and is not a deadlock-freedom theorem."

**10-3. Major: §10.1 overclaims what Rattle proves for compiled code.**
- *Location:* "Rattle is unusual in proving both kinds of liveness for the code it compiles".
- *Problem:* For compiled crates, `IsCorrect` covers only `main`'s contract. The per-call termination guarantee "`statements` doesn't state it yet". Whole-program termination needs a total `main`, which can do no IO. Most of the chapter's concurrency results are handwritten MIR tests. §10.12 says all of this, but the opening sentence upgrades it.
- *Evidence:* `rattle/logic/README.md` l.141 ("`statements` doesn't state it yet"). `rattle/docs/GUIDE.md` l.250. Chapter §10.12 "Which theorem".
- *Fix:* "Rattle's logic can state and prove both kinds of liveness. For compiled programs, the compiler's theorem gives termination and deadlock freedom when `main` is total, which rules out IO. Most of the finer results in this chapter are handwritten tests."

**10-4. Minor: §10.4 says the CycleCode knots are "exactly" Landin's knot.**
- *Location:* "Rattle's termination tests … include two knots of exactly this kind".
- *Problem:* You define Landin's knot as a closure stored in a *mutable cell*. Neither test uses mutable state. One is cross-crate recursion through a trait impl. The other is self-application, `f(f)`, the untyped-λ/Y-combinator route. The test's own header says only "neither has a loop or a function that names itself."
- *Evidence:* `rattle/logic/contracts/tests/src/Termination/CycleCode.antt` l.4–9.
- *Fix:* "…include two relatives of the knot, recursion with no recursive function: one through generics across crates and one through a function type that takes itself."

**10-5. Minor, unmarked interpretation: §10.4 says the knot is "caught at the link".**
- *Location:* "The cycle has to be caught when they are put together" and "The knot is caught at the link, the first point where the logic sees both crates."
- *Problem:* `Cycles.antt` proves that the programs don't terminate, so *by the soundness of `link`* no pair of proofs can exist. That is a semantic impossibility, not a check that fires at link time. Given `run`'s interface (an unknown `Cost`), the later crate's `job` most likely cannot supply a falling measure in its *own* proof. In that case the failure happens before linking.
- *Evidence:* `Termination/Cycles.antt` l.4–5. `logic/sep/src/Cost.antt` l.6–7.
- *Fix:* "`link`'s theorem means the two crates can't both be proved. Which proof fails isn't stated. Most likely the later crate's, since `run`'s interface gives no measure that `job` could exceed."

**10-6. Minor: §10.3 "What a measure is". The order is not just "being a subtree", and the tree is not a plain Brouwer tree.**
- *Location:* "This is a *Brouwer tree*… The order is 'being a subtree,' closed under transitivity."
- *Problem:* `Measure` has a fourth constructor, `at_depth`. The order `≺` is `Below ByDepth`, which also falls by `shallower` depth steps between leaves, and has `none_below`. So it is a subtree order *plus* the depth order. §10.4 later says this, but §10.3's sentence is wrong as written.
- *Evidence:* `rattle/logic/triples/src/Measure.antt` l.27–62.
- *Fix:* "…a Brouwer-style tree, extended with a `Depth` label. The order is 'below in the tree', or a step to a shallower depth, closed under transitivity."

**10-7. Minor: §10.5 says Rattle's tests make the TAS result "a failed proof".**
- *Location:* "Rattle's tests make that a theorem and a failed proof."
- *Problem:* It is stronger than that. `Starving.antt` *proves* that there is a fair run in which `main` starves (`starves : … Lasso …`), so no proof can exist.
- *Fix:* "…make that a theorem for the ticket lock and a proved starving fair run for the test-and-set lock."

**10-8. Minor: §10.6 "returns 200 on every fair run" is too strong.**
- *Location:* "Its claim is that it returns 200 on every fair run, and so never deadlocks."
- *Problem:* A total claim allows abort (out of stack, out of heap), and an abort counts as ending. The claim is: on every fair run it ends, and if it returns, it returns 200.
- *Evidence:* `Fairness.antt` (`Terminates`: "An abort or a fault counts as ending"). `logic/README.md` "What `IsCorrect` doesn't say".
- *Fix:* "…every fair run ends, by returning 200 or by an abort such as running out of memory, so it never deadlocks."

**10-9. Minor: Lineage is presented as the author's own when the repo cites it.**
- *Location:* §10.7–10.8, §10.12, and claims #28 ("the docs don't cite Reinhard & Jacobs… Leino et al., Jacobs et al.").
- *Problem:* `RELATED_WORK.md` explicitly cites Jacobs–Bošnački–Kuiper ("measures that cross modules and callbacks"), Leino–Müller–Smans ("obligations with levels"), Hamin–Jacobs ("the test of a bounded channel") and Reinhard–Jacobs ("termination of busy waiting under a fair scheduler"). It also cites Lahav et al., *Making Weak Memory Models Fair*, for "fairness to writes", which is the source of `to_writes`. The chapter's lineage claims are supported, but should be attributed to the repo, not called the author's inference. The rule in §10.7 is called "Kobayashi's and Jacobs's", while the repo credits obligations with levels to Leino–Müller–Smans.
- *Evidence:* `rattle/RELATED_WORK.md` l.86, l.109–112.
- *Fix:* Cite `RELATED_WORK.md` in §10.4, §10.6–10.8 and §10.11 (the channel test follows Hamin–Jacobs), and cite Lahav et al. for `to_writes` in §10.5. Call the waiting rule "the rule of Leino–Müller–Smans, Kobayashi and Jacobs".

**10-10. Minor, cross-chapter: who coined "justice".**
- *Location:* §10.5: "Weak fairness (Manna and Pnueli's *justice*)".
- *Problem:* Chapter 2 (l.386) says, correctly, that "justice" is Lehmann–Pnueli–Stavi's term, and that their "fairness" was later called "compassion" by Manna–Pnueli. Chapter 10 credits "justice" to Manna–Pnueli.
- *Fix:* "Weak fairness (Lehmann, Pnueli and Stavi's *justice*)" and "Strong fairness (their *fairness*; Manna and Pnueli's *compassion*)".

**10-11. Minor: The Turing reconstruction is stated as fact.**
- *Location:* §10.2: "He expressed that quantity as an ordinal… because the routine has nested loops. When an outer counter goes down…"
- *Problem:* Claims file #1 says the explanation is the author's reconstruction, but the text gives no hedge. That Turing used an ordinal-valued decreasing quantity is commonly reported. I could not confirm the exact form online (unverified).
- *Fix:* Add "(my reconstruction of why)" or cite Morris & Jones 1984 for the ordinal.

**10-12. Minor, unverified: §10.2 "bound function".**
- *Location:* "Dijkstra's *A Discipline of Programming* (1976) made this 'bound function' part of every loop's development."
- *Problem:* The term "bound function" is most associated with Gries, *The Science of Programming* (1981). I couldn't confirm that Dijkstra's 1976 book uses that phrase. Dijkstra's rule uses an integer function t bounding the iterations.
- *Fix:* "…Dijkstra's *A Discipline of Programming* (1976) made such a function part of every loop's development; Gries (1981) called it the *bound function*."

**10-13. Minor: §10.7 MayAwait snippet is presented as complete.**
- *Problem:* It shows one of three equations. The other two are `MayAwait owes no_milestone = ⊥` and `MayAwait owes _ = Unit`. Readers aren't told it's an excerpt.
- *Evidence:* `rattle/logic/triples/src/Obligations.antt` (`MayAwait`).
- *Fix:* Add `-- …` or one sentence saying it's the first clause.

Checked and correct: `MayLock`/`lock_limit` reading. `MayLock (some level) l = MayTake level l = suc level < l`, and `MayLock none = ⊥` (`library/std/specs/Concurrency/Mutex.antt` l.37–39, `logic/descriptions/src/Locking.antt` l.31–32). `EndsWithin` requires `AllFrom lock_limit it.owes`, so a held lock caps the limit, which matches "taking a lock lowers the limit". You could say "level + 1 < limit": the heap counts as 0 and a mutex as its level + 1 (`library/core/README.md` l.25). `main`'s 2^32 is correct (`compiler/proving/statements/README.md` l.485–487). Also checked and correct: `Account`, `Stage`, `Futex`, `MayDetach`, the `endless` and `counter` programs, the `promised` measure and the `sleep-ends` goal, `Condvar::wait`'s requirement, the `promise.rt` API, and the channel figures and limits. History checked by knowledge and correct: Floyd 1967, Dershowitz–Manna 1979, Lee–Jones–Ben-Amram POPL 2001, Podelski–Rybalchenko LICS 2004, Cook et al. PLDI 2006, LPS ICALP 1981, Lamport TOPLAS 1994, Coffman et al. 1971, Havender 1968, Leino–Müller–Smans ESOP 2010, Jacobs–Bošnački–Kuiper ECOOP 2015, Kobayashi CONCUR 2006, Hamin–Jacobs ESOP 2018, Reinhard–Jacobs CAV 2021, Boström–Müller ECOOP 2015, Boyland SAS 2003, Spies et al. PLDI 2021.

### Verdict, Chapter 10

The chapter is accurate on Rattle's code: every quote checks out, and the reading of accounts, levels, credits, promises and running shares is faithful, with careful "my reading" labels. Three things need fixing. First, the explanation of fairness conflates weak versus strong with thread versus action fairness, and that matters because the chapter builds its TAS-versus-ticket story on it. Second, the "levels as types" paragraph overstates what the experiment's types enforce, and it contradicts Chapter 5. Third, the opening sentence claims liveness proofs "for the code it compiles", which §10.12 itself walks back. The history is mostly sound. Credit the repo's own `RELATED_WORK.md` citations, and align the "justice" attribution with Chapter 2.

---

## Chapter 11: Proving a compiler versus checking its output

### Findings

**11-1. Major: §11.8 layers 3–4. `executable_from` is test-only and its contract assumes `IsRewrite`, so "nothing that went to disk is trusted" is overstated.**
- *Location:* "For O3 a crate at a time, `build/src/steps.rt` ends the chain" and "layers 3 and 4 are a certifying wrapper around everything that passes between processes and files. Nothing that went to disk and came back is trusted."
- *Problem:* (a) The build README says "**Only tests run `executable_from`, the last step of a build in steps.**" The chapter presents it as the end of a real proved build. (b) Its contract is conditional: `Every IsRewrite rewrites.now → …`. The function does not check `IsRewrite`. It is a hypothesis, discharged only where the rewriter's proof is in scope. A `Rewrite` read back from disk would have to be *trusted* to meet it. What the README says needn't be trusted is "hints, plans and object files", not rewrites. The whole-program O3 build does end in "link and compare", so the compare-step claim stands for that path.
- *Evidence:* `rattle/compiler/backend/build/README.md` ("Only tests run `executable_from`"; "so hints, plans and object files needn't be trusted"). `build/src/steps.rt` l.120–152.
- *Fix:* After the code block, add: "Only tests run this crate-at-a-time path. The ordinary O3 build optimizes the whole program as one run and ends in the same comparison." Replace the last sentence of the "In my reading" paragraph with: "Hints, plans and object files need not be trusted. A rewrite's `IsRewrite` comes from the rewriter's proof, and `executable_from` assumes it rather than checking it."

**11-2. Minor: §11.11 omits the caveat that the agents' backend runs were on earlier versions.**
- *Location:* "AI agents 'built thousands more programs unoptimized, with fuel and at O3, and compared the three runs... None whose behavior is defined gave two results.'"
- *Problem:* The same paragraph of the threat model ends: "The agents' runs were on earlier versions of this compiler." The section also says "Every search has found something, so expect more."
- *Evidence:* `rattle/docs/THREAT_MODEL_DETAILS.md` l.381 and the paragraph after the list.
- *Fix:* Add "(on earlier versions of the compiler, the threat model notes)".

**11-3. Minor: §11.11. The "echoes Csmith" comparison is loose.**
- *Location:* "That echoes Csmith's result for CompCert: the bugs live in the unverified front end."
- *Problem:* The December audit was a reading audit, not differential random testing. It also found about ten bugs in foreign-code support and "over a dozen more ways for a contract to mislead", not only front-end bugs.
- *Fix:* "…along with about ten in foreign-code support and more ways for a contract to mislead. As with Csmith and CompCert, the verified part held and the unverified parts did not."

**11-4. Minor: §11.3 truncates the refinement README's scope sentence.**
- *Location:* "the refinement README says it 'only applies to programs whose MIR can't fault, which is what verifying a program establishes.'"
- *Problem:* The sentence continues: "and it doesn't cover programs with foreign code." That is a material scope limit.
- *Evidence:* `rattle/compiler/backend/refinement/README.md` l.9.
- *Fix:* Quote the full sentence.

**11-5. Minor: §11.12 stage 1 leaves out the bootstrap README's own caveat.**
- *Location:* "…'a simple backend' that 'is verified against the same theorem as the main compiler, and AnTT checks its proof directly.'"
- *Problem:* The next sentence in the README is "That theorem assumes that the reference's MIR never faults, which we don't prove." The reference front end is also listed as trusted and unverified.
- *Evidence:* `rattle/bootstrap/README.md` l.18 and l.26–29.
- *Fix:* Add the sentence, and add "the reference front end, which is not verified" to the trust list in the "doesn't show" paragraph.

**11-6. Minor: §11.13 omits two qualifiers on the recheck path.**
- *Problem:* (a) The from-source sequence "Each step has passed, but with other scripts in place of Bazel and `listing.sh`", and "These commands use no sandbox." (b) Besides AnTT, the backend proof, the definitions and the scripts, `build/verified` also rests on the claim, its specs, `types/`, `Result.antt`, and the front end's source (step 4). The chapter's "rests on AnTT, the stage-1 backend's proof, the trusted definitions and the scripts" is incomplete.
- *Evidence:* `rattle/bootstrap/recheck/README.md` ("From source…", step table, "What is trusted").
- *Fix:* Add both qualifiers, and widen the trust list or say "among other things".

**11-7. Minor: §11.12 punctuation.**
- *Location:* "(a different front end and backend, in a different language), In my reading, …"
- *Fix:* Use a full stop.

**11-8. Minor: §11.1 and §11.2 date CompCert's hybrid to "around 2010".**
- *Location:* "The modern answer, which CompCert reached around 2010…" and "CompCert's register allocator, since Rideau and Leroy's 2010 paper…".
- *Problem:* CompCert used a posteriori validation from the start: the 2006 and 2009 papers already compute the graph coloring in untrusted OCaml and check it in Coq. Rideau–Leroy 2010 extended validation to the whole allocation, including spilling. That design entered the released CompCert later, in 2.x (unverified on the exact release). Tristan–Leroy's validators were research prototypes, and not all of them shipped in CompCert.
- *Fix:* "…which CompCert used from the start for graph coloring and extended over 2008–2013 (Tristan–Leroy's validators; Rideau–Leroy's validation of whole register allocation)." Note that the Tristan–Leroy validators were experimental.

**11-9. Minor: §11.5 hedges Alive's figure when it can be stated exactly.**
- *Location:* "found several wrong ones (eight, by my recollection of the paper)".
- *Problem:* The figure is correct. The PLDI 2015 abstract says "more than 300" optimizations translated and "eight of them were wrong", and the body gives 334.
- *Evidence:* Lopes et al., PLDI 2015 (https://users.cs.utah.edu/~regehr/papers/pldi15.pdf). Cornell CS6120 summary (https://cs.cornell.edu/courses/cs6120/2019fa/blog/alive).
- *Fix:* "Translating 334 of InstCombine's rules, the authors found eight wrong ones."

**11-10. Minor: §11.12 dates Thompson's lecture to 1984.**
- *Location:* "Ken Thompson's 1984 Turing Award lecture".
- *Problem:* It was the 1983 Turing Award, delivered in 1983 and published in CACM 27(8), August 1984.
- *Fix:* "Ken Thompson's Turing Award lecture (1983; published 1984)".

**11-11. Minor: §11.6. The `give_up` ladder leaves out its conditions.**
- *Problem:* Claims #26 notes this already. In an O3 build, copies are given up only on `UnusableCopy`, and empty statics only on a `Link` error. "Making atomics plain" is the optimization being *given up* (`removes_atomics`), and as written it can read as a step taken.
- *Evidence:* `rattle/compiler/backend/build/src/config.rt` l.186–221.
- *Fix:* "An O3 build stops using copies (if a copy was unusable), stops emptying unused statics (after a link error), keeps its atomics, and finally gives up its rewrites."

Checked and correct: all Rattle quotes, including `compare.rt`'s opening, the `build` excerpt and doc comment, the `executable_from` contract, the fuel paragraph, "No choice can make code wrong", "Fuel and policy aren't trusted", `IsVersion`/`IsCodeOf`/`Follows`, the `Pass` and `Derived` constructors, `AreDerived`, `optimizing_composes`, "Removing storage doesn't fit", "three wrong copies", the waves/determinism text, the profile text, the threat model's note on the dev build and address space, the interface README big ideas, the passes README, the O3 fallback list, the `Unproved` sentence, the NOTICE origin (Cranelift is in the top-level NOTICE), the stage table, the BACKEND.md hints, the recheck steps, the 35 min / 16 cores / 33 GB figure (correctly scoped to "the last step"), `Claim {0, 0}`, "a hostile stage 1…", and the `verified` claim. History checked by knowledge and correct: McCarthy–Painter 1967 (AMS PSAM 19), Milner–Weyhrauch 1972 (Machine Intelligence 7, LCF; the "partly checked" hedge is appropriate), Morris POPL 1973, Bevier–Hunt–Moore–Young JAR 1989, Leroy POPL 2006 / JAR 2009, Jourdan–Pottier–Leroy ESOP 2012, Csmith PLDI 2011 (as characterized), CakeML POPL 2014 and Tan et al. ICFP 2016, Vellvm POPL 2012, Zakowski et al. ICFP 2021, Compositional CompCert POPL 2015, CompCertO PLDI 2021, Pnueli–Siegel–Singerman TACAS 1998 (Signal→C), Necula PLDI 2000, Sewell–Myreen–Klein PLDI 2013, Lee et al. PLDI 2017, Alive2 PLDI 2021, McConnell et al. 2011, Wheeler ACSAC 2005 / 2009 dissertation (title correct). The chapter's argument that the fixpoint is not DDC is sound.

### Verdict, Chapter 11

This is a strong, accurate chapter. Every quote is genuine, and the certified-versus-certifying framing matches the repository's own language. The bootstrap discussion is properly sceptical: it says the stage 4/5 fixpoint is consistency, not Wheeler-style independence, and that the shipped `rattle` binary is unverified. The one substantive error is in §11.8. It presents `executable_from` as the end of a proved build, when the README says only tests run it, and it says "nothing that went to disk is trusted", when that function *assumes* `IsRewrite`. The other findings are omitted caveats that the source states next to the quoted text (foreign code, earlier compiler versions, the reference MIR never faulting, the recheck's script and sandbox qualifiers) and small history slips (CompCert's validation dates back to 2006; Thompson's lecture year). Alive's "eight" is correct and can lose its hedge.

---

## Counts

| Chapter | Critical | Major | Minor |
|---|---|---|---|
| 10 | 0 | 3 | 10 |
| 11 | 0 | 1 | 10 |

## Resolution (Chapter 11)

All eleven findings checked against the sources and applied in `chapters/ch11.md`:

- **11-1 (major), applied.** §11.8 now says the whole-program O3 build (the ordinary one) ends in the comparison ("Link and compare"). It quotes "Only tests run `executable_from`…", and notes that the contract *assumes* `Every IsRewrite rewrites` rather than checking it, so a `Rewrite` read back from disk would have to be trusted. "Nothing that went to disk… is trusted" is replaced by the README's own list: "hints, plans and object files needn't be trusted."
- **11-2, applied.** Added "(on earlier versions of the compiler, the threat model notes)".
- **11-3, applied.** Added the foreign-code bugs and the misleading-contract findings. Noted that the audit was a reading, not differential testing. The Csmith comparison is softened to "the pattern resembles", and the "expect more" sentence is quoted.
- **11-4, applied.** The refinement README sentence is quoted in full, including the foreign-code exclusion.
- **11-5, applied.** Added "That theorem assumes that the reference's MIR never faults, which we don't prove." Added "the reference front end, which is not verified" to the trust list.
- **11-6, applied.** Added "other scripts in place of Bazel and `listing.sh`" and "no sandbox". The `build/verified` trust list is widened ("among other things… the claim with its specs and `types/`, `Result.antt`, the front end's source").
- **11-7, applied.** Punctuation fixed.
- **11-8, applied.** CompCert's a posteriori validation of graph coloring is now dated to the 2006 paper. Rideau–Leroy is described as extending it to the whole allocation. Tristan–Leroy's validators are marked as research prototypes, not all of which shipped.
- **11-9, applied.** "Translating 334 of InstCombine's rules, the authors found eight wrong ones" (hedge removed). `ch11.claims.md` #1 is now resolved.
- **11-10, applied.** "Turing Award lecture (1983; published 1984)".
- **11-11, applied.** The `give_up` ladder now states its conditions (copies only if unusable, statics only after a link error), and says the atomics optimization is given up rather than performed.

Small cuts elsewhere (a profile-tool aside, the fair-queueing credit, a sentence on determinism) keep the body near the 6,500-word ceiling.

## Resolution (Chapter 10)

All findings were checked against the cited sources and applied to `chapters/ch10.md`. The claims file `chapters/ch10.claims.md` was updated to match.

- **10-1 (major), fairness.** Agreed. §10.5 now says that `to_threads` is weak fairness *to threads* relative to `is_runnable`, and that what is treated fairly (threads, not actions) matters more than weak versus strong. A spinning or repeatedly woken thread keeps getting turns but can lose every race. Even strong thread fairness allows that, and only strong fairness on the acquire action would rule it out. The WF/SF lock example is now explicitly about the action "acquire the lock", and it contrasts that with fairness to threads. The section heading is now "Fairness to threads, not to actions". The text notes that the starving `main` is runnable and keeps moving. The Herlihy–Shavit paragraph now says "under fairness to threads (weak or strong)". The summary bullet was rewritten to match.
- **10-2 (major), lock tokens.** Agreed, after checking `src/lib.rt` (public `enter_root`, borrowing `acquire_*`), `specs/Lib.antt` (`lock_path`) and Chapter 5 l.324. The text now says *some* wrong orders are type errors (`bad_lock_order.rt`), gives the `acquire_app(&l0)`-after-`acquire_hub_root(&l0)` counterexample, says `no_lock_cycle` concerns the spec function `lock_path`, and says `HeldLock` checks order at run time. It points to Chapter 5, Pattern 3.
- **10-3 (major), overclaim.** Agreed. §10.1 now separates what the logic can prove from what the compiler's theorem gives a compiled program: termination and deadlock freedom with a total `main`, so no IO. It also says that many results are handwritten tests.
- **10-4.** Applied. The `CycleCode` programs are now "relatives of the knot", quoting the test header, with no mutable cell. One is cross-crate trait recursion and the other is self-application.
- **10-5.** Applied. The text now says that `link`'s soundness means the two crates can't both be proved, that which proof fails isn't stated, and that it is most likely the later crate's (marked as interpretation).
- **10-6.** Applied. "Brouwer-style tree extended with a `Depth` label". The order is below-in-tree or a shallower-depth step.
- **10-7.** Applied. The test-and-set result is now described as a proved fair starving run (`starves`).
- **10-8.** Applied. The counter claim now reads "every fair run ends, by returning 200 or by an abort".
- **10-9.** Agreed, and confirmed `rattle/RELATED_WORK.md` l.86 and l.109–112. Jacobs–Bošnački–Kuiper (§10.4), Leino–Müller–Smans (§10.6–10.7), Reinhard–Jacobs (§10.8), Hamin–Jacobs (§10.11) and Lahav et al. for `to_writes` (§10.5) are now attributed to the repo. While checking, I also found that `RELATED_WORK.md` cites *Nola* for "no later modality", so the step-index remark in §10.12 now cites it too. The waiting rule is now "of Leino, Müller and Smans, Kobayashi and Jacobs". Claims #28 was corrected.
- **10-10.** Applied. *Justice* and *fairness* are now credited to Lehmann–Pnueli–Stavi, and *compassion* to Manna–Pnueli, matching Chapter 2.
- **10-11.** Applied. The ordinal is now "commonly reported" (see Morris & Jones), and the nested-loop explanation is marked "my reconstruction".
- **10-12.** Applied. The idea is credited to Dijkstra 1976 and the name *bound function* to Gries 1981, which was added to further reading.
- **10-13.** Applied. The `MayAwait` excerpt is now labelled as the first of three equations, with `-- …`.
- **Length.** The fixes added text, so I compressed other passages to keep the chapter near BRIEF.md's limit: the language table is now a paragraph, and the Coffman/Havender, ghost-signal, `Owing` and IO paragraphs are shorter. That is about 6,600 words of prose, excluding code. No Rattle claim was dropped except the `OneCall.antt` aside, which is still in further reading.
