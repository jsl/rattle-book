# Claims to check: Appendices A and B

Confidence: H = quoted or closely paraphrased from the named file; M = inferred from the docs; L = my own interpretation or background knowledge.

## Appendix A

| # | Claim | Confidence | Where from / why unsure |
|---|---|---|---|
| A1 | AnTT's main kernel had "at least five wrong answers … after it landed, at least four of them proofs of false", all mended | H/M | `THREAT_MODEL_DETAILS.md` ("How it has been tested") says "at least five … at least four"; `antt/docs/overview.md` says "five from the trunk, four of them proofs of ⊥; all are mended". The counts may change, since the soundness record is live |
| A2 | Two kernel faults were 32-bit wraparounds needing tens of GiB | H | Both docs; `THREAT_MODEL_DETAILS.md` says "about 50 GiB" for one |
| A3 | "Over 130" elaborator misreadings reached trunk | H | `THREAT_MODEL_DETAILS.md`; `overview.md` says 139 |
| A4 | Line counts in A.3 (17,238; 8,233; 5,453; 18,601; 50,574; 1,586; 4,179; 16,574; 2,985; 410,123) | H | Copied from `antt/docs/overview.md`, which says they were counted on 2026-12-16. "Part of 50,574" is the session code |
| A5 | `rattle`'s own verdict lists "about 140 axioms" because it calls AnTT as foreign code | H | `THREAT_MODEL_DETAILS.md`. My table says AnTT is "linked as a Rust library", which comes from `THREAT_MODEL.md` ("statically links AnTT (written in Rust)") |
| A6 | Rattle's interface to AnTT assumes "each call of AnTT, and each drop of a value that it holds, … return or abort" | H | `THREAT_MODEL_DETAILS.md`. I placed this under "the facade" row; the "about 140 axioms" link between the facade and the axioms is my inference (M) |
| A7 | Stage 5 matching stage 4 catches instability but not a consistently wrong compiler | L | Marked as my reading. Standard reproducible-build reasoning, not stated in the docs |
| A8 | Derivation row caveat: a wrongly omitted goal would show up as a failed proof | L | Marked as my reading. Based on "A function's theorem mentions neither, so nothing here is trusted" (`derivation/README.md`) |
| A9 | Processor coverage: Intel from Haswell or Gracemont, AMD from Zen | H | `THREAT_MODEL_DETAILS.md` ("The machine") |
| A10 | Seccomp must allow `mremap`, `madvise`, `sched_yield`, and `pwritev2` if the program can panic | H | `THREAT_MODEL_DETAILS.md` |
| A11 | The model's L20 condition: premises proved, the bridging argument not machine-checked | H | `refinement/README.md`, `refinement/DETAILS.md` |
| A12 | (Revised after review) The optimizer may add stack overflows because the theorem already allows one at any call; other untrusted parts are untrusted because a checker or comparison follows them | H | `passes/optimize/README.md:44`; `borrowck/README.md`; `build/README.md`. The earlier causal claim was removed |
| A13 | Profiles: "a stale or wrong one costs only speed, and stack where it has a call inlined"; no tool yet for your own program | H | `compiler/backend/README.md` ("O3") |
| A14 | (Revised) A build without a verdict has no theorem; the crate-at-a-time O3 path runs `executable_from` only in tests | H | `build/README.md:3-10, 21, 41` |
| A15 | Bootstrap recheck works only for programs without `async`, assembly or foreign code | H | `bootstrap/README.md` |
| A16 | `antt-core --show` lets you check the elaborator's reading by eye | M | `antt/README.md` says it "prints the elaborated form … so that you can check it against the intended statement" |
| A17 | Thompson's "Reflections on Trusting Trust" (1984); Pollack (1998); McConnell, Mehlhorn, Näher and Schweitzer, "Certifying algorithms" (2011) | M/H | Background knowledge; the outline cites the last two with the same years |
| A18 | Standard-library contracts, not MIR's semantics, rule out heap overflow, use after free and double free | H | `THREAT_MODEL_DETAILS.md` ("What a proved build guarantees") |

## Appendix B

| # | Claim | Confidence | Where from / why unsure |
|---|---|---|---|
| B1 | `(x : A) × B` reads as "there exists" in clauses | M | Inferred from `cat`'s `Copying` spec and from AnTT's Σ-type syntax. The docs don't gloss it in a notation table |
| B2 | `negsuc n` is `-(n+1)` | M | The standard meaning of the constructor name. `cat`'s specs use `negsuc error` for failed calls; the exact definition wasn't read in `RattleIntegers` |
| B3 | `a ^ b` is power, not xor | H | `THREAT_MODEL_DETAILS.md`: "`^` is a power" |
| B4 | (Revised) A call's `requires` goal is `CALL-requires`, where `CALL` is the callee plus `-VAR` when a `let` binds the result, with possible arm or count suffixes | H | `derivation/README.md` "What a goal knows"; real examples cited by the reviewer from `library/std/proofs` and `compiler/borrowck/proofs` |
| B5 | (Revised) `known.CALL.ensures.value`, with `-VAR` only when a `let` binds the result; fields are `value`, the clause name, `plain`/`io`, `lower` | H | `derivation/README.md` |
| B6 | `Vec::push` is total, conditional on the allocator's methods, because `alloc` has `#![total]` and `limited_to` only adds | M | `library/alloc/src/lib.rt` has `#![total]`; `statements/README.md` says "A limit only adds to them". Applying the B.4 desugaring with bound `A: Allocator` is my inference |
| B7 | In `push`, `λ this-call _ _` binds the call, then `self`, then `value` | H/M | `REFERENCE.md`: "The inner `λ` binds the call, and then each parameter." Applied by me |
| B8 | Rust's `set_len` can lengthen; Rattle's contract can't | H (Rust) / H (Rattle) | Rust standard library docs (background); `raw_parts.rt` |
| B9 | (Revised) `set_len` has plain clauses because nothing lends it the spare room | H | Doc comment in `raw_parts.rt:22` |
| B10 | Why `set_len` writes `total_if { ⊤ }` and `panics_only_if { ⊥ }` | M | Matches `REFERENCE.md`'s advice for generic functions that call no bound methods. The file doesn't say why |
| B11 | In `frugal`'s claim, `may_panic = true` comes from the missing `#![never_panics]`, and `always = NoIo` from `main` not being unconfined | L | Marked as my reading |
| B12 | `cat`'s `main` isn't total because input may never end and calls may block | M | The module comment and `GUIDE.md` ("A system call may block, so total code does no IO"). The crate is `#![never_panics]`, not total |
| B13 | Allowed-words glosses (`system_calls` excludes mapping and waiting; remap counts as mapping) | H | Comments in `logic/generated/src/Prelude/Allowed.antt` |
| B14 | `panics` means a user abort | M | Its definition matches `abort user_abort`. Whether every library panic is a `user_abort` wasn't checked |
| B15 | Reading-trap fixes ("No suffix, sign or quotes in a pattern", "Avoid `--` in clauses", "State ranges explicitly", "Don't rely on equality of cells") | M | The traps are quoted from `THREAT_MODEL_DETAILS.md`; most of the "write instead" advice is mine, except `types.LIMIT` and `limited_to` on `main`, which the docs give |
| B16 | JML and ACSL use `\old`; Eiffel has `old` | H | Background knowledge |
| B17 | `io.now` appears in loop invariants and `prove!` | H | `derivation/README.md`: "an invariant and a `prove!` see the log as `io.old` and `io.now`" |
| B18 | Syntax is provisional | H | `REFERENCE.md` and `statements/README.md` say so. Any of the forms in B.3–B.5 may change |
