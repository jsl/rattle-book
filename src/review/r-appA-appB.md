# Adversarial review: Appendix A (The trust ledger) and Appendix B (Reading a Rattle contract)

Reviewer scope: every table row in `chapters/appA.md` and `chapters/appB.md`, the writer's doubts in `chapters/appAB.claims.md`, and cross-checks against `ch01`, `ch06`, `ch08` and `ch14`. Repo paths below are relative to the root of Rattle's repository (github.com/anthropics/rattle) unless stated otherwise.

## Method and what checked out

- **Every file path the appendices cite exists**, all 42 of them, including `antt/kernels/judge`, `rattle/compiler/antt/src/facade.rt`, `rattle/compiler/cli/rattle/src/ids.rt` and `rattle/logic/linux/calls`.
- **Quoted text was grepped character for character** across `.md`, `.rt` and `.antt`. Nearly every quote is verbatim. The exceptions are listed below; they are mostly quotes attributed to the wrong file.
- **The A.3 line counts match `antt/docs/overview.md`'s table exactly** (17,238; 8,233; 5,453; 18,601; 50,574; 1,586; 4,179; 16,574; 2,985; 410,123; counted 2026-12-16).
- **The four worked contracts are verbatim** from their sources:
  - `Vec::push`: `rattle/library/alloc/src/vec.rt:199-207`
  - `Vec::set_len`: `rattle/library/alloc/src/vec/raw_parts.rt:22-29`
  - `cat`: `rattle/tests/programs/cat/src/main.rt:14-17, 41-44`
  - `frugal`: `rattle/tests/programs/allowing/frugal/src/main.rt:6-15` and `proofs/Guarantee.antt:15-23`
- **The surrounding facts for those contracts check out:**
  - `alloc` is `#![total]` (`library/alloc/src/lib.rt:6`).
  - `allocating_or_aborting operation = by_allocator operation ⊎ runs_out_of_heap operation` (`library/alloc/specs/Vec.antt:179-180`).
  - `cat` is `#![never_panics]`.
  - The cat spec glosses match `tests/programs/cat/specs/Lib.antt:20-51`.
- **The B.4 desugaring table, the B.5 allowance table and the B.5 word table match their sources**: `statements/README.md` ("The spec that each word means", "A module's limit") and `logic/generated/src/Prelude/Allowed.antt`.
- **Claims-file items I settled:**
  - **B2** holds: `negsuc n` is -(n+1) (`rattle/logic/semantics/integers/src/Integer.antt:19`, "`negsuc n` is -(n + 1)").
  - **B3** holds: `^` is a power (TMD:119).
  - **B13** holds (Allowed.antt comments).
  - **B14** holds: `panics (abort user_abort) = Unit`.
  - **B17** holds (derivation README).
  - **take/drop:** they come from the prelude (`Prelude.antt:22`, `pub from native.List use drop, length, take`).
  - **A2, A3, A9, A13, A15, A16 and A18** hold.
  - **B4 and B5** (goal naming) are **only partly right**; see B findings 1 and 2.

---

## Appendix A — findings

### A-1 (major) — A.5 closing paragraph and A.7: the causal claim about stack overflow is overgeneralized

- **Location:** A.5, last paragraph: "That's why the backend theorem has to allow a stack overflow at any call (A.4): without it, the optimizer's frame-size heuristics would have to be trusted." Also A.7: "Running out of resources is an outcome the theorem allows, not an assumption. That is what lets every heuristic be untrusted."
- **Problem:**
  - **The causal link is only half there.** The docs give the dependency in one direction only. The optimizer may add overflows *because* the statement already lets any call overflow and only heuristics limit a frame. They never say the allowance exists *in order to* untrust the heuristics.
  - **"Has to" ignores the docs' actual reason.** Elsewhere they say stack needs can't be stated at all.
  - **"Every heuristic" is false for most rows of the A.5 table:**
    - The borrow checker and the proof generator are untrusted because AnTT checks what they produce.
    - Build hints, plans and object files are untrusted because "the last step compares".
    - Profiles are untrusted because the file reaches only some choices.
    - None of those depends on resource exhaustion being allowed.
  - **"Liveness" is the wrong word.** The docs call an overflow terminating ("an overflow counts as terminating", RR). Their own word for what is lost is *progress*.
- **Evidence:**
  - `rattle/compiler/backend/passes/optimize/README.md:44`: "It may overflow its stack where the original's executable doesn't, since that statement lets any call overflow, and only heuristics limit a frame."
  - TMD:21: "there is no way to state or prove a program's stack requirements".
  - `rattle/compiler/backend/build/README.md:21`.
  - `rattle/compiler/borrowck/README.md:3`.
  - RR "The theorem".
- **Fix:**
  - Replace with: "My interpretation: several rows trade a correctness risk for a *progress* risk: the program might not build, might be slow, or might overflow sooner. For the optimizer specifically, the docs note that it may add stack overflows because the theorem already allows one at any call and only heuristics bound a frame."
  - In A.7, replace the last bullet with: "Running out of resources is an outcome the theorem allows, not an assumption. That is what lets the optimizer's frame heuristics and the bootstrap's hints be untrusted. The other untrusted parts are untrusted because a checker or a comparison follows them."

### A-2 (minor) — Introduction: the ledger isn't "every trusted component"

- **Location:** Intro: "They list every trusted component of a Rattle verdict (A.2)".
- **Problem:** Several trusted items are missing:
  - TMD's row "How the front end and the prover read the compiler's own source and contracts — Prove another compiler than the one that runs".
  - The `third_party` symbolic links, "Each is trusted, and hashed".
  - The musl library that `rattle` links (TM:26).
  - AnTT's native extensions, and `libc`, `num-bigint` and `mimalloc` (antt/README "Trusted base").
- **Evidence:** `rattle/docs/THREAT_MODEL_DETAILS.md:212, 223`; `rattle/docs/THREAT_MODEL.md:26`; `antt/README.md:69`.
- **Fix:** Say "the main trusted components" and add the TMD row and the `third_party` sentence to "The compiler and the build".

### A-3 (minor) — A.2 "Axioms" row: quotes sourced to TM are in TMD

- **Location:** A.2 proof-checker table: "AnTT "expects" consistency with LEM and choice "but hasn't proved it" | "A false axiom proves any contract" | … | TM ("With axioms in proofs")".
- **Problem:**
  - Both quotes come from TMD:84-85 ("AnTT expects that but hasn't proved it"; "a false axiom proves any contract").
  - TM:49 says "We expect AnTT to be consistent with those two, but this has not been proven".
  - TMD adds a fact worth noting: "the usual Cartesian cubical model, which it otherwise relies on, refutes excluded middle".
- **Evidence:** `rattle/docs/THREAT_MODEL_DETAILS.md:81-86`; `rattle/docs/THREAT_MODEL.md:49`.
- **Fix:** Change the source to "TM; TMD ("With axioms in proofs")". Optionally add the cubical-model sentence.

### A-4 (minor) — A.2 "program logic" row: quote attributed to the wrong README

- **Location:** "A mistake in the logic … can't make [`IsVerified`] false, unless `main`'s clauses cite it" | Source `rattle/logic/README.md`.
- **Problem:** The sentence is in `rattle/logic/guarantees/README.md:3`. The row also leaves `linux/signatures` and `linux/inputs` out of the list of logic libraries.
- **Evidence:** `rattle/logic/guarantees/README.md:3`; `rattle/logic/README.md` "What to read" table.
- **Fix:** Cite `rattle/logic/guarantees/README.md`. Add `linux/signatures` and `linux/inputs` to the list.

### A-5 (minor) — A.2 "What AnTT infers in or beneath an allowed axiom": the consequence comes from a different scenario

- **Location:** "A false verdict that prints the axiom's true reading. Demonstrated "including under Bazel" with a contrived axiom | TM ("Known holes")".
- **Problem:**
  - "Printed its true reading" comes from TMD's *cache* paragraph, where a checked file had been removed or damaged.
  - TM's "Known holes" entry for this class says instead that "its printed type may not show this".
  - The row merges two incidents and cites only one source.
- **Evidence:** `rattle/docs/THREAT_MODEL.md:54`; `rattle/docs/THREAT_MODEL_DETAILS.md:387`.
- **Fix:** "A false verdict whose printed axiom doesn't show the reading the proof used. Demonstrated "including under Bazel" with a contrived axiom (TM). A related cache fault printed the axiom's true reading over a false verdict (TMD)."

### A-6 (minor) — A.2 kernel row: wrong source for the counts

- **Location:** "AnTT reports at least five wrong answers from this kernel after it landed, at least four of them proofs of ⊥ | TM; `antt/docs/overview.md`".
- **Problem:** The "at least five … at least four" wording is TMD:385. overview.md says "five from the trunk, four of them proofs of ⊥". TM has neither count.
- **Evidence:** `rattle/docs/THREAT_MODEL_DETAILS.md:385`; `antt/docs/overview.md` "How it has been attacked".
- **Fix:** Source should read "TM; TMD ("How it has been tested"); overview.md".

### A-7 (minor) — A.4 seccomp row: drops a condition

- **Location:** "including `mremap`, `madvise`, `sched_yield`, and `pwritev2` if it can panic".
- **Problem:** TMD makes `sched_yield` conditional: "if it has threads or timed waits". As written, it reads as always required.
- **Evidence:** `rattle/docs/THREAT_MODEL_DETAILS.md:242`.
- **Fix:** "`mremap`, `madvise`, `sched_yield` if it has threads or timed waits, and `pwritev2` if it can panic".

### A-8 (minor) — A.4 rows cite RR for text that is in RD or TMD

- **Location:** vDSO row ("Its code isn't proved" | RR). Starvation row ("but they can starve a thread, and then even a total program may hang" | RR).
- **Problem:**
  - "Its code isn't proved" is in RD:46.
  - The starvation quote is TMD:242. RR:24 has only "but they can starve a thread".
- **Evidence:** `rattle/compiler/backend/refinement/DETAILS.md:46`; `rattle/docs/THREAT_MODEL_DETAILS.md:242`; `rattle/compiler/backend/refinement/README.md:24`.
- **Fix:** Cite RD for the vDSO row and TMD for the starvation row.

### A-9 (minor) — A.4 L20 row: "the two premises are proved" drops a caveat

- **Location:** "The two premises are proved; "the argument … isn't machine-checked"".
- **Problem:**
  - RR says threads use new memory only after the map returns "with a few exceptions".
  - TMD says the proved facts are combined "with the subset and the allowed calls", which aren't among the premises the row calls proved.
- **Evidence:** `rattle/compiler/backend/refinement/README.md:31`; `rattle/docs/THREAT_MODEL_DETAILS.md:238`.
- **Fix:** "Two premises are proved, the second with a few exceptions (RD); that they, the subset and the allowed calls meet L20 "isn't machine-checked"."

### A-10 (minor) — A.5 "Hints, plans and object files": the caveat is inaccurate

- **Location:** Caveat: "Only builds with a verdict compare; `rattle build --unproved` has no theorem".
- **Problem:**
  - Both presets end in "Link and compare", and `rattle build -O3` without a verdict also calls `build`. So comparing isn't limited to builds with a verdict. What a build without a verdict lacks is the proved premises, so it has no theorem to keep.
  - The real gap is the crate-at-a-time O3 path, which compares (`executable_from`) only in tests. Claims-file item A14 half-noticed this.
- **Evidence:** `rattle/compiler/backend/build/README.md:3-10, 21, 27, 41`.
- **Fix:** "A build without a verdict has no theorem, whatever it compares. And `executable_from`, the comparing step of the crate-at-a-time O3 build, is run only by tests."

### A-11 (minor) — Introduction: "never a false theorem" vs the borrow-checker caveat

- **Location:** Intro: "a bug in one of those costs a missing proof or a slow program, never a false theorem".
- **Problem:** A.5's own borrow-checker row quotes TMD: a bug "could leave a library's theorem saying nothing of that closure". That is a theorem quietly weaker than it reads, not a missing proof. A.5 also lists stack and memory costs (bootstrap hints, profiles).
- **Evidence:** `rattle/docs/THREAT_MODEL_DETAILS.md:232`.
- **Fix:** "…costs a missing proof, a failed build or a slower or hungrier program, not a false theorem. One caveat, the returned closure's lifetime bounds, is in the table."

### A-12 (minor) — A.6 recheck row leaves out conditions the recheck README makes essential

- **Location:** "Recheck with AnTT alone, then compile with the bootstrap backend | The `rattle` executable".
- **Problem:** The recheck README adds three things the row omits:
  - "If you don't trust the proofs' author, or the compiler that made their caches, set `KERNEL=both`."
  - A hostile compiler "must not be able to change this tree or AnTT, so run it in a sandbox".
  - For the compiler itself, "That doesn't cover stages 2 to 5". TMD:218 also says "The recheck covers only the `verified` that it builds".
- **Evidence:** `rattle/bootstrap/recheck/README.md:3, 15, 37`; `rattle/docs/THREAT_MODEL_DETAILS.md:218`.
- **Fix:** Add to "How": "with `KERNEL=both`, in a sandbox or a fresh checkout given only its caches".

### A-13 (minor) — A.7: "weakest links" is the writer's framing

- **Location:** "The docs name AnTT's cache, its new elaborator, the front end's known miscompilations and misleading contracts as the weakest links."
- **Problem:** The docs call only the cache "its weakest part" (TMD:387, quoting AnTT). The others are listed as trusted or known holes, never ranked.
- **Fix:** "AnTT calls its cache its weakest part. The docs also stress the new elaborator, the front end's known miscompilations and misleading contracts."

### A-14 (minor) — A.3 "not said" table: a qualifier is dropped

- **Location:** "`--allow-axioms` goes by name, and the input chooses the statement".
- **Problem:** The source says "outside `Prim` the input chooses the statement".
- **Evidence:** `antt/docs/core-checker.md` "What it does not say".
- **Fix:** Insert "outside `Prim`".

### A-15 (minor) — A.2 "Dependencies" row: the remedy covers only half the risk

- **Location:** Reduce reliance: "Copy an untrusted library's files under a build file of your own".
- **Problem:**
  - TMD gives this remedy only for a hostile *Bazel module*.
  - A dependency's macros that "declare items in your crate, even `main`" aren't defused by copying. They still have to be read.
- **Evidence:** `rattle/docs/THREAT_MODEL_DETAILS.md:97-98`.
- **Fix:** "For Bazel modules, copy the library's files under your own build file. Its source and macros still have to be read."

**Overall verdict, Appendix A.** This is a careful, well-sourced ledger. Every cited path exists, the line counts are exact, and almost every quote is verbatim. I found no false statement about Rattle or AnTT. Most problems are attribution slips (TM vs TMD vs RR vs RD, `logic/README` vs `logic/guarantees/README`) and dropped qualifiers (`sched_yield`'s condition, L20's "few exceptions", "outside `Prim`"), plus an inaccurate caveat about which builds compare. The one substantive problem is the writer's own closing argument (A.5 and A.7). It promotes a one-directional remark in the optimizer README into "has to" and "every heuristic", and mislabels the trade-off as liveness. The paragraph is marked as interpretation, but A.7 then states it as fact. Fix that and correct the sources, and the appendix is reliable.

---

## Appendix B — findings

### B-1 (major) — B.7 goal name `CALLEE-requires` is incomplete

- **Location:** B.7 table: "`CALLEE-requires` | The callee's precondition (my reading of `needs.solve-at-write_number-requires`) | A call". Claims item B4.
- **Problem:**
  - A call's `requires` goal is named after the call's *step*. That is the callee, then the variable that gets the result when a `let` binds it, then `-requires`, with the arm and repeat-count suffixes every goal can get.
  - The example the writer generalized from happens to be a call with no `let`.
  - A reader who names an answer `f-near_vacancy-requires` for `let (home, lane) = near_vacancy(…)` will find no such goal.
- **Evidence:**
  - `rattle/compiler/proving/derivation/README.md` "What a goal knows": "A call | The callee, then the variable that gets the result: `lock-head`", and "A call takes its variable's name from a `let`, but not from an `if let`".
  - Real names with a variable: `needs.collections-hash_table-impl-HashTable-claim-at-near_vacancy-home-requires` (`rattle/library/std/proofs/Collections/HashTable/Table.antt`), for the call at `rattle/library/std/src/collections/hash_table.rt:137` (`let (home, lane) = near_vacancy(bytes, mask, hash);`). Also `known.at-read_number-c-requires` (`rattle/tests/programs/quadratic/solve/proofs/Lib.antt`).
  - Without a variable: `pub write_all_at-write_at-requires` (`rattle/compiler/cli/sparse/proofs/Answers.antt`).
  - With a count: `…-copy_shallow-children_at-2-requires` (`rattle/compiler/borrowck/proofs/Answers/Regions/Compounds.antt`).
  - With an arm: `…-read_written-start-in-Apply-requires` (`rattle/compiler/borrowck/proofs/Answers/Witnesses/Evidence.antt`).
- **Fix:** Row: "`CALL-requires` | The callee's precondition. `CALL` is the call's step name: the callee, then the variable that a `let` binds to its result, if any (`near_vacancy-home-requires`, but `write_number-requires`). An arm or a count may follow as for any goal | A call whose `requires` isn't trivial". Remove "my reading".

### B-2 (major) — B.7 `known.CALL-VAR.ensures` covers only let-bound calls

- **Location:** "In an answer, `known` holds the facts…: … `known.CALL-VAR.ensures` for a call". Claims item B5.
- **Problem:**
  - The `-VAR` part is there only when a `let` binds the result. Otherwise the entry is just the callee: `known.next.ensures`, `known.push.ensures`.
  - The callee-only form is actually the more common one in the repo.
  - The fields under `.ensures` are `value` for a first unnamed clause or the clause's name. With IO clauses they are `ensures.plain` and `ensures.io`. After an `await` they are `ensures.lower`.
  - `known` is a binder the proof author picks, not a keyword. The docs use it conventionally.
- **Evidence:**
  - Same derivation README table, plus the paragraph "A call's `ensures` has a field for each clause…".
  - Counting `.antt` files under `tests/`, `library/` and `compiler/`: 33,095 uses of `known.<callee>.ensures` against 17,240 of `known.<callee>-<var>.ensures`. The top forms are `known.next.ensures` (4,271), `known.len.ensures` (1,730) and `known.push.ensures` (1,326).
  - `ch08.md:311` correctly shows `known.len-len.ensures.value`.
- **Fix:** "`known.CALL.ensures.value` for a call, where `CALL` is the callee, followed by `-VAR` if a `let` binds its result (`known.push.ensures`, `known.len-start.ensures`). Named clauses replace `value` by their name."

### B-3 (minor) — B.7: `known.if-x-y.branch` is not "for a test"

- **Location:** "`known.if-x-y.branch` for a test".
- **Problem:**
  - Inside an arm, a test's own entry has the field `is` (`known.if-eq.is`).
  - `branch` is the field of the entry the test gets once its arms join. The guide's `max` proof uses `.branch` after the join (cited correctly in `ch08.md:213`).
- **Evidence:** derivation README "What a goal knows": "A test | `if-done`, `loop-i-test` | `is`" and "A branch, once its arms join | `if-done` | … `branch`".
- **Fix:** "`known.if-x-y.is` for a test, in each arm, and `known.if-x-y.branch` once the arms join".

### B-4 (minor) — B.10: "Every clause desugars to one `spec`" is contradicted by B.3 and the source

- **Location:** B.10: "Every clause desugars to one `spec`, a triple `partial` or `total_if` of allows, pre, run and post. Marks fill in its defaults."
- **Problem:** `statements/README.md` has a section "Words that aren't a spec". It covers `spec rows`, `canceled` and an `async fn`'s `ensures`, `#[unconfined]`, and `spec defaults`. B.3's own notes agree for two of them. The same README says "`total_if`, `panics_only_if`, `limited_to` and `#[unconfined]` aren't desugared" by `descriptions`. Starred and IO clauses become `owning …` triples.
- **Evidence:** `rattle/compiler/proving/statements/README.md:115-150, 178-188`.
- **Fix:** "Most clauses desugar to one `spec`, … `spec rows`, `canceled`, `spec defaults` and `#[unconfined]` are the exceptions."

### B-5 (minor) — B.1: `specs/Impls.antt` doesn't hold the laws

- **Location:** "`specs/Impls.antt` | Laws for hand-written impls such as `Ord`".
- **Problem:** A written `PartialEq` or `Ord` "states its function in `specs/Impls.antt`, and proves its laws in `proofs/Impls.antt`". `specs/Impls.antt` holds an impl's owed ghost members, the specification. The laws' proofs are in `proofs/`. `ch06.md:391` gets this right, so the appendix contradicts it.
- **Evidence:** `rattle/docs/REFERENCE.md:482`; `rattle/docs/GUIDE.md:266`; `rattle/compiler/proving/statements/README.md:359-362`.
- **Fix:** "`specs/Impls.antt` | What a hand-written impl such as `Ord` computes (its owed ghost members). Its laws are proved in `proofs/Impls.antt`".

### B-6 (minor) — B.1 and B.5: `Allows.antt` is a crate's table, not "module-wide"

- **Location:** B.1 "A module-wide table of what functions may do". B.5 heading "For a whole module".
- **Problem:** "A crate's `specs/Allows.antt` limits many functions at once". Its entries are paths, and the longest matching path wins. Calling it module-wide suggests one per module.
- **Evidence:** `rattle/compiler/proving/statements/README.md:74-76`.
- **Fix:** "A crate-wide table, by module path, of what functions may do". Heading: "For many functions: `specs/Allows.antt`".

### B-7 (minor) — B.3: the `requires` quote comes from GUIDE

- **Location:** B.3 says the table combines REFERENCE and core README. The `requires` row quotes "Nothing checks it at run time".
- **Problem:** That sentence is only in `rattle/docs/GUIDE.md:91`.
- **Fix:** Add GUIDE to the table's sources.

### B-8 (minor) — B.5: quote attributed to TMD is in statements/README

- **Location:** "Two cautions from the docs: "No limit bans a write to memory, or an atomic", and "a ban on `write` leaves …" (`THREAT_MODEL_DETAILS.md`)".
- **Problem:** The first quote is in `statements/README.md` ("What a call may do"). Only the second is in TMD:25.
- **Fix:** Cite both files.

### B-9 (minor) — B.2: `io.old` and `io.new` leave out most `File` calls

- **Location:** "`io.old`, `io.new`, `io.log` | The caller's system calls so far, before and after".
- **Problem:** core README says: "Of a `File`'s calls, those have only the ones that name a path under a claim: its `openat`, and those of `File::rename`, `File::remove` and `File::metadata_of`." A reader of B.2 would think `io.new` lists every call. This is exactly the kind of reading trap the appendix exists to flag.
- **Evidence:** `rattle/library/core/README.md` "Reading a contract", `requires io` row.
- **Fix:** Append: "Outside `main`, a `File`'s calls appear only if they name a path under a claim (its `openat`, `rename`, `remove`, `metadata_of`)."

### B-10 (minor) — B.3 `always io`: part of the definition is missing

- **Location:** "`always io { … }` | Holds of `io.log` after each call the function makes".
- **Problem:** The source says "…after each call that the function makes, or that is made on a file that it opens". B.8 item 2 repeats the shortened form ("After each of its own calls").
- **Evidence:** core README "Reading a contract".
- **Fix:** Add "or that is made on a file that it opens".

### B-11 (minor) — B.4 `#[total]`: an exception is missing

- **Location:** "A system call may block, so total code does no IO".
- **Problem:** REFERENCE continues: "…except through a foreign function whose axiom says that it returns."
- **Evidence:** `rattle/docs/REFERENCE.md:133`.
- **Fix:** Add the exception.

### B-12 (minor) — B.8 push item 2: quotation marks around a paraphrase

- **Location:** "makes this "push ends if the allocator's methods end, and panics only if one of them may"".
- **Problem:** No doc has this sentence. Quote marks elsewhere in the appendix mean verbatim text. The claims file marks this B6 as the writer's inference.
- **Evidence:** The nearest real support is `library/alloc/specs/Vec.antt:176`: "At a panic, these two are just what `#[total]` gives a function whose only bound is the allocator."
- **Fix:** Drop the quotes, say "My reading:", and optionally cite that Vec.antt comment.

### B-13 (minor) — B.8 set_len: the "my reading" reverses the doc comment's reason

- **Location:** "My reading: because the `requires` already rules out lengthening, no raw-memory ownership has to change hands."
- **Problem:** The doc comment gives the reason the other way round: "A proof can only shorten a vector this way, which leaks the rest, since nothing lends it the spare room." The contract can't lengthen *because* no ownership of the spare capacity is available to lend. The `requires` follows from that.
- **Evidence:** `rattle/library/alloc/src/vec/raw_parts.rt:22`.
- **Fix:** "The doc comment explains: nothing lends `set_len` the spare room, so a proof can only shorten. No ownership of raw memory changes hands, and the clauses can stay plain."

### B-14 (minor) — B.8 cat item 4: "at every moment" overstates `always io`

- **Location:** "`main`. At every moment, the output is a prefix of the input at most 4,096 bytes behind."
- **Problem:**
  - `always io` holds after each call that *completes* (TMD:160), and the appendix itself quotes that a few lines later.
  - "The output" also means the bytes in completed write calls to fd 1, not what the output holds.
- **Evidence:** `rattle/docs/THREAT_MODEL_DETAILS.md:160`.
- **Fix:** "After each completed call, the bytes written to fd 1 are a prefix of the bytes read from fd 0, at most 4,096 behind."

### B-15 (minor) — B.7 measure goals: "a loop in a total function" is too narrow

- **Location:** "`loop-x-smaller`, `loop-x-finite`, `loop-x-bounded` | … | A loop in a total function".
- **Problem:** In a non-total function, a loop under a lock with a level also needs a measure. A `for` loop has `loop-x-smaller` even with no measure given, which the default tactic answers.
- **Evidence:** `rattle/compiler/proving/derivation/README.md` "Goals", first two bullets.
- **Fix:** "A loop in a total function, or under a leveled lock. A `for` with no given measure still has `-smaller`."

### B-16 (minor) — B.2: prelude names aren't "always in scope"

- **Location:** "Prelude names … always in scope".
- **Problem:** A name the source declares around a clause hides the prelude's: parameters, fields, trait parameters, ghost members, body variables.
- **Evidence:** `rattle/compiler/proving/statements/README.md:536-540`.
- **Fix:** "in scope unless a parameter, field or variable of that name hides them".

### B-17 (minor) — B.9: the traps come from more than one TMD section

- **Location:** "`THREAT_MODEL_DETAILS.md` ("Contracts that mislead") lists cases that compile with no warning."
- **Problem:** The table also draws on two other subsections:
  - "Some claims cover less than they seem to": `ensures io` alone, `#[total]` on generic code.
  - "These are rarer": "A `u8` field may be any number".
- **Evidence:** `rattle/docs/THREAT_MODEL_DETAILS.md:110-202`.
- **Fix:** "…("Contracts that mislead" and the lists after it)".

**Overall verdict, Appendix B.** The notation, clause, mark, desugaring and limit tables are accurate and closely sourced, and all four worked contracts are quoted verbatim and read correctly. The real weak spot is B.7, which the writer flagged: the goal-naming conventions inferred from one example are incomplete. A call's `requires` goal and its `known` entry both include the bound variable when a `let` binds the result. The bare-callee form is in fact the more common one. Elsewhere, `.branch` is described as a test's field when it is the join's. Since this appendix is meant as a reference card, those deserve fixing before publication. The rest are dropped qualifiers that matter for a "reading traps" appendix (`io.new`'s omission of `File` calls; `always io` covering files the function opens), one misplaced file role (`specs/` vs `proofs/Impls.antt`, contradicting ch06), one paraphrase in quote marks, and a `set_len` "reading" that reverses the doc comment's stated reason.

---

## Counts

| Appendix | critical | major | minor |
|---|---|---|---|
| A | 0 | 1 | 14 |
| B | 0 | 2 | 15 |

---

## Resolution

All three major findings and all 29 minor findings were checked against the cited sources and applied to `chapters/appA.md` and `chapters/appB.md`. `chapters/appAB.claims.md` was updated to match (A12, A14, B4, B5, B9).

**Major**
- **A-1:** Removed the claim that the overflow-at-any-call allowance exists so that heuristics can be untrusted. A.5 now says the optimizer may add overflows *because* the theorem already allows them (quoting `passes/optimize/README.md:44`). It also says the other untrusted parts are untrusted for their own reasons (a checker or a comparison follows them), and cites TMD on stack needs being unstatable. "Liveness" became "progress". The A.7 bullet was rewritten to match.
- **B-1:** The B.7 row is now `CALL-requires`: the callee, then the variable a `let` binds (not an `if let`), then `-requires`, with arm and count suffixes. It uses the reviewer's examples. "My reading" was removed.
- **B-2:** The `known` entries are now `known.CALL.ensures.value`. `-VAR` appears only when a `let` binds the result, and the bare-callee form is the common one. The row covers named-clause fields, `plain`/`io` and `lower`, and notes that `known` is a conventional binder.

**Minor**
- **A-2:** Now says "main trusted components". Added rows for how the front end and prover read the compiler's own source and for the `third_party` links. Added musl to the `rattle` row, and `mimalloc`, `libc` and native extensions to A.3.
- **A-3 to A-9:** Corrected the attributions:
  - axioms → TM plus TMD, with the cubical-model sentence added
  - logic quote → `logic/guarantees/README.md`, and `linux/signatures` and `linux/inputs` added to the library list
  - axiom inference → TM plus TMD, with the two incidents separated
  - kernel counts → TMD added
  - vDSO → RD; starvation → TMD
- Restored the dropped qualifiers: `sched_yield`'s condition and L20's "few exceptions" with the unchecked argument.
- **A-10:** Rewrote the compare caveat to follow `build/README.md:3-10, 41`.
- **A-11:** Rewrote the intro sentence on untrusted costs, with the closure caveat.
- **A-12:** The recheck row now has `KERNEL=both`, the sandbox or fresh-checkout requirement, and "doesn't cover stages 2 to 5".
- **A-13:** "Weakest part" is now attributed to AnTT, for the cache only.
- **A-14:** Added "outside `Prim`".
- **A-15:** The copy remedy is now limited to Bazel modules; source and macros still have to be read.
- **B-3:** `.is` inside arms, `.branch` after the join.
- **B-4:** Now "Most clauses desugar…", with the exceptions listed.
- **B-5:** The `specs/Impls.antt` vs `proofs/Impls.antt` roles were corrected.
- **B-6:** `Allows.antt` is crate-wide, by module path. The heading was renamed.
- **B-7, B-8:** Source attributions were fixed (GUIDE; statements/README).
- **B-9, B-10:** Restored the `File` qualifier on `io.old`/`io.new` and "or that is made on a file that it opens" for `always io`, in both B.3 and B.8.
- **B-11:** Added the foreign-function exception to `#[total]`.
- **B-12:** The paraphrase lost its quote marks, is marked as my reading, and is supported by the `Vec.antt` comment.
- **B-13:** The `set_len` reasoning now follows the doc comment.
- **B-14:** The cat `main` reading now says "after each completed call, the bytes written to fd 1…".
- **B-15:** Measure goals also arise under leveled locks, and a `for` keeps `-smaller`.
- **B-16:** Prelude names can be hidden.
- **B-17:** The traps' source now covers the lists after "Contracts that mislead".
