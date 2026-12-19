# Adversarial review: Chapter 1 and Chapter 5

Repository paths below are relative to the `rattle/` directory of Rattle's repository (github.com/anthropics/rattle). No `chNN.claims.md` exists for either chapter, so every claim was treated as suspect.

---

## Chapter 1. What a verified program promises

### Overall verdict

The chapter's main argument is right and well supported: stack and table exhaustion are nondeterministic aborts in MIR's semantics, the backend theorem is a refinement, and so an executable that overflows at once satisfies it. The headline quote is verbatim (`compiler/backend/refinement/README.md:13`), and the Hoare, Lamport, Alpern–Schneider, CakeML, seL4 and SPARK history is substantially correct. There are four real problems. (1) It lists use of a freed pointer as a MIR fault, which the docs explicitly deny. (2) It says, in the summary and by implication in §1.5, that *heap* exhaustion is built into MIR the same way stack exhaustion is. It isn't: MIR has no allocator, and `heap_overflow` is an explicit abort issued by library code, not one of the operations that `runs_out` may nondeterministically abort. This matters, because the user's question was exactly "where can memory run out but the theorem still hold". (3) The §1.8 "what you get" box overclaims: it omits `type_overflow`, which §1.4 itself lists as unbannable, along with hung system calls, kills and `SIGSEGV` at startup, and it ignores that a `#[total]` `main` can't read or write. (4) "The empty behavior satisfies every safety property" is false as stated, and the chapter's own `#[never_panics]` is a counterexample. The rest is minor imprecision.

### Findings

**1.1 — critical.** §1.4: "Integer overflow under strict arithmetic, an out-of-bounds index, a data race, and using a freed pointer are all faults."
- *Problem:* In Rattle's MIR, using a freed `Box` is explicitly *not* a fault, and neither is going past the end of a heap allocation. MIR has no allocator, and heap blocks are carved out of mapped memory, so these "needn't fault on the machine". Only the program logic's ownership accounting rules them out. "An out-of-bounds index" is ambiguous in the same way: a pointer leaving its MIR *block* faults, but overrunning a heap allocation inside a larger block doesn't.
- *Evidence:* `logic/README.md:132` ("It doesn't rule out going past the end of a heap allocation, using a freed `Box` or freeing one twice, since those needn't fault on the machine. Only the logic refuses them."). `logic/semantics/README.md:15` (a pointer reaches only its block), `:18` (MIR has no `Box` or allocator). `docs/THREAT_MODEL.md:23` (the standard library's contracts are what rule out use after free).
- *Fix:* "Integer overflow under strict arithmetic, a pointer leaving the block it came from, and a data race are faults. Use after free and heap overruns are different: MIR has no allocator, so they aren't MIR faults at all. The program logic rules them out through ownership, and the standard library's trusted contracts carry that guarantee."

**1.2 — major.** §1.11, bullet 4: "Running out of stack, of table space, or (unless banned) of heap is built into **MIR's own semantics** as a nondeterministic abort at specific operations". The same idea is implied in §1.5 ("Running out of room is already a behavior of the MIR program itself") and in the §1.4 table ("heap — The allocator could not obtain memory").
- *Problem:* Only stack and table exhaustion are nondeterministic aborts at named operations. `runs_out` covers `reserve for_frame`, `reserve (for_scope _)`, `reserve for_tables`, `allocate_stack` and `find_thread_local`, and nothing else. `heap_overflow` is an ordinary `abort` statement that library code (the allocator, `Box::new`, a full `Arc` count) chooses to execute. The causes are also broader than "could not obtain memory": an allocator may give up without asking Linux for anything, `Arc` aborts on a full count "as a full heap does", and so on. The conclusion still holds (an aborting run meets every `ensures`), but the mechanism is different, and it is the mechanism the reader asked about.
- *Evidence:* `logic/semantics/machine/src/Machine.antt:57-64` (`runs_out` lists only `stack_overflow` and `table_overflow`). `logic/semantics/language/src/Syntax.antt:259-264` (the five constructors). `logic/semantics/README.md:18` ("MIR has no … `Box`, allocator"), `:76`. `compiler/backend/refinement/DETAILS.md:9` ("MIR itself may abort for lack of heap though Linux has refused nothing"). `logic/guarantees/README.md:34` ("One whose allocator gives up without asking for memory"). `library/std/README.md:75,126`.
- *Fix:* Split the mechanism in §1.5 and §1.11. Stack and tables: "the semantics lets each `reserve`, stack allocation or thread-local lookup abort nondeterministically." Heap: "MIR has no allocator. The heap is library code that gets pages by system calls and, when it gives up, executes an explicit `abort heap_overflow`. Because Linux may refuse any mapping, and an allocator may give up anyway, that abort is a possible MIR behavior too. The backend theorem adds that the executable can't invent a lack of memory beyond what MIR or Linux did." Rewrite the table row as "heap — library code gave up on allocating (Linux refused memory, or the allocator or a counter is full)".

**1.3 — major.** §1.8, the guarantee box: "It never aborts for lack of heap. If it finishes, its results satisfy the contract. And it finishes, on every fair run, *unless it runs out of stack or table space*, in which case it stops cleanly with `SIGTRAP`." Also "Every system call it makes is one its contract permits, in the permitted order."
- *Problem:* The box overclaims in several ways.
  - (a) It omits `type_overflow`, which §1.4 and §1.8 ("Stack, types and tables") list as unbannable.
  - (b) At the executable level, `ends` is weaker than the logic's termination claim. It drops `threads_return`, and any system call may hang unless the claim assumes it returns.
  - (c) There are other ways to stop besides `SIGTRAP`. The process may be killed. Linux kills it with `SIGSEGV` at `execve` if `ulimit -v`/`-d` can't fit its statics and tables. A large stack limit "lets Linux kill a runaway recursion for memory".
  - (d) A limit "says nothing of replies, counts or order", so "in the permitted order" isn't what a limit gives.
  - (e) Most importantly, deadlock freedom and `#[total]` on `main` mean `main` "can't read or write; its only output is its exit status". So a "fully verified, `#[total]` program" can't be the parser or server that §1.10 holds up as the use case. A function-level limit spec is also refused alongside the function's own `#[total]`, so the combination must come from a crate default or from `Allows.antt`.
- *Evidence:* `logic/README.md:130,165,168-170`. `compiler/backend/refinement/DETAILS.md:48,105,113-117`. `compiler/backend/refinement/README.md:15-17` ("A call may also hang"). `docs/GUIDE.md:250`, `docs/REFERENCE.md:460` (total `main` can't read or write). `compiler/proving/statements/README.md:66` (a limit is refused beside the function's own `#[total]`).
- *Fix:* Restate it as: "…It never panics, and the run that explains it never aborts for lack of heap. If it returns, its results satisfy the contract. Every fair run that isn't killed ends, unless it runs out of stack or table space or needs a type too large to lay out (all silent `SIGTRAP`s), or waits on a system call that the contract doesn't assume to return. It can also be killed, or refused at startup under a tight `ulimit -v`." Then add: "Note that the docs prove deadlock freedom only for a `#[total]` `main`, which can do no IO. Real IO programs get the safety half of this box, not the termination half."

**1.4 — major.** §1.3: "**the empty behavior satisfies every safety property**. A program that halts immediately never writes out of bounds…"
- *Problem:* As stated this is false, and it conflates the empty *prefix* with a *completed* halting behavior. Safety properties are prefix-closed, so the empty prefix belongs to every non-empty one. But once termination is observable, which it is in Rattle (aborts are recorded outcomes, and "both runs end the same way"), "stopped without printing X" or "stopped by panicking" can be the bad thing. The chapter's own `#[never_panics]` is a safety property that an immediately panicking program violates. The real reason aborts are harmless is that Rattle *chooses* to let contracts permit them (§1.4). The safety argument only explains why that choice costs nothing for properties about the trace so far.
- *Evidence:* Alpern & Schneider 1985 (safety = prefix-closed, limit-closed). `compiler/backend/refinement/README.md:7` ("both runs end the same way"). The chapter's own §1.4 and §1.8.
- *Fix:* "Every safety property is satisfied by a run that has done nothing *yet*. And a run that stops early does nothing more, so it satisfies every safety property that doesn't treat stopping itself as bad. Whether a particular kind of stopping is bad is a choice the specification makes. Rattle's contracts count panics as bad only when asked (`#[never_panics]`), and never count running out of stack as bad."

**1.5 — minor.** §1.8: "For `main`, the limit on heap aborts carries all the way into the program's theorem about the executable."
- *Problem:* The docs disagree with each other here. `logic/README.md:170` says the executable's statement "repeats it for system calls and panics", with no mention of the heap. `DETAILS.md:115` says the heap's abort looks "like any overflow", and that `Limit.antt` bounds those of the MIR run that `has_cause` gives. So the guarantee reaches the binary only as "the explaining MIR run had no heap abort", not as an observable distinction, because every overflow is the same silent `SIGTRAP`.
- *Evidence:* `logic/README.md:170`, `compiler/backend/refinement/DETAILS.md:111,115`.
- *Fix:* "For `main`, the ban reaches the program's theorem, and the executable's theorem keeps it in the form 'the MIR run that explains this process never aborted for lack of heap'. From outside, a heap abort and a stack overflow look the same."

**1.6 — minor.** §1.5, blockquote: "Every fair run of the executable corresponds to a fair run of its MIR (unless the process is killed): the same system calls in the same order, ending the same way."
- *Problem:* It's formatted as a quotation but is a paraphrase, and it drops the exception "apart from the runtime's own for memory, threads, and waiting". It also drops the useful clause "though an overflow counts as terminating".
- *Evidence:* `compiler/backend/refinement/README.md:7`.
- *Fix:* Quote verbatim: "Every fair run of the executable corresponds to a fair run of its MIR, unless the process is killed. Each thread makes the same system calls (apart from the runtime's own for memory, threads, and waiting), requests and replies come in the same order, and both runs end the same way."

**1.7 — minor.** §1.5: "`reserve` (taken when a function's frame is allocated on entry)".
- *Problem:* There is also `reserve (for_scope _)`, which reserves room for a scope, not just the frame on entry.
- *Evidence:* `logic/semantics/machine/src/Machine.antt:59-60`.
- *Fix:* "`reserve` (for a function's frame on entry, or for a scope)".

**1.8 — minor.** §1.4 table: the rows "stack", "heap" and "tables" use informal names.
- *Problem:* The actual constructors are `stack_overflow`, `heap_overflow` and `table_overflow`. `type_overflow` also covers "a term has no value" or a part that is too deep, not just layout.
- *Evidence:* `logic/semantics/language/src/Syntax.antt:259-264`, `logic/semantics/README.md:78`.
- *Fix:* Use the constructor names, and extend the `type_overflow` cause to "a type with no layout, or a term or method too deep to build".

**1.9 — minor.** §1.9(3): "gives a test where a proved build needed ten times the stack of an unproved one."
- *Problem:* The source compares a proved *baseline* build to an unproved *dev* build ("over ten times"). A proved dev build took three times as much.
- *Evidence:* `compiler/backend/README.md:62`.
- *Fix:* "…in a test, a proved dev build used three times the stack of an unproved dev build, and a proved baseline build over ten times."

**1.10 — minor.** §1.7, Linux: "malloc rarely fails … the memory that its runtime claims is lost to the heap … Rattle's theorem excludes killed processes from its scope".
- *Problem:* (a) Rattle programs don't use `malloc`. They use the `heap` crate over `mmap`. (b) What "ours claims" in DETAILS is the main stack, which claims the whole `ulimit -s`. (c) Killed processes aren't excluded: a killed process keeps `always` and `main`'s limit, and only `ensures` says nothing about it.
- *Evidence:* `compiler/backend/refinement/DETAILS.md:11,105,113`. `library/heap/README.md:24`.
- *Fix:* "…under `ulimit -v` or strict overcommit, the room that the main stack claims is lost to the heap. A killed process still keeps its safety properties and `main`'s limit up to the kill. Only `ensures` says nothing about it."

**1.11 — minor.** §1.7: "CompCert: assume it away, then fix it."
- *Problem:* Quantitative CompCert was a separate research fork (Yale), not a change to mainline CompCert, whose assembly semantics still doesn't bound stack. "Then fix it" suggests CompCert itself now does.
- *Evidence:* Carbonneaux et al., PLDI 2014. Unverified against the latest CompCert release notes.
- *Fix:* "CompCert: assume it away; a research extension bounds it."

**1.12 — minor.** §1.2: "Manna and Pnueli formalized it in 1974. Dijkstra's weakest preconditions (1975) made it the default, with the 'weakest liberal precondition' for the partial version."
- *Problem:* Floyd's 1967 paper already proved termination using well-founded sets, and Manna studied total correctness from 1969. Manna & Pnueli 1974 gave an axiomatic treatment, not the first formalization. The term "weakest liberal precondition" comes from Dijkstra's 1976 *A Discipline of Programming*, not the 1975 CACM paper.
- *Evidence:* Floyd 1967 §"termination". Dijkstra 1976. Unverified for the exact first appearance of "wlp".
- *Fix:* "Floyd's paper already proved termination with well-founded orders. Manna and Pnueli (1974) gave total correctness an axiomatic system, and Dijkstra's weakest preconditions (1975; 'weakest liberal' for the partial version in 1976) made it the default."

**1.13 — minor.** §1.6: "the first machine-independent compiler correctness proof. (Rattle's own `exprc` demo … is a deliberate echo of it.)"
- *Problem:* Nothing in the repo says `exprc` echoes McCarthy–Painter. Its README calls it the Rattle counterpart of the Lean `x86-demo`. "Machine-independent" is also an odd qualifier: the usual claim is simply "the first compiler correctness proof".
- *Evidence:* `examples/exprc/README.md:3`. Repo-wide grep for "McCarthy" or "Painter": no hits.
- *Fix:* "(Rattle's `exprc` example, a verified compiler for arithmetic expressions and the counterpart of the Lean `x86-demo`, happens to compile the same kind of language.)"

**1.14 — minor.** §1.2: "Rattle's arithmetic modes (strict, saturating, wrapping) are a direct descendant."
- *Problem:* A lineage claim stated as fact, with no support in the repo. Rattle also has a fourth mode, `any_nan`.
- *Evidence:* `logic/semantics/README.md:12`.
- *Fix:* "Rattle's integer modes (strict, wrapping, saturating) are the same three choices." Mark it as an observation.

**1.15 — minor.** §1.8: "panics, system calls, spawns, waits, wakes, mapping and unmapping pages, and the heap's abort".
- *Problem:* The list omits *remapping*.
- *Evidence:* `compiler/proving/statements/README.md:68`.
- *Fix:* Add "remapping".

**1.16 — minor.** §1.1: "can crash on its first function call".
- *Problem:* The docs use "crash" for something else: hitting a guard page "counts as a crash". "Abort" is the right word, and it's the chapter's own term.
- *Evidence:* `compiler/backend/refinement/DETAILS.md:99`.
- *Fix:* "can abort at its first function call".

---

## Chapter 5. Use it exactly once: linear types

### Overall verdict

The best-grounded chapter I have checked. Every Rattle rule it states traces to `docs/REFERENCE.md:415-432,493`, `docs/GUIDE.md:213-232`, `library/std/README.md:73` or `compiler/borrowck/README.md:3,8,20`. The quotes are verbatim. The observed compiler errors match the experiments' compile and status notes exactly: three errors, the stated locations, six refused programs with the stated messages. The history is largely accurate (Girard 1987, Wadler 1990, Baker 1992, Strom–Yemini 1986, DeLine–Fähndrich 2001, Honda 1993, Caires–Pfenning 2010, Tov–Pucella 2011, Linear Haskell 2018, and RFC 1066 with the Leakpocalypse). The problems are selective reporting and overclaiming:
- It leaves out two of the experiment's own headline caveats. A `panic!` with a live linear value compiles, so "exactly once" and "every exit" are false as stated. And in unproved builds, `finish` on a non-empty stack compiles and silently leaks about 700 MB.
- It says the lock-level tokens make wrong-order locking a type error, which the crate's own API doesn't support.
- Its summary says experiments confirmed refusals for all six patterns, but two patterns were never tried.
- The opening V8 bug is unsourced, and "rated critical" appears nowhere in the author's materials.

### Findings

**5.1 — major.** §5.1: "In December 2026 a memory-corruption bug was reported in the JSON parser of V8 … It was rated critical."
- *Problem:* No citation (CVE, Chromium issue or advisory) is given. The only source among the author's materials is the experiment's own notes, which doesn't say "critical". A web search found no matching advisory, only a 2014 Node/V8 deep-JSON stack-overflow DoS. The book's lead example must be verifiable.
- *Evidence:* the JSON decoder experiment's notes and another of the author's notes. Web search for "V8 JSON.parse vulnerability December 2026": no match. Unverified.
- *Fix:* Add the CVE or Chromium bug ID and drop "rated critical" unless the advisory says it. Otherwise, rephrase as "A December 2026 V8 `JSON.parse` vulnerability, as described in the author's notes, …" and soften the details to what can be sourced.

**5.2 — major.** §5.4, Rule 4 ("The checker considers *every* control-flow path, so a linear value must be consumed on each one"). Also §5.6, Pattern 1 ("The type checker guarantees that every exit from the decoder calls one of these"), and the chapter's title thesis "exactly once".
- *Problem:* The experiment found that a `panic!` with the linear stack still live is **accepted** (mutant m12). Finding 3 says the checker "does not treat `panic!` as a loss". So panicking paths are exempt, and Rattle's linearity is really "no implicit drop on any normal exit". The chapter mentions only the narrower rule about a `_` pattern in a panicking match arm, which leaves readers with the opposite impression. This also undercuts §5.5's "not very hard to add". The reason Rattle can do it cheaply is that it has **no unwinding**: a panic kills the process with `SIGILL` and runs no destructors. In Rust, unwinding through a linear value is the central unresolved obstacle to linear types.
- *Evidence:* the JSON decoder experiment's compile notes: mutant table row m12, and finding 3. `docs/GUIDE.md:236` ("There is no unwinding"). `docs/REFERENCE.md:438`.
- *Fix:* Add to Rule 4: "Panics are the exception. A panic ends the process without unwinding, so a linear value that is live at a `panic!` is simply abandoned, and the checker accepts it (the experiment confirmed this). Only `#[total]` or `#[never_panics]`, which need proofs, rule that path out." In §5.5, add: "This is cheap in Rattle because nothing unwinds. In Rust, a panic unwinds and runs drop glue, and what to do with a linear value during unwinding is the main reason Rust has never adopted linear types." Change "every exit" in Pattern 1 to "every exit except a panic".

**5.3 — major.** §5.6, Pattern 1 ("The type rule and the contract work as a pair"), and §5.4, Rule 5 ("The *proof* shows that every caller only disposes of an empty ring").
- *Problem:* The chapter never mentions the experiment's most important negative result. In an `--unproved` build, `requires` is never checked, so `unwind` replaced by `self.finish()` on a non-empty stack (mutant m5) compiles, passes all 281,036 self-checks, and leaks frames: max RSS was 704,856 KB against 10,956 KB for the good build. "The pair" only exists in a proved build. Readers who take §5.1's "you don't need to write a single contract to get this protection" as the whole story will over-trust unproved builds. A related omission: unproved plain-Rattle builds have no run-time bounds or overflow checks at all (finding 6).
- *Evidence:* the JSON decoder experiment's compile notes (m5 row and bench output, findings 2 and 6) and status notes (the proof closes it at both call sites).
- *Fix:* After Pattern 1, add: "The experiment shows where the line falls. Replacing `unwind` with a bare `finish()` still type-checks, because the value *is* consumed, and in an unproved build nothing checks `finish`'s `requires`. That mutant passed the whole self-check while leaking about 700 MB over a million rejected inputs. Only the proof of the `requires` closes it, and with proofs on, it does."

**5.4 — major.** §5.6, Pattern 3: "A program that takes locks in the wrong order fails as an ordinary type error … This is the capability idea from Vault's keys."
- *Problem:* The token API doesn't enforce lock order in general.
  - `acquire_app` needs only `&Level0`, and the root token stays alive throughout, so `acquire_app(&l0)` *after* `acquire_hub(&l1)` compiles. That acquires level 1 while holding level 2.
  - Release order isn't enforced either: `release_app(l1)` before `release_hub(l2)` compiles, because the `&l1` borrow ended at the call.
  - The tokens aren't tied to any actual mutex.
  - The skip-level helpers (`acquire_hub_root(&Level0)`, `acquire_queue_app(&Level1)`) show the API is about "holding *some* lower token", not "currently at the highest level".
  - The single refused case (`bad_lock_order.rt`) passes a `&Level2` where a `&Level1` is expected. That shows only that specific misuse is caught.
  
  The toy also orders levels upward (1, then 2), while std's `Mutex<T, Leveled>` takes locks "from the highest level to the lowest", so "a stronger version" of the same thing is misleading. Vault's keys are flow-sensitive held-key sets, which these tokens aren't.
- *Evidence:* the concurrency experiment's source and its bad-lock-order program. `docs/GUIDE.md:250`, `docs/REFERENCE.md:460`.
- *Fix:* "Passing the wrong capability is an ordinary type error (`expected &Level1, found &Level2`), and forgetting to release is a linearity error. But tokens like these don't stop you from acquiring a lower level later while you still hold the root token, and they don't enforce release order. For real ordering, Rattle's `Mutex<T, Leveled>` has the program logic prove that locks are taken from the highest level to the lowest (Chapter 10)."

**5.5 — major.** §5.9: "The main uses are obligations, exactly-once protocols, capability tokens, give-back-on-failure, kept promises and typestate. [The author's experiments] confirmed the compiler rejects broken variants of each, even with proofs switched off."
- *Problem:* No experiment exercised Pattern 5 (std's `Promise`) or Pattern 6 (typestate). The typestate code in §5.6 is hypothetical, and as written it contains a bug (finding 5.6). Give-back-on-failure is covered only indirectly, by mutant m3.
- *Evidence:* the JSON decoder experiment's mutant table. The concurrency experiment's status notes ("Enforced by types") list six programs, all reply/tx/lock. Neither experiment's set of broken programs includes a promise or typestate program.
- *Fix:* "The author's experiments confirmed refusals for obligations, exactly-once tokens, capability tokens and give-back-on-failure, even with proofs switched off. The promise and typestate examples follow from the same rules but weren't run."

**5.6 — minor.** §5.6, Pattern 6: `struct Closed;            // droppable`.
- *Problem:* By the chapter's own Rule 1, a struct without `#[derive(Drop)]` (or `Copy`) is linear, so `Closed` as written can't be dropped.
- *Evidence:* `docs/REFERENCE.md:415-417`.
- *Fix:* Write `#[derive(Drop)] struct Closed;`.

**5.7 — minor.** §5.1, code listings.
- *Problem:* The `Stack` shown, with `limit` and `ghost bounded`, is the decoder source's. The broken functions build `Stack { frames: Vec::new() }`, which matches a different, one-field `pub struct Stack` in the early-return broken program. As printed, BROKEN 1 wouldn't compile against the `Stack` shown, for reasons unrelated to linearity. The chapter also omits that the first run was refused for a *visibility* error ("`Stack` is less visible than the item that shows it"), which masked the linearity errors until `Stack` was made `pub`. The quoted error message has a line break that the real one doesn't.
- *Evidence:* the decoder source, the early-return broken program, and the experiment's compile notes ("First attempt").
- *Fix:* Show the broken file's own `pub struct Stack { frames: Vec<Frame> }`, or say the listing is simplified. Add a sentence about the visibility error, which is itself a nice Rattle-versus-rustc difference. Print the message on one line.

**5.8 — minor.** §5.7: "Rattle's `Vec` … Its `extend` takes only droppable items."
- *Problem:* `Vec`'s own `extend` hides `Extend`'s and takes elements. It's the `Extend` *trait* that requires `Drop`.
- *Evidence:* `library/std/README.md:156`.
- *Fix:* "The `Extend` trait takes only droppable items, so linear items are pushed one at a time."

**5.9 — minor.** §5.4, Rule 3: "Anything that *owns* a linear value is linear, unless it consumes that value itself in a custom way."
- *Problem:* A type with a linear field can never have `Drop`, custom or derived. It stays linear and can only offer a consuming method, such as `Ring::destroy_empty`. The "unless" suggests a way out that doesn't exist.
- *Evidence:* `docs/REFERENCE.md:432`, `tests/programs/linear/src/main.rt`.
- *Fix:* "Anything that owns a linear value is linear. It can offer a method that takes itself apart, but it can't become droppable."

**5.10 — minor.** §5.1 says "These errors come from the type checker", while §5.5 says "this lives in the borrow checker".
- *Problem:* The two sections disagree. The message is emitted by `compiler/borrowck/src/error.rt`.
- *Evidence:* `grep` of the message: `compiler/borrowck/src/error.rt`, `compiler/borrowck/tests/lost.stderr`.
- *Fix:* In §5.1, say "come from the front end's move checker (part of the borrow checker), not from the verifier".

**5.11 — minor.** §5.5: "If the checker had a bug and let a linear value leak, no theorem would become false, because the theorems never claimed that values aren't leaked".
- *Problem:* The conclusion is supported (`borrowck/README.md:3`), but the reason given is incomplete. The deeper reason is that proofs are checked against MIR, which has no drops, independently of the borrow checker's verdict.
- *Evidence:* `logic/semantics/README.md:18`, `compiler/borrowck/README.md:3`.
- *Fix:* Add "…and because the proofs are checked against the lowered MIR, whatever the borrow checker concluded."

**5.12 — minor.** §5.3, Clean: "Uniqueness looks at the *past* … linearity constrains the *future*. They're two views of the same idea."
- *Problem:* The past/future framing is right, but the standard modern account treats them as *duals*, not the same idea. A unique value may be duplicated, losing its uniqueness, and a linear one may be produced by sharing.
- *Evidence:* Marshall, Vollmer & Orchard, "Linearity and Uniqueness: An Entente Cordiale", ESOP 2022.
- *Fix:* "…They're duals, and recent work treats them as complementary guarantees."

**5.13 — minor.** §5.3, Move: "The Move language … 2019 onward … gives each type a set of *abilities*: `copy`, `drop`, `store` and `key`."
- *Problem:* The 2019 white paper used `resource` struct kinds. The four-ability system replaced them around 2020.
- *Evidence:* Blackshear et al. 2019, Move language changelog. Partly unverified (exact release).
- *Fix:* "Move (2019; its 'abilities' system since about 2020) …"

**5.14 — minor.** §5.2: "Rattle's `Drop` and `Copy` traits play the role of Girard's `!`."
- *Problem:* `!` restores weakening and contraction *together*. `Drop` alone restores only weakening, which is closer to an affine modality.
- *Evidence:* Girard 1987.
- *Fix:* "`Drop` and `Copy` split Girard's `!` into its two halves: `Drop` restores weakening, and `Copy` contraction."

**5.15 — minor.** §5.3: "Rust's lifetimes and borrowing come straight out of this line."
- *Problem:* Overstated. Rust credits Cyclone's regions as an influence, but its borrow checking has other roots as well.
- *Evidence:* Unverified. Interpretation.
- *Fix:* "Rust's lifetimes owe a clear debt to Cyclone's regions."

**5.16 — minor.** §5.6, Pattern 4: "Rust has a few APIs in this style, such as `Vec::push_within_capacity`".
- *Problem:* That method is unstable (nightly only).
- *Evidence:* Rust std docs: unstable feature `vec_push_within_capacity`.
- *Fix:* Add "(unstable)", or cite a stable example such as `Rc::try_unwrap` or `Arc::try_unwrap`, which return the value on failure.

---

## Cross-chapter notes

- Chapter 1 finding 1.3(e) matters for Chapter 10: the outline promises deadlock freedom, and the docs restrict it to a `#[total]` `main` that can do no IO. Both chapters should state that limit.
- Chapter 5's §5.7 ("a run that stops early consumes nothing and violates no type rule") agrees with Chapter 1. Finding 5.2 (panics abandon linear values) is the same "stopping is permitted" lesson, and could cross-reference §1.4.

## Counts

| Chapter | Critical | Major | Minor |
|---|---|---|---|
| 1 | 1 | 3 | 12 |
| 5 | 0 | 5 | 11 |

---

## Resolution

Applied on 2026-12-19 by editing `chapters/ch01.md` and `chapters/ch05.md` in place. Every finding was checked against the cited sources before applying.

### Chapter 1

- **1.1 (critical) — applied.** §1.4 now lists strict overflow, a pointer leaving its block, and a data race as faults, and adds a paragraph that use after free and heap overruns aren't MIR faults ("needn't fault on the machine", `logic/README.md`), ruled out by the logic's ownership accounting and std's contracts.
- **1.2 (major) — applied, expanded.** §1.5 is rewritten with two subsections. *Stack and tables* quotes `runs_out` from `Machine.antt` (all five clauses) as the only nondeterministic abort points. *Heap* explains that MIR has no allocator, that the `heap` crate returns null when refused, and that callers such as `Box::new` reach `alloc::out_of_memory` → intrinsic `heap_overflow()` → `abort heap_overflow` (quoted from `library/alloc/src/alloc.rt`). It gives both routes there: Linux refused (the platform allows that reply) and the allocator giving up on its own (`guarantees/README.md`). A new subsection quotes `DETAILS.md` ("can't invent a lack of memory…", "MIR itself may abort for lack of heap though Linux has refused nothing"), and a table contrasts the two mechanisms. The §1.4 table row, the §1.1 preview, and the §1.11 summary (now two bullets) are updated to match. §1.8 notes that the heap ban works *because* the abort is an explicit statement that a proof can show unreachable.
- **1.3 (major) — applied.** The §1.8 box is restated along the suggested lines: `type_overflow`; hanging system calls; kills; refusal at startup under `ulimit -v`; "its limit allows" instead of "in the permitted order"; MIR-run phrasing for the heap. Two cautions follow it: a limit says nothing of order, and deadlock freedom holds only for a `#[total]` `main`, which can't read or write, so IO programs get only the safety half. It also notes that the heap ban must come from a crate default or a limit file, since a function limit is refused beside its own `#[total]`. One sub-point was not added: `threads_return` is dropped from the executable's `ends`. That detail is too fine for this chapter, and the "fair run … ends" wording no longer claims it.
- **1.4 (major) — applied.** §1.3 now separates "satisfied by a run that has done nothing *yet*" (prefix closure) from "satisfied by stopping, unless stopping is the bad thing". It uses `#[never_panics]` as the counterexample and calls the permission of aborts a specification choice. The §1.1 list item and the summary bullet are adjusted.
- **1.5 (minor) — applied** in §1.8, with the "MIR run that explains this process" wording and `has_cause`.
- **1.6 (minor) — applied.** The verbatim quotation of `refinement/README.md` now replaces the paraphrase.
- **1.7 (minor) — applied** (`reserve` for a frame or a scope; the code listing shows `for_scope`).
- **1.8 (minor) — applied.** The table uses the constructor names, with the broader `type_overflow` cause, and cites `Syntax.antt`.
- **1.9 (minor) — applied** (three times for proved vs unproved dev; over ten times for a proved baseline build).
- **1.10 (minor) — applied.** No `malloc` (the `heap` crate over `mmap`). "What ours claims" is now the main stack. A killed process keeps `always` and `main`'s limit, and only `ensures` is silent.
- **1.11 (minor) — applied.** The heading is now "assume it away; a research extension bounds it", plus a sentence saying that Quantitative CompCert is separate from mainline.
- **1.12 (minor) — applied.** Floyd's well-founded termination proofs are mentioned; Manna–Pnueli are described as giving an axiomatic system; "weakest liberal" is attributed to the 1976 book (added to further reading).
- **1.13 (minor) — applied.** The `exprc` "deliberate echo" claim is replaced with the README's own description (the counterpart of the Lean `x86-demo`). "Machine-independent" is dropped.
- **1.14 (minor) — applied.** The lineage is marked as my reading, and `any_nan` is mentioned.
- **1.15 (minor) — applied** (remapping added).
- **1.16 (minor) — applied** ("abort at its first function call").

### Chapter 5

- **5.1 (major) — applied differently.** No advisory or bug ID exists anywhere in the author's experiments or reports. The only source is the JSON decoder experiment's notes. §5.1 now attributes the description to notes from an earlier experiment by the author, says that no advisory was found, and drops "rated critical". A later mention in §5.4 now reads "the category the experiment's notes describe".
- **5.2 (major) — applied.** Rule 4 is retitled "Every normal path counts". It gains a "Panics are the exception" paragraph: there is no unwinding (`REFERENCE.md`), mutant m12 was accepted, and only a `#[total]`/`#[never_panics]` proof closes that path, which ties back to Chapter 1. It also notes the stricter match-arm quirk; its explanation is marked as a guess. §5.5 now explains that the move checker is cheap *because* nothing unwinds, and contrasts this with Rust's unwinding problem (marked as my reading). Pattern 1 now says "every exit … except a panic". The summary and §5.8 are updated.
- **5.3 (major) — applied.** After Pattern 1, a new paragraph walks through the mutant table, with m5 in detail: accepted unproved, `requires` not checked, all 281,036 self-checks passed, 704,856 KB vs 10,956 KB max RSS, a leak and not corruption. It adds that the real Bazel build of the safety-only variant proved `finish`'s `requires` at both call sites and `#[total]` for the decoder (per the experiment's status notes). Rule 5 and §5.8 state that unproved builds check no `requires`, and a new summary bullet says the same. §5.1's "you don't need a contract" now points ahead to these gaps. The reviewer's side note about no run-time bounds or overflow checks is not repeated; it belongs to the chapter on proofs and unproved builds rather than to linearity.
- **5.4 (major) — applied.** Pattern 3 now claims only that the wrong capability is a type error and a forgotten release is a linearity error. It spells out the gaps (late `acquire_app(&l0)`, release order, no tie to a mutex, the skip-level helpers), contrasts this with Vault's flow-sensitive held-key sets, and quotes GUIDE.md on `Mutex<T, Leveled>` (highest to lowest, noting the toy counts upward). "Stronger version"/"approximation" is removed.
- **5.5 (major) — applied.** The summary now lists exactly which patterns were exercised. Give-back-on-failure is marked "through one mutant" (m3). Promise and typestate are marked as not run, and Pattern 6 says it is a sketch.
- **5.6 (minor) — applied** (`#[derive(Drop)] struct Closed;`).
- **5.7 (minor) — applied.** A note explains that the broken file declares its own one-field `pub struct Stack`. The visibility-error first attempt is described as a Rattle-vs-rustc difference. The error message is printed on one line, as in the experiment's compile notes.
- **5.8 (minor) — applied** (the `Extend` trait requires `Drop`; `Vec`'s own `extend` hides it).
- **5.9 (minor) — applied.** The text now says the type can offer a take-apart method but can't become droppable, and cites the observed m9 refusal.
- **5.10 (minor) — applied** ("the front end's move checker (part of the borrow checker)").
- **5.11 (minor) — applied** (proofs are checked against the lowered MIR, which has no drops).
- **5.12 (minor) — applied** (duals; Marshall, Vollmer & Orchard 2022, added to further reading).
- **5.13 (minor) — applied** (`resource` kinds first, abilities since about 2020).
- **5.14 (minor) — applied** (`Drop` = weakening, `Copy` = contraction, as two halves of `!`; `Drop`-only is affine).
- **5.15 (minor) — applied** ("owe a clear debt to Cyclone's regions").
- **5.16 (minor) — applied.** `Rc::try_unwrap`/`Arc::try_unwrap` are now cited as stable examples, and `push_within_capacity` is kept and marked unstable.

### Additional correction found while checking

- The reviewer's 5.3 note and the old Pattern 1 text both relied on the compile notes' summary line "6 of 9 refused". The mutant table in the same file lists eleven mutants: seven refused, four accepted (m10 and m7 as expected, m12, m5). The chapter now follows the table.

### Cross-chapter notes

- The deadlock-freedom limit (a `#[total]` `main` can do no IO) is now stated in Chapter 1 §1.8, with a pointer to Chapter 10. Chapter 10's author should state it too.
- Chapter 5's panic exception now cross-references Chapter 1's "stopping is a permitted outcome".
