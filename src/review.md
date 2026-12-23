# Appendix C. How this book was checked

> A book about distrust should be checked the way it recommends checking proofs: by someone who didn't write it and is looking for the false yes.

## C.1 How the review was done

AI agents wrote and reviewed this book, directed by Justin Leitgeb ([Who made this book](about.md)). This appendix covers the chapters.

Each chapter was drafted by an agent from [Rattle's repository](https://github.com/anthropics/rattle), earlier unpublished experiments with Rattle (run by agents that Justin directed), and general knowledge. Each writer also kept a list of its own least-certain claims (`chapters/chNN.claims.md`).

Then every chapter went to a **separate reviewer**, another agent, that hadn't written it. The reviewer's brief was to assume every claim was wrong until checked. Reviewers were told to:

- trace every statement about Rattle, AnTT or the x86 model to a file and line in the repository;
- check every verbatim quotation character for character;
- verify history, citations and descriptions of other systems, using the web for the shakiest ones;
- look for reasoning errors: confusing faults with aborts, partial with total correctness, safety with liveness, linear with affine; reversing the direction of refinement; and upgrading "tested" to "proved";
- flag interpretation presented as fact, and contradictions between chapters.

Findings were graded **critical** (a false statement about Rattle or AnTT, or a fabricated quote or citation), **major** (wrong history, an overclaim, broken reasoning) or **minor**. Each finding then went back to its chapter's original writer. Before applying a finding, the writer had to check the evidence. Each review file ends with a resolution section recording, for every finding, whether it was applied, applied differently, or declined and why.

The full reviews are linked below. Each one quotes the offending text, the evidence, and the fix.

## C.2 What was found

| Chapter | Critical | Major | Minor | Review |
|---|---|---|---|---|
| 1. What a verified program promises | 1 | 3 | 12 | [r-ch01-ch05](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch01-ch05.md) |
| 2. Meaning as a tree | 0 | 1 | 10 | [r-ch02-ch12](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch02-ch12.md) |
| 3. Memory is bytes | 0 | 1 | 8 | [r-ch03-ch04](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch03-ch04.md) |
| 4. Threads | 1 | 1 | 8 | [r-ch03-ch04](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch03-ch04.md) |
| 5. Linear types | 0 | 5 | 11 | [r-ch01-ch05](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch01-ch05.md) |
| 6. Generics | 0 | 1 | 12 | [r-ch06-ch07](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch06-ch07.md) |
| 7. The borrow checker | 0 | 1 | 10 | [r-ch06-ch07](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch06-ch07.md) |
| 8. From code to goals | 0 | 1 | 8 | [r-ch08-ch09](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch08-ch09.md) |
| 9. Separation logic | 1 | 4 | 9 | [r-ch08-ch09](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch08-ch09.md) |
| 10. Proving things finish | 0 | 3 | 10 | [r-ch10-ch11](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch10-ch11.md) |
| 11. Verified compilation | 0 | 1 | 10 | [r-ch10-ch11](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch10-ch11.md) |
| 12. The machine model | 1 | 3 | 10 | [r-ch02-ch12](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch02-ch12.md) |
| 13. Cubical type theory | 0 | 1 | 9 | [r-ch13-ch14](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch13-ch14.md) |
| 14. Who checks the checker | 0 | 1 | 10 | [r-ch13-ch14](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch13-ch14.md) |
| 15. When machines write proofs | 1 | 7 | 13 | [r-ch15](https://github.com/jsl/rattle-book/blob/main/src/review/r-ch15.md) |
| A. The trust ledger | 0 | 1 | 14 | [r-appA-appB](https://github.com/jsl/rattle-book/blob/main/src/review/r-appA-appB.md) |
| B. Reading a contract | 0 | 2 | 15 | [r-appA-appB](https://github.com/jsl/rattle-book/blob/main/src/review/r-appA-appB.md) |
| **Total** | **5** | **37** | **179** | |

No reviewer found a fabricated quotation or citation. Across the book, nearly every verbatim quote from the repository matched. The exceptions were a handful of silent truncations, a few quotes attributed to the wrong file, and two paraphrases placed in quotation marks. All of these were corrected.

## C.3 The errors that mattered

**Where memory runs out (Chapters 1, 2, 3, 12, 15).** This is the most instructive error, because it is the question the book set out to answer. The first draft of Chapter 1 said that running out of *heap* was built into MIR's semantics as a nondeterministic abort, just like running out of stack. That is wrong. In `rattle/logic/semantics/machine/src/Machine.antt`, `runs_out` lists only `reserve` (for a frame, a scope or tables), stack allocation and a thread local's first use. Heap exhaustion is an explicit `abort heap_overflow` that *library code* executes: `alloc::out_of_memory` calls the intrinsic, when Linux refuses memory or the allocator gives up. The conclusion survived, since in both cases the overflow is a behavior of the MIR program and refinement carries it to the executable. But the mechanism was wrong, and with it the explanation of why a contract can ban one and not the other.

The same simplification had spread independently into four other chapters (2, 3, 12 and the Afterword of 15), each with its own variant. In Chapter 3, for example, it appeared as a misreading of the machine's memory choices. Every one was caught by a different reviewer working from the source. A related caveat was added in Chapters 1 and 6: a backend's full table cache may surface as a stack overflow at *any* function entry, or before `main`.

**Upgrades from "tested" or "argued" to "proved."** The most common major finding:

- the tables runtime's progress (Chapter 6);
- `omega`'s counterexamples being "checked" (Chapter 8);
- Cavallo–Harper canonicity "covering" AnTT's grammar (Chapter 13);
- the second kernel as an "independent" judge (Chapter 15);
- a final comparison step presented as part of every proved build, when only tests run it (Chapter 11);
- liveness for "the code Rattle compiles", when `IsCorrect` covers only `main`'s contract (Chapter 10).

**Trust misplaced.** Chapter 9 called the front end "untrusted"; the threat model lists it as trusted. Appendix A explained the overflow-at-any-call rule as existing *so that* heuristics could be untrusted. The docs say only the reverse: the optimizer may add overflows because the theorem already allows them.

**Overclaimed experiments.** Chapters 5 and 10 said the lock-token experiment made lock-order mistakes a type error. It doesn't: a caller can still re-enter from the root token. Chapter 5 also said every exit must consume a linear value, but a panic, which aborts without unwinding, is an exception the experiment's own mutants demonstrated. Chapter 15's mutation-testing evidence predated later revisions of the experiment and was updated to match them.

**Interpretations replaced by the source's own mechanism.** Chapter 9 guessed that universe levels replace step-indexing. The source (`logic/ownership/src/Stored/Meaning.antt`) defines ownership as a least solution built by finite-depth unfolding, "not a step index, since running a program doesn't spend it." Chapter 4 left open an apparent contradiction about the x86 mapping. The reviewer settled it from the proved `ThreadsAreCorrect` theorem and the per-function `atomic_access` mapping.

**History.** These included: Strata's errors were in STOKE's formulas, not Intel's manual; the count of x86-TSO departures in the model's notes (42 numbered entries plus a group); "justice" belongs to Lehmann–Pnueli–Stavi; the RustHornBelt ownership claim was backwards; a few author lists and dates. External facts that reviewers *confirmed* include Alive's 8 wrong rules out of 334, Polonius still being nightly-only as of Rust 1.98, ISO/IEC TS 6010:2025, Rust's exposed-provenance APIs stabilizing in 1.84, Go's "instantiation cycle", and Sewell–Myreen–Klein's use of Fox's ARM model.

## C.4 What remains uncertain

- **One unconfirmed source.** The V8 JSON-parser bug cited in Chapter 5 comes from the notes of our earlier experiments. No advisory was found, and the chapter says so.
- **Unpublished proofs.** Several Rattle claims rest on proofs the project hasn't published, notably the proved kernel's model theorem. The book reports them as stated, not as verified.
- **Remaining interpretation.** Each chapter's `claims.md` lists what is left: marked interpretations, inferred goal-naming details, and history written from memory and softened rather than looked up.
- **Not run.** No Rattle program was built or run for the chapters. (The lessons' programs are.) Results described as "observed" come from recorded runs in our experiments, and each says so.
- **Not re-reviewed.** The fixes themselves were checked by the writers against the source, not reviewed a second time by a fresh reviewer.
- **Length.** Several chapters run past the intended length after review added caveats. Accuracy was preferred.

## C.5 What the review teaches

The review reproduced in miniature the book's argument. Writers and reviewers were the same kind of model, so their errors could be correlated. Chapter 14 makes the same point about AnTT's kernel. The heap error shows it: one plausible simplification appeared independently in five chapters. What caught it wasn't a second opinion. It was *the source*: reviewers instructed to find a file and line for every claim, and to treat a claim without one as unsupported. That is the de Bruijn criterion applied to prose. A small, checkable artifact (here, the repository) decides, and fluency counts for nothing.
