# Adversarial review: Chapters 6 and 7

Reviewer's method: I grepped every quotation in both chapters against Rattle's repository, github.com/anthropics/rattle (paths below are relative to its `rattle/` directory unless noted), read the cited test programs and specs in full (`tests/programs/orders/**`, `tests/programs/owner/pointer/src/lib.rt`, `compiler/borrowck/tests/loans.rt` + `.stderr`, `compiler/borrowck/specs/Loans.antt`, `compiler/borrowck/src/solution.rt`, `logic/typing/src/Loans.antt`, `logic/typing/src/Rules/Escapes.antt`, `compiler/backend/abi/tables/README.md`, the derivation and checker READMEs), and ran the Rust examples through the locally installed **stable rustc 1.98.1 (2026-09-01)**. Web checks: Go's instantiation-cycle check, .NET polymorphic recursion, Sørensen & Glück 1995, the Aeneas papers, Oxide's author list.

Overall the two chapters are accurate. Almost every Rattle quotation is character-for-character correct, and the specific test claims hold up: `orders/app` really does `ensure { result ≡ 19 }` and the arithmetic is right, and `loans.stderr` has an error at 43:12 and none for lines 34–39. The problems are a handful of overclaims and misglosses, listed below.

---

## Chapter 6: Generics without copies

### Verdict

This is a solid chapter. All 40-odd quotations from Rattle docs and sources check out verbatim (the details are under "Verified"), and the `orders` walk-through is correct in every step. One finding is serious. §6.7 says `table_overflow` can happen "nowhere else" than at function entry, `with_witness` and generic `dyn` methods. The very README bullet the chapter quotes goes on to say that a backend may report a full table cache as a stack overflow "on any entry or before `main`", and the tables README says copies behind a `dyn` build tables before `main`. That is exactly the "where can memory run out" question the reader asked, so it needs fixing. The `loose.rt` reading is wrong, though it is hedged. The specializer section slightly overstates "can't cost correctness". The history checks out: Go does reject polymorphic recursion with "instantiation cycle", .NET allows it, and the Sørensen & Glück citation is real. The comparison-table hedge in §6.4 can be mostly removed.

### Findings

**6-1. Major. §6.7 "When tables are built": "So a generic function may abort with `table_overflow` on entry, or where it opens a `dyn` or calls a `dyn`'s generic method, and nowhere else." The same section also says "so that the theorem can say exactly where the `table_overflow` abort may occur."**
- Problem: this overclaims. The quoted README bullet continues: "No theorem says that other code can't meet a full cache: a backend may count that as a stack overflow, on any entry or before `main`." The tables README adds that "The copies behind a `dyn` or a pointer build their tables before `main`, even if they never run … With a small table space, that can overflow at the start", and that "Nothing is proved of when there is room." So running out of table space can end the run at *any* function entry, including in non-generic code, or before `main`. It is reported as `stack_overflow` there, not `table_overflow`. The chapter's own claims file (#39) flags this caveat, but the text leaves it out. It is also the most relevant point for the reader's question about where memory can run out while the theorem still holds.
- Evidence: `logic/semantics/README.md:77`; `compiler/backend/abi/tables/README.md` "Limits" (bullets 1 and 9).
- Fix: after "and nowhere else", add: "…as far as the *`table_overflow` label* goes. The same README adds that 'No theorem says that other code can't meet a full cache: a backend may count that as a stack overflow, on any entry or before `main`', and the tables README notes that copies behind a `dyn` build their tables before `main`. Running out of table space can therefore end any run, at any call, as a `stack_overflow`. That's harmless to the theorem, which already allows a stack overflow at every entry (Chapter 1)." Soften "exactly where" to "where a *generic* operation may report `table_overflow`."

**6-2. Minor (bordering major). §6.10: "`compiler/traits/src/check/loose.rt` … My reading is that this stops a type from having a lawful `Ord` and an unrelated `PartialOrd` that generic code might mix up."**
- Problem: the reading is wrong. "Lawful" and "loose" are two forms of the *same* comparison trait, not `Ord` versus `PartialOrd`. `check_not_lawful` is documented as "Code with only the lawful bound takes the fallback, and would pass over a loose impl." The test `tests/programs/orders/errors/loose.rt` shows a dialect (`std::cmp::PartialEq`, loose) impl for a type that also derives the native lawful `PartialEq`. The compiler refuses it with "this impl applies to some of the same types as `core::lang::rust::traits::impl-LoosePartialEq-for-T`". `library/core/README.md:201` speaks of "`PartialEq`, `PartialOrd`, `Ord` and their loose forms".
- Evidence: `compiler/traits/src/check/loose.rt:4,20`; `tests/programs/orders/errors/loose.rt:8–18` and `loose.stderr:1–5`.
- Fix: "Each comparison trait has a lawful form, whose impls prove their laws, and a *loose* form used by the Rust-compatible dialect (`std::cmp`), which proves nothing. `check/loose.rt` refuses a handwritten loose impl for a type that also has the lawful one, unless both are derived, so that code asking for either gets the same comparison. The test `orders/errors/loose.rt` shows the refused case."

**6-3. Minor. §6.6: "The heuristics can cost speed but not correctness."**
- Problem: this is true of the *theorem*, but the specializer README also says "**A build may fail, abort or not end.** The verdict fails if the specialized program misses a limit." A greedy policy can therefore cost you the verdict, which is not the same as costing speed. Also, "Fuel" is about copy budgets, but the README also notes that a look ahead "takes about a second and 900 MiB" in a bad case.
- Evidence: `compiler/backend/passes/quick-specialize/README.md:51` and the Fuel section.
- Fix: "The heuristics can cost speed, or a build (the verdict fails if the specialized program misses a limit), but never a false theorem."

**6-4. Minor. §6.7 "Tables": the tables README "big ideas" bullet is quoted as "Nobody blocks, and a race wastes no room. Any thread can finish what another began.", followed by "(`RELATED_WORK.md` cites Herlihy's 1991 paper on wait-free synchronization here.)" The next paragraph says the runtime is "proved, and compiled to x86."**
- Problem: the quotation is cut off before "though it first pauses briefly. There are no system calls." Together with the Herlihy aside and "proved", the paragraph suggests a proved wait-free runtime. The same README's Limits section says: "Nothing is proved of progress … only tests show that it ends sooner, and that nobody blocks", and "Nothing is proved of when there is room." This upgrades "tested" to "proved".
- Evidence: `compiler/backend/abi/tables/README.md:12` and "Limits", bullets 1–2.
- Fix: quote the bullet through "pauses briefly", and add: "Its proof covers what the tables contain, not progress or room: the README says that only tests show it ends and that nobody blocks."

**6-5. Minor. §6.9 "What is refused": "and 'A name for a bound whose operation is built in, such as `u8: PartialEq`.'"**
- Problem: the source sentence goes on with "or `E: From<E>`." The chapter cuts it off and puts a period inside the quotation marks, with no ellipsis.
- Evidence: `tests/programs/orders/README.md`, refused list, bullet 4.
- Fix: end the quotation with "`u8: PartialEq` or `E: From<E>`." or put "…" before the closing quote.

**6-6. Minor. §6.5: the `sorted/src/lib.rt` listing is introduced as "Here is a generic sorted pair from the repository's tests".**
- Problem: the listing leaves out `Point`, the default `impl Key for Point` (key 0), the `/// The impl is part of its type.` doc comment and `gap`, and gives no elision marker. §6.9 later relies on both the default impl and `gap`, which the reader has not been shown.
- Evidence: `tests/programs/orders/sorted/src/lib.rt` (full file).
- Fix: add `// …` where code is left out, or include the default impl (4 lines) and `gap`'s signature, since §6.9's arithmetic uses both.

**6-7. Minor. §6.8: "Two trait impls teach the compiler the coercion", after which only `FromSized` is shown.**
- Problem: the second impl in the file is `DerefUnsized`, which supports dereferencing to `RefDyn`, not the coercion. Only `FromSized` (together with the `#[dyn_form(OwnerDyn)]` attribute) is about coercion.
- Evidence: `tests/programs/owner/pointer/src/lib.rt:14–54`.
- Fix: "`#[dyn_form(OwnerDyn)]` names the `dyn` form; a `FromSized` impl teaches the compiler the coercion, and a `DerefUnsized` impl lets `&OwnerDyn` lend a `RefDyn`."

**6-8. Minor. §6.7 "When a type has no layout": "My reading: a function fills its slots as it starts, and needs every local's layout for that."**
- Problem: the tables README says "A function fills its slots on its **first call**." The same README describes the entry failure as "runs out of room as it starts if one of its variables has a type with no layout", which is wording for running out of table space. Meanwhile `logic/guarantees/README.md` and the semantics README tie no-layout to `type_overflow`. Which abort kind the entry failure carries isn't settled by the docs, and "as it starts" applies to the first call.
- Evidence: `compiler/backend/abi/tables/README.md:10` and Limits bullet 6; `logic/semantics/README.md:60,78`.
- Fix: "…a function fills its slots on its first call (tables README), and needs every local's layout for that." Do not state which abort kind the entry failure gets, beyond what the guarantees README says.

**6-9. Minor. §6.4 table and the note under it: "(The Go and .NET entries for polymorphic recursion are my best understanding … see the claims file.)"**
- Problem: this is no longer a problem, and the hedge can mostly go. Go's type checker (`types2/mono.go`) rejects any positive-weight instantiation cycle with the error "instantiation cycle:", so polymorphic recursion is refused because Go statically instantiates. Kennedy & Syme list polymorphic recursion among the CLR design's features, and the JIT handles it on demand. The one caveat is .NET Native AOT, which cannot instantiate unboundedly ahead of time. I couldn't verify its exact behaviour.
- Evidence: Go source `src/go/types/mono.go` (https://go.googlesource.com/go/+/refs/heads/master/src/go/types/mono.go); golang/go issue #65366; Kennedy & Syme, PLDI 2001 (https://www.microsoft.com/en-us/research/publication/design-and-implementation-of-generics-for-the-net-common-language-runtime/).
- Fix: replace the note with "(Go's type checker reports an 'instantiation cycle'; .NET's JIT instantiates on demand, though ahead-of-time compilation with Native AOT can't.)"

**6-10. Minor. §6.6 "Polymorphic recursion": "It is a standard stopping rule in supercompilation and partial evaluation (Turchin's supercompiler, and later Sørensen, Glück and Leuschel)".**
- Problem: Turchin's supercompiler used his own termination criterion (the "Turchin relation" on call stacks), not homeomorphic embedding. Homeomorphic embedding came into supercompilation with Sørensen & Glück (ILPS 1995) and was popularised for online termination by Leuschel (1998). Its use in termination proofs goes back to Dershowitz's term-rewriting work (simplification orderings, 1980s). The Sørensen & Glück citation itself is correct: ILPS 1995, MIT Press, pp. 465–479.
- Evidence: https://researchr.org/publication/SorensenG95; https://bibtex.github.io/ILPS-1995-SorensenG.html.
- Fix: "…a standard stopping rule in term rewriting (Dershowitz) and, since Sørensen and Glück (1995) and Leuschel (1998), in supercompilation and partial evaluation."

**6-11. Minor. §6.4 Rust: "A `dyn` method may not itself be generic (the trait must be 'dyn compatible' …)".**
- Problem: this is imprecise. A trait with a generic method can still be dyn-compatible if that method has `where Self: Sized`. The method is then simply not callable through `dyn`.
- Fix: "…a generic method can't be called through a `dyn` (it must be excluded with `where Self: Sized`, or the trait isn't 'dyn compatible')…"

**6-12. Minor (unmarked interpretation). §6.9: "Its design combines the last three answers."**
- Problem: this is the author's synthesis, but it reads as a statement about Rattle. `RELATED_WORK.md` cites three of the works, without claiming to combine three approaches.
- Fix: "In my reading, its design combines…"

**6-13. Minor. §6.1: "One of the costs is a fifth kind of abort, `type_overflow`, which Chapter 1 listed".**
- Problem: Chapter 1's table lists `type_overflow` fourth and `table_overflow` fifth, and *both* come from generics. "A fifth kind" reads as if `type_overflow` were the fifth and the only one from generics.
- Fix: "Two of the five kinds of abort that Chapter 1 listed, `type_overflow` and `table_overflow`, are costs of this design, and this chapter explains them."

### Verified (no action needed)
- All GUIDE, REFERENCE, semantics, statements, guarantees, optimize, quick-specialize, tables, traits, core and orders README quotations, plus the source-comment quotations (`embedding.rt`, `lib.rt`, `orphans.rt`, `named.rt`, `unmixed.rt`, `Syntax.antt` `GenericArg`/`with_witness`/`AbortKind`). One exception: the case of "a goal lists what it uses" (the source capitalises "A"), which is harmless.
- `builds_tables f = ltb 0 (f.generics.parameter_count + length f.generics.terms)`: `logic/semantics/denotation/src/Tables.antt:23–24`.
- `orders/app` returns 19 by `ensures`. across ByX gives a gap of 9−2 = 7. `Reversed<ByY>` gives keys a = 254 and b = 252, so the low element is b, with y = 3. The default key is 0, so the low element is a, with x = 9. `app/proofs/` exists (`Guarantee.antt`, `Lib.antt`). The program was not built.
- `OwnerDyn` fields, the `FromSized` impl (verbatim) and `Drop` using `size_of_hidden`/`align_of_hidden`.
- REFERENCE.md:448 gives the default depth 128 and "about 85 calls". That matches 256/3.
- Rust's monomorphization recursion limit was confirmed with rustc 1.98.1: "reached the recursion limit while instantiating `f::<Vec<Vec<…>>>`".
- Swift VWT/PWT, Strachey, Girard, Reynolds, Milner, Wadler–Blott, Kaes, Jones, MacQueen, Kennedy–Syme, GJ, Mitchell–Plotkin, Mycroft, Henglein/KTU, Bird–Meertens, Hinze–Paterson, the coherence citations and RFC 1023/2451 are all consistent with my knowledge. The specific titles and venues listed in the claims file look right.

---

## Chapter 7: The untrusted borrow checker

### Verdict

This is also a strong chapter. Every README, spec and threat-model quotation I checked is verbatim. The `loans.rt` and `loans.stderr` claims are correct: line 34's `returned_on_one_path` has no expected error, and `bad_returned_on_both` expects "this is assigned while it is borrowed" at 43:12. The `Loans.antt` listing is exact. I ran the Rust side on stable rustc 1.98.1 (September 2026). It rejects `returned_on_one_path` (E0506) and `get_default` (E0499) and accepts `v.push(v.len())`, which confirms that NLL, not Polonius, is still what stable Rust uses. The hedge in §7.3 can therefore be made firm. The main problems are small misglosses of Rattle: the direction of the `Reaches` atom is reversed, the wrong rustc error is named, and "four inductive definitions" should be three. There are also some loose citations (Aeneas, Oxide, LCF). The "untrusted" argument is presented faithfully, including the closure exception and the unproved-build caveat. No fabricated quotations were found.

### Findings

**7-1. Major. §7.4 "Origins in the answer": "`Reaches` (something the caller's lifetimes outlive)".**
- Problem: the direction is reversed. The doc comment says: "In a generic function, an origin that **outlives** one of the caller's lifetimes but equals none has this in place of `Call`. It may end with anything that all such lifetimes end with." The origin outlives a caller lifetime, not the other way round. The gloss of `Call` also leaves out "and the type parameters outlive it".
- Evidence: `compiler/borrowck/src/solution.rt:44–54`.
- Fix: "`Call` (lasts for the call, and the type parameters outlive it), `Reaches` (in a generic function, for an origin that outlives one of the caller's lifetimes without equalling any), `Parameter` (one of the caller's lifetimes), and `Local` (one loan's own lifetime)."

**7-2. Minor. §7.1: "So the write conflicts with the loan, and rustc reports a second mutable borrow."**
- Problem: rustc reports an *assignment to a borrowed place*, not a second mutable borrow. Stable rustc 1.98.1 gives `error[E0506]: cannot assign to `p.a` because it is borrowed … returning this value requires that `p.a` is borrowed for `'1``. (The `get_default` comment in §7.3 is correct: that one is E0499.)
- Evidence: I ran rustc 1.98.1 (48a229cea 2026-09-01) with `--edition 2021` on the chapter's exact function.
- Fix: "…and rustc reports E0506, 'cannot assign to `p.a` because it is borrowed'." Optionally add that this was checked with rustc 1.98.1.

**7-3. Minor. §7.3: "As far as I know, NLL was still the default in stable Rust when this was written."**
- Problem: this can be stated firmly. Stable rustc 1.98.1 (2026-09-01) rejects both `returned_on_one_path` and problem case #3, and `-Zpolonius` is nightly-only ("the option `Z` is only accepted on the nightly compiler"). Separately, the chapter describes Polonius as the `datafrog` engine. The current in-rustc effort (the "polonius alpha" location-sensitive analysis behind `-Zpolonius=next`) is a reimplementation inside rustc, not the Datalog engine. That is my own knowledge and unverified for late 2026.
- Fix: "As of Rust 1.98 (September 2026), stable Rust still uses NLL: both examples above are rejected, and Polonius is available only on nightly."

**7-4. Minor. §7.4: "That's the whole idea, in four inductive definitions and one line."**
- Problem: `Loans.antt` has one record (`Facts`) and three inductive types (`IsHeldBy`, `IsAlive`, `IsOut`), plus the `IsRespected` abbreviation.
- Evidence: `compiler/borrowck/specs/Loans.antt`.
- Fix: "…in three inductive definitions and one line."

**7-5. Minor. Further reading: "S. Ho, A. Fromherz and J. Protzenko, work on Aeneas and a symbolic semantics for sound borrow checking (ICFP 2022 and later)", and §7.5 "a published soundness proof for its borrow-checking approach".**
- Problem: the 2022 Aeneas paper is by Ho and Protzenko only. Fromherz joined for the 2024 paper. The body-text claim is correct: the 2024 paper proves LLBC's symbolic semantics sound with respect to a low-level, CompCert-style model, so it really is a soundness proof for a borrow checker.
- Evidence: https://arxiv.org/abs/2404.02680; https://icfp24.sigplan.org/details/icfp-2024-papers/17/Sound-Borrow-Checking-for-Rust-via-Symbolic-Semantics; https://www.microsoft.com/en-us/research/publication/aeneas-rust-verification-by-functional-translation/
- Fix: "S. Ho and J. Protzenko, 'Aeneas: Rust Verification by Functional Translation,' ICFP 2022; S. Ho, A. Fromherz and J. Protzenko, 'Sound Borrow-Checking for Rust via Symbolic Semantics,' ICFP 2024."

**7-6. Minor. Further reading: "A. Weiss, O. Gierczak, D. Patterson and A. Ahmed, 'Oxide: The Essence of Rust,' 2019".**
- Problem: arXiv 1903.00982 v1 (March 2019) lists Weiss, Patterson, **Nicholas D. Matsakis** and Ahmed. Gierczak appears in later revisions (v4, October 2021). The author list given pairs with the wrong year.
- Evidence: https://arxiv.org/abs/1903.00982
- Fix: "A. Weiss, D. Patterson, N. D. Matsakis and A. Ahmed, 'Oxide: The Essence of Rust,' arXiv:1903.00982, 2019 (revised 2021 with O. Gierczak)." Before printing, check the author list on the version you cite.

**7-7. Minor. §7.5: "Robin Milner's LCF (Stanford LCF, 1972, then Edinburgh LCF later in the 1970s) made 'theorem' an abstract type in ML".**
- Problem: as written, this credits the abstract `thm` type to Stanford LCF. ML and the abstract theorem type were introduced in *Edinburgh* LCF. Stanford LCF stored proofs and had no ML.
- Fix: "Stanford LCF (1972) was an interactive checker; Edinburgh LCF (late 1970s) introduced ML and made 'theorem' an abstract type whose only constructors were the inference rules."

**7-8. Minor (unmarked interpretation / overreach). §7.5, last line: "But a production borrow checker whose answers are re-checked by a proved checker is, as far as I know, unusual. Rattle is one."**
- Problem: "production" is the author's characterization and isn't supported by the docs. Rattle is a research or experimental compiler, and its own `THREAT_MODEL` limits what it claims.
- Fix: "…a borrow checker for a full Rust-like language whose every answer is re-checked by a proved checker is, as far as I know, unusual. Rattle has one."

**7-9. Minor. §7.10: "Splitting borrow checking into untrusted inference and trusted checking is what Tofte and Talpin did in 1994: inference produced annotations, and a type system with a soundness proof accepted them."**
- Problem: this overstates the analogy. Tofte–Talpin proved region inference sound once, as a translation. The ML Kit did not re-check each program's annotations with an independent checker. The analogy holds at the level of "inference vs a sound type system", not "untrusted producer plus a per-run checker", and the chapter goes on to say that Rattle differs in exactly this respect.
- Fix: "…is foreshadowed by Tofte and Talpin (1994), where inference produced annotations for a type system with a soundness proof, though the ML Kit trusted its inference rather than re-checking each result."

**7-10. Minor. §7.9 "Two-phase borrows": "Rattle keeps that (the test `two_phases` passes)".**
- Problem: nobody ran it. The claim is that `loans.stderr` expects no error for line 24. Say so, to match the honesty of §7.1.
- Evidence: `compiler/borrowck/tests/loans.rt:24,26`; `loans.stderr:58` (error only at line 26).
- Fix: "(the test file expects no error for `two_phases`, and one for `bad_write_while_reserved`)."

**7-11. Minor. §7.9 lenient list: "In my reading, a panic doesn't run destructors on its way out".**
- Problem: this isn't merely a reading. The guide's section "Panics abort" (`docs/GUIDE.md:234`) and REFERENCE "A panic aborts" (`docs/REFERENCE.md:436`) state it.
- Fix: "Panics abort in Rattle (`GUIDE.md`, 'Panics abort'), so the checker never considers unwinding edges…"

### Verified (no action needed)
- `loans.rt:34–45` matches the chapter, apart from the omitted `#[derive(Clone, Copy)]` and the added comment. `loans.stderr:85–90` has "this is assigned while it is borrowed" at 43:12 with the borrow at 42:13, and there is no error for lines 34–39.
- Every borrowck README quotation (opening, big ideas 1, 3, 4 and 7, the corner cases including 2,048, guards, dead arms, pinning, `for<'a>`, two-phase, "Nothing unwinds", Ids, Ill-formed input). The `is_brief` doc comment, including "Most loans are like that." (`src/loans.rt:85–86`).
- `specs/Loans.antt` is reproduced exactly (`Facts`, `foreseen`, `IsRespected`). `specs/Allows.antt` header: "What each function may do beyond its bounds' methods. The longest path that it is in decides."
- Derivation README: opening, the chooser comment, "no rule" list incl. "Returning a loan on only one path…", "Everything else … tested, and not proved", false-goal examples, "a bug in the compiler". Checker README: opening, "The state is the lemmas' own", "The steps give the code", "Values are apart from ownership", "A type is a number", "flags are never combined".
- `logic/typing/README.md` bullets 1, 2, 3 and 5; `logic/typing/src/Loans.antt` (`Marks` fields; `node … (left right behind)`); `Rules/Escapes.antt` header; `solution.rt` `given` doc comment, "An origin ends with the first of its atoms."
- `logic/README.md:37,38,233` (ghost names, delayed sharing, "end lifetimes only in stack order", "`typing` supersedes").
- `THREAT_MODEL.md:17,22,29`; `THREAT_MODEL_DETAILS.md:232` (closure exception), `:350–355` (unproved-build section).
- Top-level `README.md:96`: "our borrow checker follows Polonius" and Pinned Places. `RELATED_WORK.md:129,164`.
- External: RFC 2094 problem case #3; Polonius blog April 2018, `datafrog`, location-insensitive pre-pass; Tofte–Talpin; Cyclone PLDI 2002 authors; McConnell–Mehlhorn–Näher–Schweitzer, *Computer Science Review* 5(2), 2011, and its witness examples; Blum–Kannan; Necula–Lee; TAL; Boutin TACS 1997; RustBelt; RustHornBelt PLDI 2022; #25860. All are consistent with my knowledge, and I found no contradiction.

---

## Cross-chapter notes
- **Chapter 1, §1.x (line 110): "Nothing else is on the list."** This is about `runs_out`, and it is literally true of MIR's `runs_out`. But Chapter 1, like 6-1, should carry the README's caveat that a full table cache may surface as `stack_overflow` at any entry or before `main`. Otherwise the reader's question ("where can memory run out but the theorem still hold?") gets an answer that is too narrow.
- Chapter 7's "the rule Chapter 11 finds in the backend: 'the heuristics may be clever…'" is quoted from `outline.md`, not from a Rattle doc. Make sure Chapter 11 actually contains that sentence, or drop the quotation marks.
- Chapter 5's statement that a linear leak falsifies no theorem (ch05:238) agrees with Chapter 7's table row. No contradiction.

## Counts

| Chapter | Critical | Major | Minor |
|---|---|---|---|
| 6 | 0 | 1 | 12 |
| 7 | 0 | 1 | 10 |

## Resolution (Chapter 7)

- **7-1 (Major), `Reaches` direction:** Applied. The gloss now reads "in a generic function, for an origin that outlives one of the caller's lifetimes without equalling any", and `Call` gains "and the type parameters outlive it", per `solution.rt:44–54`.
- **7-2, rustc wording:** Applied. §7.1 now cites E0506 "cannot assign to `p.a` because it is borrowed", attributed to the reviewer's rustc 1.98.1 run.
- **7-3, Polonius status:** Applied. Stated firmly: as of Rust 1.98 (September 2026), stable Rust uses NLL, rejects both examples, and has Polonius only on nightly. Also notes that later work moved to a reimplementation inside rustc.
- **7-4, "four inductive definitions":** Applied, as "one record of facts, three inductive definitions and one line."
- **7-5, Aeneas citations:** Applied in Further reading (Ho & Protzenko ICFP 2022; Ho, Fromherz & Protzenko ICFP 2024). The §7.5 body now names the 2024 paper and what it proves.
- **7-6, Oxide authors:** Applied, as Weiss, Patterson, N. D. Matsakis, Ahmed, arXiv:1903.00982, 2019, revised 2021 with Gierczak.
- **7-7, LCF sentence:** Applied. Stanford LCF is now an interactive checker; Edinburgh LCF introduced ML and the abstract theorem type.
- **7-8, "production":** Applied, as "a borrow checker for a full Rust-like language whose every answer is re-checked by a proved checker … Rattle has one."
- **7-9, Tofte–Talpin analogy:** Applied. Now "foreshadowed", and states that the ML Kit trusted its inference and didn't re-check each result.
- **7-10, `two_phases` "passes":** Applied. It now says the test file expects no error for `two_phases` and one for `bad_write_while_reserved`.
- **7-11, panics:** Applied. Now sourced to `docs/GUIDE.md` "Panics abort" and no longer marked as a reading. Added to Further reading.
- **Cross-chapter note, Chapter 11 quote:** Applied differently. `ch11.md` doesn't contain "the heuristics may be clever…". I replaced it with a pointer to Chapter 11 and the verified sentence "No choice can make code wrong." from `compiler/backend/passes/quick-specialize/README.md:29`, which Chapter 11 also quotes.

## Resolution (Chapter 6)

- **6-1 (major): applied.** "Exactly where" is gone; §6.7 now says MIR fixes where a *generic* operation may report `table_overflow`. After the list of places there is a new paragraph. It quotes "No theorem says that other code can't meet a full cache…" from the semantics README, and the tables README on copies behind a `dyn` building tables before `main`. It says a full cache can end any run, at any entry or before `main`, as a stack overflow, which the theorem already allows (Ch. 1 §1.5). The summary bullet is updated to match.
- **6-2: applied.** I checked `check/loose.rt` (lines 4 and 20), `orders/errors/loose.rt` and `.stderr`, and `library/core/README.md:201`. §6.10 now explains lawful and loose as the native and dialect forms of the same comparison trait, and cites the refused test. I left out "unless both are derived" because I didn't verify it.
- **6-3: applied.** The sentence now says the heuristics can cost speed or a build, quoting the specializer README, but can't make the theorem false.
- **6-4: applied.** The bullet is quoted through "pauses briefly". "Proved" is gone from the runtime sentence, which now says the proof covers what the tables contain and not progress or room, quoting the README's Limits.
- **6-5: applied.** The quote now ends with "or `E: From<E>`."
- **6-6: applied.** The listing now includes the default `impl Key for Point` (key 0). The intro says `Point` and `gap` are left out, and a `// …` comment marks where `gap` was removed.
- **6-7: applied.** The text now says the attribute names the `dyn` form, `FromSized` teaches the coercion, and `DerefUnsized` (not shown) lends a `RefDyn`.
- **6-8: applied.** The text now says "on its first call", and that the docs don't settle which abort kind the entry failure reports.
- **6-9: applied.** The hedge note is replaced with the confirmed Go and .NET behaviour, plus the Native AOT caveat, marked as unchecked.
- **6-10: applied.** Turchin is removed. The text now credits Dershowitz (term rewriting) and Sørensen & Glück 1995 / Leuschel 1998 (supercompilation), and Leuschel 1998 is added to further reading.
- **6-11: applied.** The Rust sentence now mentions `where Self: Sized`.
- **6-12: applied.** The sentence is now marked "In my reading".
- **6-13: applied.** §6.1 now names both `type_overflow` and `table_overflow` as costs of this design.
