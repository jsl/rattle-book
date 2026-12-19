# Adversarial review: Chapter 2 (Meaning as a tree) and Chapter 12 (Down to a model of the machine)

Reviewer checked every Rattle/x86-model claim against Rattle's repository, github.com/anthropics/rattle (paths below are relative to it), the chapters' own `.claims.md`, and web sources for the doubtful history citations. Chapters were not edited.

---

## Chapter 2

### Overall verdict

Chapter 2 is accurate on almost everything it says about Rattle. The `Node`/`Tree` definitions, the `denotation` signature, `prologue`, `choose_nans`, `aborting`, the `perform (await_reply …)` excerpt, `Outcome`, `Run`, `IsFair`, `MayHang`/`in_calls`, the seven-thread fairness test, `Terminates` and `Deadlocked` all match the sources character for character, apart from one silently dropped comment line. Two of the claims doubts check out. `IsFair.to_threads` is exactly weak fairness, relative to the syntactic "runnable" predicate: ∀now ∃later≥now (¬runnable ∨ moves) is □◇(¬enabled ∨ moves). The deadlock argument is also sound: in a `Deadlocked` state, `is_runnable` is false for every id under any `MayHang`, and `missed_writes` of `pauses` is `[]`, so pausing forever is fair and never halts. The history citations all check out. The real weakness is the one the brief pointed at. The nondeterminism table and its quoted `runs_out` (truncated with "…") present running out of room as a property of `reserve` alone. In fact two more operations, `allocate_stack` and `find_thread_local`, can also run out, and Chapter 1 quotes all five cases. Everything else is minor: a few compressions, a fairness quote used for a point it doesn't make, and a missing caveat about where the interpreter departs from the semantics.

### Findings

**F2-1 — major — §2.6, table row "Whether this `reserve` runs out of room | the `reserves` step versus the `exhausts` step", and the excerpt of `runs_out` ending in `...`, followed by "The tree has an ordinary `reserve` node … A thread at that node can take either of two steps".**
- *Problem:* `runs_out` has five cases, not three. The two cut by the ellipsis are `on_world (plain (allocate_stack _ _))` → `stack_overflow` and `on_world (find_thread_local _ _ _)` → `stack_overflow`. So stack storage and thread-local allocation can also be cut off by `exhausts`, at nodes that aren't `reserve` nodes. Read with §2.5 ("every function's tree starts with an `op (reserve for_frame)` node: Chapter 1's 'may always abort' point"), a reader will conclude that only `reserve` can run out. The table also never says that `heap_overflow` is *not* among these: it is an ordinary `abort` that library code executes, so the machine never chooses it. This contradicts Chapter 1, which quotes all five lines (ch01.md:102–107) and makes the stack/heap split its main point (ch01.md:25, 149–150).
- *Evidence:* `rattle/logic/semantics/machine/src/Machine.antt:57–64`; semantics README, "Details and limits": "Only named operations can run out of stack or of room for witness tables: `reserve`, and allocating stack storage or a thread local." `heap_overflow` is an explicit statement, e.g. `rattle/logic/semantics/machine/tests/src/Generics.antt:48` (`abort heap_overflow` after `map_pages`).
- *Fix:* Quote all five lines of `runs_out` without the ellipsis, and change the row to "Whether a `reserve` (frame, scope or tables), a stack allocation or a thread-local lookup runs out of room | `exhausts` versus the ordinary step | `Machine.antt` (`runs_out`)". Add: "The heap is not on this list. `heap_overflow` is an `abort` that library code executes (Chapter 1, §1.5)."

**F2-2 — minor — §2.6 table row "Whether a mapping, remapping or spawn is refused | `remap_pages`'s choice, `spawn_fails`".**
- *Problem:* A *mapping* refusal is the `MemoryChoice` of `map_pages`, `Option ℕ`, where `none` appends `map_refused`. It is not `remap_pages`'s choice. The two also differ in visibility: a refused remap "leaves no event", while a refused map is an event.
- *Evidence:* `logic/semantics/memory/src/Memory.antt:177`; `machine/src/World.antt:68, 108`; semantics README: "A remap may be refused for no reason, which leaves no event."
- *Fix:* "`map_pages`'s `MemoryChoice` (a refusal is a `map_refused` event), `remap_pages`'s choice (a refusal leaves no event), `spawn_fails`".

**F2-3 — minor — §2.11: "A thread runnable only now and then can be passed over every time, as the file says: 'A fair run may still have endless spurious wake-ups, and a wake may pick any sleeper. So a thread can lose the race for a lock forever.'"**
- *Problem:* The quote doesn't illustrate weak fairness. A thread that loses a lock race forever is *asleep without a timeout*, so it is never runnable at all. It starves because `wake`'s choice of sleeper is free (`RequestChoice (wake _ _) = ℕ → ℕ`), and strong fairness over "runnable" wouldn't help either.
- *Evidence:* `machine/src/Fairness.antt` (`is_runnable`, comment on `IsFair`); `machine/src/World.antt:112`.
- *Fix:* Keep the weak-fairness sentence, then add separately: "Fairness also says nothing about *which* sleeper a wake picks, and spurious wake-ups are allowed, so, as the file says, 'a thread can lose the race for a lock forever.'"

**F2-4 — minor — §2.11: "`HasTurn` … In my reading, that is weak fairness."**
- *Problem:* The reading is correct, but "runnable" is not "enabled". A sleeper with a timeout counts as runnable even though `schedules` can't move it while it is asleep, so the only way to meet `HasTurn` is a `wakes_up`. Worth one clause.
- *Evidence:* `Fairness.antt` (`is_runnable`, "A sleeper with a timeout counts, so its timeout has to expire"); `Machine.antt` (`schedules` requires `is_asleep … ≡ false`).
- *Fix:* "…weak fairness, relative to `is_runnable` rather than to 'has an enabled step'."

**F2-5 — minor — §2.4: "[the laws] are … proved from one coinduction principle, `follows_unique`."**
- *Problem:* Only `bind-pure`, `bind_assoc` and `iterate_unfold` use `follows_unique`. `pure-bind`, `fault-bind`, `step-bind` and `trigger-bind` follow from `node-bind`/`node-root`.
- *Evidence:* `trees/src/Proofs/Tree.antt:161–203`.
- *Fix:* "…and the ones about whole trees (`bind-pure`, `bind_assoc`, `iterate_unfold`) are proved from one coinduction principle, `follows_unique`."

**F2-6 — minor — §2.10: "A step lets any awake thread do one thing: choose, reserve, call, return, perform a request, start a system call, spawn, or halt."**
- *Problem:* The list leaves out `exhausts`, the step this chapter's §2.6 depends on, plus `violates`, `misuses_platform`, `cleans_up` and `spawn_fails`.
- *Evidence:* `Machine.antt:75–152`.
- *Fix:* Add "run out of room (`exhausts`), fault on a bad request, free a finished thread's thread locals, or have a spawn refused".

**F2-7 — minor — §2.3 table, row "Choice tree | `Ret` | a one-way invisible branch | `Vis e k` | `Br n k` | an empty branch".**
- *Problem:* Choice trees in the POPL 2023 paper have two kinds of branch, observable (stepping, `BrS`) and invisible (delayed, `BrD`). "`Br n k`" hides that split, and the split is exactly what makes "one-way invisible branch" = `Tau`. The writer's own claims file (#14) flags this row as the least certain.
- *Evidence:* Chappe et al., POPL 2023 (unverified here beyond the general design; check the paper's constructor names).
- *Fix:* Name both kinds: "silent step: a delayed (invisible) branch with one child; choice: a branch node, visible or delayed; undefined/stuck: a branch with no children".

**F2-8 — minor — §2.11: "Lehmann, Pnueli and Stavi (1981) distinguished strengths of fairness … Weak fairness (*justice*) … Strong fairness (*compassion*)".**
- *Problem:* LPS's own terms were *impartiality, justice, fairness*, with "fairness" meaning the strong notion. "Compassion" is Manna and Pnueli's later name. As written, the passage implies LPS used it.
- *Evidence:* Title of the ICALP 1981 paper; Manna–Pnueli's temporal-logic texts.
- *Fix:* "…Weak fairness (LPS's *justice*), strong fairness (their *fairness*, later called *compassion* by Manna and Pnueli)."

**F2-9 — minor — §2.12: "A run that ends `faulted` is more telling: provided the path is one the machine allows … no proof of that program can succeed."**
- *Problem:* The README lists places where the interpreter faults and the semantics would not: "A place past the end of the address space faults at once. The semantics would allow an access of no bytes there." In `Program::compute`, "Reading a pointer as a number faults". The hedge "provided the path is one the machine allows" is right, but the reader should be told where it is known to fail.
- *Evidence:* `compiler/interpreter/README.md`, "Where it differs" and "Computing a constant".
- *Fix:* Add: "The README names a few faults of its own that the semantics lacks, such as an access of no bytes past the end of the address space, so a reported fault still needs checking against the semantics."

**F2-10 — minor — §2.8: "A recursive function's tree contains a call node for itself, not a copy, so it is finite whenever its body is loop-free."**
- *Problem:* (a) `choose ω` nodes branch infinitely, so "finite" should be "has no infinite path". (b) The semantics itself puts loops in some statements with no source loop. A non-additive `fetch` "is a compare-exchange loop … and need never end", so a body with no loops can still denote an infinite tree.
- *Evidence:* semantics README, "Details and limits" (fetch); `trees/src/Node.antt` (`ω`).
- *Fix:* "…so it has no infinite path whenever its body has no loops, including the retry loops that the semantics gives some atomics."

**F2-11 — minor — quoting hygiene.**
- §2.5: the `Builtin` block silently drops the comment line above `spawn` ("The size is what the thread asks of the backend, in bytes, and 0 means the default."). Add `-- …` or restore the line. Source: `denotation/src/Operations.antt:72`.
- §2.12: "Running out of stack before `max_interpreted_call_depth`." The sentence continues ", or of room for tables while a function's terms need fewer than `max_held_types` parts of witnesses." Replace the full stop with "…", or quote it all. Source: `compiler/interpreter/README.md`.

### Checked and found correct (Chapter 2)
- `Node`/`Signature`/`Arity` ("`n + 1` for `fin n`, so never none"), `Tree` header "Choice trees, which may be infinite", `step`, `iterate` comment, `Encoding.antt` header, "The laws of trees. They are all equalities, and none holds by computation." AnTT is Cartesian cubical type theory (`antt/README.md:7`), so the "cubical setting" reading is plausible.
- `denotation` type and its comment on generics; `prologue`; `or_fault`; header "A value of the wrong type faults…"; `trigger (inr (call callee values result)) >>= finish_with …`; `BuiltinAnswer (abort _) = ⊥`; `aborting … absurd`; `foreign` and its comment; `no_foreign_code = node fault`.
- `Platform.antt`: `can_answer` ("such as an error" is in the source's own comment), the `map_refused`/`spawn_refused` comment, `exits`.
- `Machine.antt` header, `Outcome`, `pauses` comment, `ending`, `Deadlocked` comment; `Fairness.antt` `Run`, `IsFair`, `MayHang`, `in_calls`, `Terminates` comment; tests `who_is_runnable` and `pausing_forever_is_unfair`.
- Logic README and semantics README quotes; refinement README ("Since runs can be infinite…", "No thread is starved"); RELATED_WORK credits (Xia, Chappe, Ahrens et al., Lahav, Miri POPL 2026, SplitMix64, Haas).
- Interpreter: SplitMix64 (`choices.rt:12`), `Options::seed` comment (`run.rt:17`), `choose_thread`/`take_turn` comment, `Outcome` variants and "The semantics has only one fault…" (`outcome.rt:44`), six system calls, 100 ns, `--seed` (`compiler/cli/src/arguments.rt:88`).
- History: Scott–Strachey 1971 (PRG-6), Plotkin 1976 / Smyth 1978 powerdomains, Landin 1964, Plotkin 1981 SOS, Kahn STACS 1987, Moggi 1989/1991, Plotkin–Power 2003, Plotkin–Pretnar ESOP 2009, Swierstra JFP 2008, Kiselyov–Ishii 2015, Capretta LMCS 2005, ITrees POPL 2020 (authors correct), Vellvm ICFP 2021, Apt–Plotkin JACM 1986, Lamport TLA 1994, Hoare 1971.

---

## Chapter 12

### Overall verdict

Chapter 12 is careful and well sourced on the x86-model documents. Every one of the headline figures checks out verbatim:
- "more than one result for 9% under `manual` and for at most 0.011% on a named family" (`x86/docs/CLAIM.md:105`)
- 20 cases / 10,000 rounds / once in 200,000 runs (`CLAIM.md:113–114`)
- the parity-flag mutant sentence (`x86-examples/README.md`)
- "at most 4,088 bytes of stack" (`refinement/README.md`)
- the example table (`x86-examples/README.md`)
- the `InterpreterExact` statement (`x86/README.md`)
- A1–A49, L1–L21, U1–U13 (`x86-user/docs/CLAIM.md:33`)
- the Lean/AnTT disclaimers and the line counts (re-measured: 60,964 / 106,612 / 18,489 / 30,404)

The seL4-on-Fox's-ARM-model row is right: Sewell, Myreen and Klein used the Cambridge ARM model via Myreen's decompiler. The K semantics did report bugs in the Intel manual. The serious problem is §12.9's return to the book's central question. It says "Every contract permits these aborts" of the heap's abort, which is false (a limit can ban it) and contradicts Chapter 1. §12.5 calls "wherever the allocator says no" *the* answer, which hides the two ways memory runs out with no refusal at all: stack/table overflow is a free MIR choice, and "MIR itself may abort for lack of heap though Linux has refused nothing". Two smaller overreaches: Strata is credited with finding errors in the Intel manual, and `InterpreterExact` is credited with a role in the runner's evidence that the docs give only to `Reached`. The figure "41 departures" in the review brief doesn't appear in Chapter 12, so there was nothing to check.

### Findings

**F12-1 — critical — §12.9 "Back to running out of memory", layer 1: "In MIR (Chapter 1), any call may abort for lack of stack, and the heap may abort when an allocation fails. Every contract permits these aborts."**
- *Problem:*
  - "Every contract permits these aborts" is false for the heap. A limit on `main` can ban the heap's abort, and that ban reaches `IsVerified`. Stack, table and type overflows are the ones no contract can ban.
  - "Any call" is too narrow. Stack can also run out at `reserve (for_scope _)`, `allocate_stack` and `find_thread_local`, and tables can run out at `reserve for_tables`. Layer 1 leaves tables out even though layer 2 mentions them.
  - "When an allocation fails" blurs the mechanism. `heap_overflow` is an explicit `abort` that library code executes. The machine never chooses it at an allocation. Library code may reach it "though Linux has refused nothing" (for example, when the allocator or a counter is full).
  - The passage contradicts Chapter 1 (ch01.md:89, 150, 164; appA.md:147).
- *Evidence:*
  - Heap abort is bannable: `rattle/logic/README.md:170` ("A limit on `main` reaches `IsVerified` for system calls, panics and the heap's abort") and `:165` ("overflowing a stack, a table or a type can't be [banned]").
  - The five runs-out cases: `Machine.antt:58–64`.
  - Heap abort without a refusal: `compiler/backend/refinement/DETAILS.md:9`.
- *Fix:* "In MIR (Chapter 1), the machine may stop any thread for lack of stack at a frame or scope reservation, a stack allocation or a thread-local lookup, or for lack of room for tables. No contract can rule these out. The heap's abort is different: it is an `abort heap_overflow` that library code executes when Linux refuses a mapping or the allocator gives up, and a limit on `main` can ban it."

**F12-2 — major — §12.5, "Memory is a parameter": "This is the bottom-of-the-stack answer to Chapter 1's question of where memory can run out while the theorem holds: wherever the allocator says no."**
- *Problem:* Presented as *the* answer, this is wrong in a way that matters to the book's motivating question. Memory can run out under the theorem with no allocator refusal at all, in three ways:
  - The executable "may abort for lack of stack at any call, or for lack of room for generic code's tables". That is its own guard, matched by a free `exhausts` choice in MIR.
  - "MIR itself may abort for lack of heap though Linux has refused nothing."
  - The process may be killed when a page can't be brought in (L18; "killed at any time by `SIGKILL`, as when memory runs out").
  
  The allocator covers only Linux's refusals of explicit requests. §12.9 gets closer to the full picture, but this sentence will be quoted on its own.
- *Evidence:* `compiler/backend/refinement/README.md` (Limits, "Overflows"); `DETAILS.md:9`; `x86-model/x86-user/docs/CLAIM.md:280` (L18); `rattle/docs/THREAT_MODEL_DETAILS.md:238`.
- *Fix:* "This is one of the bottom-of-the-stack answers to Chapter 1's question: Linux's refusals happen wherever the allocator says no. The others don't involve the allocator. The executable's stack and table checks may fire at any call, library code may give up on the heap on its own, and the process may be killed when a page can't be brought in (§12.9)."

**F12-3 — major — §12.3, on Strata: "…and found errors in a hand-written specification and in the manual."**
- *Problem:* The Strata paper reports that its learned formulas matched the manually written ones (STOKE's) except for 58 instructions, where the manual *formulas* were wrong. I found no support for Strata finding errors in Intel's manual. The writer's claims file (#17) flags this. The manual-bug finding belongs to the K semantics (Dasgupta et al.), which reported bugs in the Intel manual and in Strata's formulas. The chapter's K sentence is correct.
- *Evidence:* PLDI 2016 abstract (pldi16.sigplan.org event page; MSR publication page); Dasgupta et al. PLDI 2019 (fsl.cs.illinois.edu PDF) and its slides ("12+ bugs reported across the Intel Manual and Strata formulas").
- *Fix:* "…and found errors in 58 instructions' worth of an existing hand-written formalization."

**F12-4 — major — §12.4, "Two theorems matter most…": "`InterpreterExact` says the model's interpreter takes exactly the machine's steps; with the runner's reachability proofs (§12.7), that makes running real programs evidence about the *definition*, not about a separately written simulator."**
- *Problem:* The docs tie the runner to the definition through `Reached` alone, a proof that every state held was reached by `Step`s. `InterpreterExact` plays no stated part:
  - Process runs (`x86-run` without `--boot`) run `x86-user`, whose step "is not the `Step` of `../x86`: no theorem here relates the two". `x86-user` has its own "the interpreter is exact" theorem.
  - In boot mode the default engine is `X86Run/Fast/`, which "caches decoded instructions and translations, and uses the model's own definitions of instructions". The x86 interpreter runs only with `--interpreter`.
  
  So the sentence credits the wrong theorem. The writer's claims file (#29, "least sure" #3) flags this.
- *Evidence:* `x86-model/x86-run/README.md`, "What is proved"; `x86-run/docs/BOOT.md:26, 30`; `x86-user/README.md` (Step not related; Theorems row "the interpreter is exact").
- *Fix:* "`InterpreterExact` says the model's interpreter takes exactly the machine's steps, so an interpreted run is a run of the definition. The runners get the same guarantee another way: their loops carry a `Reached` proof (§12.7), so even the fast engine's states are reachable in the model."

**F12-5 — minor — §12.7, "a certified simulator … a runner bug that took a disallowed step wouldn't type-check. … The C shim … is trusted, as are Lean's compiler and runtime."**
- *Problem:* The trusted list is incomplete. `Run/Main` is trusted to send each request once and hand back replies, signals and file changes, and to start children. So are `Run/Host/Program`, `Run/Words`, `Run/Engine/Vdso` and `Turn`/`State`/`Look`/`Burst`/`Setup` in `Run/Engine`. Children run in separate copies of the runner: "No theorem relates these runs to one in which the children stay in the model."
- *Evidence:* `x86-run/README.md`, "What is trusted" and "What is proved".
- *Fix:* List those components, or write "parts of the runner's own Lean code (listed in its README)", and add the sentence about children.

**F12-6 — minor — §12.7: "Mostly they didn't, because the compared output depends on only a small part of what the model says."**
- *Problem:* The source says "many runs still passed", not that most did.
- *Evidence:* `x86-examples/README.md`, "What a run shows".
- *Fix:* "Many didn't…"

**F12-7 — minor — §12.4 theorem table: "`SubsetMonotone` | A machine restricted to fewer instructions, if never stuck, follows the infinite runs of the larger one".**
- *Problem:* The paraphrase drops the premise "If no device accesses memory".
- *Evidence:* `x86-model/x86/README.md`, Theorems.
- *Fix:* Prefix the row with "If no device accesses memory, …".

**F12-8 — minor — §12.4: "The subset theorems (`SubsetMonotone` here, `SubsetSuffices` for processes) fit how Rattle's backend works…"**
- *Problem:* This is labeled as interpretation, but readers may assume Rattle uses these theorems. It doesn't name either one anywhere (grep of `rattle/` finds no `SubsetSuffices`, `SubsetMonotone` or `isaWithin`). Rattle proves its own `KeepsToSubset`. `x86-user/README.md` also says that carrying `Correct` over to `x86Isa` "is left to the client".
- *Evidence:* `compiler/backend/refinement/linux/specs/Subset.antt:42`; `linux/lemmas/Follows/InSubset.antt`; `x86-user/README.md`.
- *Fix:* Add: "Rattle doesn't invoke these theorems by name. Its backend proves its own `KeepsToSubset` (`linux/specs/Subset.antt`)."

**F12-9 — minor — §12.3: "So the manuals leave about one instruction in eleven with more than one allowed outcome, mostly undefined flags and results. Measuring a specific family pins almost all of them down."**
- *Problem:* "Mostly undefined flags and results" isn't stated in `CLAIM.md`. The passage also drops the qualifications: the sample "leaves out system, far, I/O and segment-prefixed forms", "up to 1.4% of it never completed or was stuck", and "These are lower bounds."
- *Evidence:* `x86/docs/CLAIM.md:105`.
- *Fix:* Drop "mostly undefined flags and results" or mark it as interpretation, and add "on a sample that leaves out system and I/O forms; the authors call these lower bounds."

**F12-10 — minor — §12.2, CLI stack: "a verified microprocessor, an assembler, a compiler for a small language called Piton, and a tiny kernel".**
- *Problem:* Piton is the high-level *assembly* language. The stack's compiler was Young's Micro-Gypsy compiler, which targets Piton, and Moore's Piton assembler/linker targets the FM8502. Bevier's KIT kernel was verified against its own machine and was not integrated with the FM8502.
- *Evidence:* Bevier, Hunt, Moore and Young, JAR 5(4), 1989 (from standard accounts of the stack; not re-fetched).
- *Fix:* "a verified microprocessor (FM8502), an assembler for the high-level assembly language Piton, a compiler from a subset of Gypsy to Piton, and, separately, a small verified kernel (KIT)".

**F12-11 — minor — §12.2: "Goel's thesis work … One paper (Goel et al., FMCAD 2014) … Rattle's `x86/README.md` cites both".**
- *Problem:* The README cites Goel et al. in *Provably Correct Systems* (2017) and FMCAD 2014, not the thesis.
- *Evidence:* `x86-model/x86/README.md`, Related work.
- *Fix:* "Rattle's `x86/README.md` cites the 2017 book chapter and the FMCAD paper".

**F12-12 — minor — §12.5: "`Allocator.any` chooses 'as Linux may.' Other allocators refuse less, or count pages."**
- *Problem:* The README says "`Allocator.any`, `limited` and `grantingUpTo` choose as Linux may". Also, `CLAIM.md` says real Linux "matches no `demandPaged` allocator" (and `limited` is `demandPaged`).
- *Evidence:* `x86-user/README.md`, "The world and the allocator"; `x86-user/docs/CLAIM.md:327`.
- *Fix:* "`Allocator.any`, `limited` and `grantingUpTo` all choose 'as Linux may'. The last two also bound pages, and the claim is made only for `any`."

**F12-13 — minor — §12.7: "(The top-level README's minute estimates differ for some rows.)"**
- *Problem:* Only one row differs: `linux`, 5 minutes in the top-level README against 9 here.
- *Evidence:* `x86-model/README.md`, Demo; `x86-examples/README.md`.
- *Fix:* "(The top-level README gives 5 minutes for `linux`.)"

**F12-14 — minor — §12.9 table, signals row: "A fatal one is the world killing the process: safety holds until death".**
- *Problem:* Safety holds until death only for signals like `SIGKILL` and `SIGTERM`. For some others, such as `SIGQUIT` in a program with threads, it holds "only until the signal is sent".
- *Evidence:* `compiler/backend/refinement/README.md`, Limits, "Signals".
- *Fix:* "…safety holds until death for `SIGKILL` and `SIGTERM`, and only until the signal is sent for some others, such as `SIGQUIT` with threads".

### Checked and found correct (Chapter 12)
- `refinement/README.md`: "carries those contracts down to a process on our model of x86-64 and Linux", "We trust the model … whose Lean version is tested and assumed to match the antt version that we use", the assumptions list, the 4,088-byte vDSO, "We haven't proven this".
- `DETAILS.md:9, 38, 45, 62, 63, 66` quotes (invent, address space, subset, uprobe, `/proc/self/mem`, descriptors 0–2, `NeedsCall`/"may ban all others").
- `THREAT_MODEL.md:33, 35, 41, 67` and `THREAT_MODEL_DETAILS.md:242, 260` quotes.
- `x86-model/README.md` description and the red-teaming sentence; `x86/README.md` claim sentence, glossary, theorem list, related work (Strata 1,795, K 3,155, libLISA, XED, CompCert "stops at assembly", ArchSem, finite interaction trees).
- `Prog`/`Exit`/`Req` (`Machine/Prog.lean:35–47`, `Machine/Request.lean:71–90`); `THEOREMS.md` quotes.
- `CLAIM.md` quotes: Tested/Not free of errors/One-sided/Silent on side channels/False in rare runs, `manual` definition, 9% / 0.011%, test counts, "Never tested: Haswell, Broadwell, small cores and client parts", A45, four narrowings and `withCurrentCode` "chips of both vendors", stock Linux.
- `ERRATA.md` HSE105; `x86-user/README.md` and `CLAIM.md` quotes (interface, world, `Correct`, 6.18.63–66, 50,000 calls, `munlockall`, L18 "killed from outside").
- `x86-run` quarter-million instructions/s, BOOT.md board details; `x86-examples` table, parity-flag sentence, Ubuntu 26.04, Doom hash against a native run (`doom/README.md:7`); `x86-demo` "no inputs" remark.
- `model.bzl` docstring and 64-hex lock sums; AnTT README translation rules and "No check here shows…".
- History: Fox–Myreen ITP 2010; L3/CakeML CPP 2017; seL4 binary verification on the Cambridge (Fox) ARM model, PLDI 2013; Goel FMCAD 2014; Reid FMCAD 2016 / OOPSLA 2017; Sail POPL 2019; Csmith PLDI 2011; K PLDI 2019 (manual bugs: confirmed); Netsem SIGCOMM 2005; SibylFS SOSP 2015; CertiKOS POPL 2015 / OSDI 2016; Ex86 POPL 2022.

---

## Counts

| Chapter | critical | major | minor |
|---|---|---|---|
| ch02 | 0 | 1 | 10 |
| ch12 | 1 | 3 | 10 |

Sources (web): https://pldi16.sigplan.org/event/pldi-2016-papers-stratified-synthesis-automatically-learning-the-x86-64-instruction-set ; https://www.microsoft.com/en-us/research/?p=347765 ; https://fsl.cs.illinois.edu/publications/dasgupta-park-kasampalis-adve-rosu-2019-pldi.pdf ; https://www.cl.cam.ac.uk/~jrh13/spisa19/slides_03.pdf

## Resolution (Chapter 12)

All findings applied after checking the cited sources (`Machine.antt` `runs_out`, `logic/README.md` limit lines, `refinement/README.md`/`DETAILS.md`, `x86-run/README.md`, `BOOT.md`, `x86-user/README.md` and `CLAIM.md`, `x86/README.md`, `x86/docs/CLAIM.md`).

- **F12-1 (critical):** §12.9 "Back to running out of memory" rewritten short and pointed at Chapter 1 §1.5/§1.8. It now says that stack and table room run out as nondeterministic aborts only at `runs_out` operations (reserve for_frame/for_scope/for_tables, allocate_stack, find_thread_local), and that no contract or limit can ban them. A full table cache may count as a stack overflow on any entry or before `main`. `heap_overflow` is an explicit library abort (`out_of_memory` → intrinsic), reached on a Linux refusal or by the allocator's own choice, and a limit on `main` can ban it. Kills are outside.
- **F12-2 (major):** §12.5 now calls the allocator *one* answer and names the others (stack/table checks, the heap giving up on its own, kills). The summary bullet was adjusted to match.
- **F12-3 (major):** Strata now said to have found errors in STOKE's hand-written formulas (58 instructions), not in the manual. The K sentence is unchanged.
- **F12-4 (major):** §12.4 separates `InterpreterExact` (interpreted runs) from the runners' `Reached` proofs. §12.6 notes that boot uses the fast engine by default (`--interpreter` for the interpreter) and that process runs use `x86-user`'s own step.
- **F12-5:** Runner's trusted list now includes its own Lean modules, plus the sentence about child processes.
- **F12-6:** "Many runs didn't."
- **F12-7:** "If no device accesses memory" added.
- **F12-8:** Added that Rattle doesn't invoke the subset theorems and proves its own `KeepsToSubset`.
- **F12-9:** Dropped "mostly undefined flags"; added the sample exclusions and "lower bounds".
- **F12-10:** CLI stack components corrected (FM8502, Piton assembler, Gypsy-subset compiler, KIT separately).
- **F12-11:** Citation now names the 2017 chapter and the FMCAD paper.
- **F12-12:** All three allocators "choose as Linux may"; the claim is for `any`; Linux matches no `demandPaged` allocator.
- **F12-13:** Only `linux` differs (5 minutes).
- **F12-14:** Signals row distinguishes `SIGKILL`/`SIGTERM` (safety until death) from e.g. `SIGQUIT` with threads (until the signal is sent).

## Resolution (Chapter 2)

All findings checked against the sources and applied in `chapters/ch02.md`:

- **F2-1 (major): fixed.** §2.6 now quotes all five `runs_out` cases from `Machine.antt`, including `allocate_stack`, `find_thread_local` and `runs_out _ = none`, and quotes the README sentence naming them. The table row now covers `reserve` (frame, scope, tables), stack allocation and thread-local lookup. A new row and paragraph say the heap is **not** a machine choice: library code executes `abort heap_overflow` (`out_of_memory` → intrinsic `heap_overflow`) when the allocator gives up, consistent with Ch. 1 §1.5. §2.5 no longer implies `reserve for_frame` is the only abort point. The summary is updated.
- **F2-2: fixed.** The refusal row now separates `map_pages`'s `MemoryChoice` (a `map_refused` event, `Memory.antt`), `remap_pages`'s choice (no event) and `spawn_fails`.
- **F2-3: fixed.** The weak-fairness point and the lock-race quote are separated. The text notes that the losing thread is asleep, so no fairness over "runnable" helps.
- **F2-4: fixed.** The text now says "exactly weak fairness, relative to `is_runnable`", with the timeout-sleeper caveat. The hedge is removed, per the reviewer's confirmation.
- **F2-5: fixed.** Node-level laws come from `node-bind`. Only `bind-pure`, `bind_assoc` and `iterate_unfold` use `follows_unique` (checked in `Proofs/Tree.antt`).
- **F2-6: fixed.** The step list adds `exhausts`, faulting on a bad request or system call (`violates`, `misuses_platform`), `cleans_up` and `spawn_fails`.
- **F2-7: fixed.** The choice-trees row and the §2.3 prose name stepping versus delayed branches. The constructor names are hedged. The column is renamed "Undefined or stuck".
- **F2-8: fixed.** The text now gives LPS's own terms (justice / fairness), with "compassion" attributed to Manna and Pnueli.
- **F2-9: fixed.** Added the README's interpreter-only faults (zero-byte access past the address space; reading a pointer as a number in `Program::compute`).
- **F2-10: fixed.** Now reads "no infinite path whenever its body has no loops, including the retry loops the semantics gives some atomics", quoting the README on `fetch`.
- **F2-11: fixed.** Restored the dropped `spawn` comment line in the `Builtin` block, and quoted the full `max_interpreted_call_depth` sentence.
- The deadlock argument is also firmed up (the hedge is removed, and the text notes that `pauses` passes over no write). `ch02.claims.md` has an update section. The prose is now about 5,950 words (excluding code and further reading), within the brief.
