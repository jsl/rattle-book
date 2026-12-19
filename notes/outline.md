# Proposed outline

## Part I: What a proof is about

**1. What a verified program promises.** Partial and total correctness, safety and liveness, and the difference between a *fault* and an *abort*. Refinement as the shape of every compiler theorem. Why running out of stack or heap is allowed by every contract, and how CompCert, CakeML, seL4 and SPARK dealt with the same problem. *(Written below.)*

**2. Meaning as a tree.** MIR's semantics: a function denotes a tree of choices, operations and calls, and its leaves return or fault. Covers denotational and operational semantics, the free-monad idea, interaction trees (Xia et al. 2020) and choice trees (Chappe et al. 2023). Nondeterminism as a way to describe what the implementation is free to choose: addresses, NaN bits, and where a program runs out of room. Why giving a call a meaning without its callee's body makes verification modular.

**3. Memory is bytes, pointers have pasts.** Values and layouts, niches, and provenance on every byte. Covers the C standard's pointer-provenance problem, CompCert's block-based memory model, Rust's Stacked Borrows, Tree Borrows and MiniRust, and Rattle's choice to have *no aliasing model* and move aliasing into the logic. Why "the machine picks addresses" is a strong rule.

**4. Threads and what each one has seen.** Views, races as faults, and why Rattle has no relaxed atomics. Covers Lamport's sequential consistency, x86-TSO (Sewell et al.), C11 and RC11, the out-of-thin-air problem, and how a semantics can avoid the hardest corners by being more conservative than the hardware.

## Part II: The front end

**5. Use it exactly once: linear types.** Weakening and contraction, Girard's linear logic, and the line from Wadler, Clean, typestate, Vault and Cyclone, and session types through Rust's 2015 leak decision, Linear Haskell and Move to Rattle. How the move checker implements it, and six patterns (obligations, exactly-once protocols, capability tokens, give-back-on-failure, kept promises, typestate), with examples the real compiler refused. *(Drafted: see `rattle-book-ch5-linear-types.md`.)*

**6. Generics without copies.** Witness tables versus monomorphization. Covers Haskell's dictionary passing (Wadler & Blott 1989), ML functors, C++ templates, Swift's witness tables and value-witness layouts, Go's GC-shape stenciling, and Rust's monomorphization. Why "verify once, specialize as an optimization" fits verification so well, and why it brings a new kind of abort: a type too large to lay out.

**7. The untrusted borrow checker.** Lexical lifetimes, non-lexical lifetimes, and Polonius. Covers certifying algorithms (McConnell, Mehlhorn, Näher, Schweitzer 2011): a checker that produces *evidence* doesn't need to be trusted. How Rattle turns the borrow checker's answer into a derivation that the logic checks.

**8. From code to goals.** Verification-condition generation from Floyd (1967) and Hoare (1969) to Dijkstra's weakest preconditions, ESC/Java, Boogie, Why3, Dafny, Verus, Prusti and Creusot. Prophecy variables (Abadi & Lamport 1991; RustHorn; RustHornBelt) and Rattle's ghost names. Goals as fields of a record: proof by filling in a struct.

## Part III: The logic

**9. Separation logic and ownership.** Reynolds and O'Hearn (2001–2002), concurrent separation logic, Iris, RustBelt, RefinedRust. Ghost state, invariants, and "assertions depend on what a thread has seen." Why a Rust-like type system already does most of the separation-logic bookkeeping.

**10. Proving that things finish.** Measures and well-founded orders, from Turing's 1949 note and Floyd onward. Fairness. Deadlock-free locks by levels (Leino, Müller, Smans 2010), modular termination (Jacobs et al. 2015), ghost signals (Reinhard & Jacobs 2021). How Rattle's promises, credits and shares turn "eventually" into bookkeeping, and where that stops (servers, IO).

## Part IV: The backend

**11. Proving a compiler versus checking its output.** McCarthy and Painter (1967), Milner and Weyhrauch (1972), CompCert, CakeML, translation validation (Pnueli, Siegel, Singerman 1998; Necula 2000), Alive. Rattle's mix of approaches: proved rewrites, untrusted heuristics, and a final comparison. Why "the heuristics may be clever because nothing they choose can break the theorem" is the main design rule.

**12. Down to a model of the machine.** Formal ISA models (ACL2's x86, Sail, the Arm ASL specifications), stratified synthesis of instruction semantics (Heule et al. 2016), operating-system models, and the gap between a model and real hardware. What "tested, not proved" means at the bottom of the stack.

## Part V: The proof language

**13. Dependent types and the cubical turn.** Martin-Löf type theory, the Calculus of Constructions, Agda, Coq/Rocq and Lean. The problem with equality (function extensionality, quotients), homotopy type theory, the CCHM cubical model, and Cartesian cubical type theory. What AnTT's higher inductive types give a specification writer.

**14. Who checks the checker.** The LCF architecture (Milner 1972), the de Bruijn criterion, Pollack's "How to believe a machine-checked proof" (1998), independent checkers (Lean's arena, MetaCoq, Candle). AnTT's two kernels, its elaborator, its cache, and its public ledger of wrong yeses.

**15. When machines write the proofs.** From the proof-engineering cost of seL4 to proof-writing agents. Why the bottleneck moves to *specifications*, the ways a contract can say less than it seems to, and what a "pit of success" for contracts might look like.

**Appendix A. The trust ledger.** Every trusted component of a Rattle build, on one page.

**Appendix B. Reading a Rattle contract.** Notation, `old`/`new`/`now`, rows, limits and marks.
