# Appendix A. The trust ledger

<p class="pin">Describes Rattle at commit <code>3237c1496</code> (17 December 2026).</p>

> A proof moves doubt. It doesn't remove it. This appendix lists where the doubt ends up.

Chapter 1 argued that "verified" describes a pair: a program and a statement. This appendix lists the third thing in that sentence, the parts that have to be right for the pair to mean anything. Rattle's own one-line summary is in `rattle/docs/THREAT_MODEL.md`:

> Given a correct trusted base, Rattle is designed so that you can trust a program without reading its proofs, even if their author is careless or looking for a shortcut.

and, from `rattle/docs/THREAT_MODEL_DETAILS.md`:

> Rattle defends against a wrong proof. It doesn't defend against a wrong specification, a bug in its own trusted parts, or an attacker on the build machine.

The tables below do three things. They list the main trusted components of a Rattle verdict (A.2) and of an AnTT verdict on its own (A.3). They list the assumptions about the machine and kernel that nothing checks at run time (A.4). And they list the components that are *untrusted by design*: a bug in one of those costs a missing proof, a failed build, or a slower or hungrier program, not a false theorem. One caveat, the lifetime bounds of a returned closure, is in the table (A.5). Section A.6 is a checklist for reducing your reliance on the first three lists.

Paths are relative to [Rattle's repository](https://github.com/anthropics/rattle). "Source" names the file that states the trust, not necessarily the code that implements the component.

## A.1 How to read a row

Each row says what the component is, why no proof covers it, the worst outcome the docs name for a bug there, what you can do about it today, and where the docs say so. To keep the tables narrow, the Source column abbreviates four files: **TM** is `rattle/docs/THREAT_MODEL.md`, **TMD** is `rattle/docs/THREAT_MODEL_DETAILS.md`, **RR** is `rattle/compiler/backend/refinement/README.md` and **RD** is the `DETAILS.md` beside it. Section names follow in parentheses.

Three words recur. A *verdict* is the final step of a proved build, which links the crates' theorems, checks them and writes the executable. A *theorem* here means a crate's or program's statement that AnTT checked. The *adversary* is the author of `proofs/`. `THREAT_MODEL_DETAILS.md` says: "The adversary is the author of `proofs/`, who may be wrong, lazy or looking for a shortcut within the language." Everything else, including `src/`, `specs/`, build files and the build machine, is out of scope as an attacker.

## A.2 The ledger for a Rattle verdict

### What you must read yourself

These aren't bugs in Rattle. They are the part of the trusted base that only you can check, because they *are* the statement.

| What it is | Why trusted | A bug could cause | Reduce reliance | Source |
|---|---|---|---|---|
| `main`'s contract, and every clause it cites | It's the statement being proved | A true theorem about the wrong property. "A weak `ensures` says little, and a `requires` that no caller can meet says nothing." | Write the claim yourself in AnTT and prove by `refl` that `main-guarantee` equals it (A.6) | TMD ("Checking what a contract says") |
| A crate's `specs/`, and any `lemmas/` that specs import | Contracts mean what these definitions say | Same as above. A tactic, instance or `unfold` in a spec can choose differently between builds | Read `specs/` as code. Prefer plain `abbrev` definitions over tactic-built ones | TM; TMD ("Contracts that mislead") |
| `proofs/Invariants.antt` descriptions of statics and thread locals | "The compiler holds that to the item's type, but its author picks the model" | A library theorem resting on a wrong description; a program's verdict checks it | Get a program verdict rather than relying on a library theorem | TMD ("Some claims cover less than they seem to") |
| Each `impl Owns` a theorem mentions | "No law constrains how one decodes a value" | A contract that reads as strong but decodes to something weak | Read the `Value`, `decode` and `definition` members | `rattle/logic/README.md` ("What to read") |
| Dependencies' source, macros and Bazel modules | "A hostile `src/`, `specs/`, build file or command line" is out of scope | A dependency's macro can declare items in your crate, even `main`. A hostile Bazel module "can make any claim pass" | For Bazel modules, "copy an untrusted library's files under a build file of your own". The library's source and macros still have to be read | TMD ("The adversary") |

### The proof checker

| What it is | Why trusted | A bug could cause | Reduce reliance | Source |
|---|---|---|---|---|
| AnTT's main kernel (`antt/kernels/judge`) | It decides every "yes". It is new, and "no person has read it line by line" | Accept a false proof. AnTT reports at least five wrong answers from this kernel after it landed, at least four of them proofs of ⊥, all since mended | Recheck with the proved kernel through `antt-core` (A.3). Bound memory: two faults were 32-bit wraparounds at tens of GiB | TM; TMD ("How it has been tested"); `antt/docs/overview.md` ("How it has been attacked") |
| AnTT's elaborator | It decides "which statement a text means", and "no second program checks" that | Prove a different statement than the text reads. "Over 130 reached its trunk," by cause | Run `rattle` under an outside bound on resident memory, "such as 15 GiB". Print core terms for important statements | TMD ("How it has been tested"); `antt/docs/what-accepted-says.md` |
| AnTT's cache and interface files | Cached items are admitted on trust. AnTT calls it "its weakest part" | Accept a false statement from stale files. "Over half of the false statements that it is known to have accepted came through the cache" | Every step starts with an empty cache folder of its own. Bazel's steps do; `.dev` doesn't | TM ("Known holes"); TMD |
| What AnTT infers in or beneath an allowed axiom | Tactics, instances, implicit arguments and `unfold` can come out differently between builds | A false verdict whose printed axiom doesn't show the reading the proof used: "its printed type may not show this". Demonstrated "including under Bazel" with a contrived axiom. In a related cache fault, a false verdict printed the axiom's true reading | Write those parts out explicitly. Give every step and crate the same library list, in the same order | TM ("Known holes"); TMD ("How it has been tested") |
| Rattle's interface to AnTT (the facade) | Each call into AnTT is assumed to return or abort | Prove a different statement, or rely on a non-returning call. "About 140 axioms" in `rattle`'s own verdict come from these calls | None at the user level | `rattle/compiler/antt/src/facade.rt`; TMD ("What the compiler's own proofs say") |
| Axioms a build lists (`Prim.Axiom.lem`, `Prim.Axiom.ac`, or a library's) | Assumed without proof. AnTT "expects" consistency with LEM and choice "but hasn't proved it", and "the usual Cartesian cubical model, which it otherwise relies on, refutes excluded middle" | "A false axiom proves any contract" | Avoid them. The logic, library and compiler use none. Read the verdict's printed axioms | TM; TMD ("With axioms in proofs") |
| Foreign functions' contracts | Each becomes an axiom | "One false axiom voids every guarantee, including memory safety" | Read `NAME.verdict.axioms` as the logic means it, not as C. Give imports `&mut` or `requires*` | TM ("With foreign code"); `rattle/logic/foreign/README.md` |

### The definitions

| What it is | Why trusted | A bug could cause | Reduce reliance | Source |
|---|---|---|---|---|
| MIR's semantics | All contracts are proved of MIR | "Make a theorem mean less than it seems to" | Read it first; it is the base of the reading order | `rattle/logic/semantics/README.md` |
| `IsVerified`: the statement of a program's theorem, with its claims, limits, call table and loader | It's what "verified" means | A program theorem weaker than intended. It "covers only `main`'s contract" | Read `Verified`, `Guarantee`, `Limit`, `Calls`, `Crates`, `Typed` | `rattle/logic/guarantees/README.md` ("Reading order") |
| The program logic's definitions: `assertions`, `triples`, `ownership`, `specs`, `linux/signatures`, `linux/inputs`, `descriptions`, `generated`, and `glue`'s `pub from` lines | Every contract other than `main`'s is stated in the logic | Make library contracts mean something else. "A mistake in the logic … can't make [`IsVerified`] false, unless `main`'s clauses cite it" | Rely on program verdicts, whose statement uses only MIR's semantics | `rattle/logic/README.md` ("What to read"); the quote is from `rattle/logic/guarantees/README.md` |
| The standard library's contracts (`core`, `alloc`, `heap`, `global`, `std`) | MIR has no aliasing rules and treats the heap as library code | Heap overflow, use after free or double free. These are "ruled out by the contracts of `core`, `alloc`, `heap`, `global` and `std`, and not by this list" | None; this is a design choice (Chapter 3) | TMD ("What a proved build guarantees") |
| The statement of the backend's theorem (`IsCompiledFrom`, `IsBuiltFrom`) | It's what "compiled from" means | "Let an executable pass that doesn't match its MIR" | Read `Behavior.antt`, `Executable.antt`, `Claim.antt`, `Program.antt` | RR and RD ("Reading order") |
| The description of Linux's system calls | Calls are described, not proved | "Describe a kernel other than yours" | None at the user level | TMD ("What is trusted"); `rattle/logic/linux/calls` |
| `logic/assembly`'s description of each instruction, for an `asm fn` | The executable runs the machine code, not the body | "Run code that doesn't do what was proved" | Avoid `asm fn`. The backend's proof checks this description against the x86 model | TMD; `rattle/logic/assembly/README.md` |
| The model of x86-64 and Linux | Its Lean twin is tested, "often on an emulated processor", and "we take the copy that our proofs use to be equal" | Theorems that say nothing about real runs the model misses, "even about memory safety" | Stay inside the covered processors and kernel (A.4) | TM ("The machine"); `x86-model/x86-user/docs/CLAIM.md` |

### The compiler and the build

| What it is | Why trusted | A bug could cause | Reduce reliance | Source |
|---|---|---|---|---|
| The front end: parsing, name resolution, type checking, macros, constants, dialects, lowering to MIR | "The source language has no formal semantics yet, so the steps down to MIR are best effort" | Prove a different program. It "silently miscompiles some programs"; an audit found "about 40 bugs" | Read the known miscompilations list. Avoid the constructs it names | TM ("Known bugs in the front end"); TMD |
| How the compiler reads a contract | The text of a clause becomes an AnTT statement with no independent check | "Prove a different statement". Attacks found clauses that "name the wrong bound or bind fields in the wrong order" | Use `refl` against your own statement (A.6). Avoid the misleading forms in Appendix B | TMD ("What is trusted", "How it has been tested") |
| The prover's steps and the command line | They decide that what AnTT accepted is the verdict's crates, and write the file and the axioms list | "Prove one program and compile another", or fail to report an axiom | Use Bazel. Go by the axioms the verdict prints, not a possibly stale `.axioms` file | TMD ("What is trusted") |
| The `rattle` executable itself, with the AnTT and musl libraries it links | "The backend's source is verified, but the executable that you run is not" | "Give a compiler that doesn't match its source, and that can pass any proof, its own included" | Recheck proofs with AnTT alone and compile with the bootstrap backend (A.6) | TM; `rattle/bootstrap/README.md` |
| The bootstrap: AnTT and its Rust toolchain, the reference front end, `bootstrap.sh`, `steps.sh`, `assemble.sh`, `mounts/generate.sh`, shell tools | Stage 1 is built by AnTT running a compiler written in AnTT | A wrong stage-1 compiler, and so a wrong chain. The stage-1 theorem "assumes that the reference's MIR never faults, which we don't prove" | Stage 5 must match stage 4 byte for byte. My reading: that catches a non-deterministic or unstable compiler, not one that is consistently wrong | `rattle/bootstrap/README.md`; `rattle/bootstrap/BACKEND.md` ("What is trusted") |
| Bazel, Rattle's rules, their caches | They pick inputs and pass results between steps | "Supply a stale proof, or the wrong table of system calls" | Clean rebuild after any edit made during a build | TMD ("What is trusted") |
| SHA-256, and shorter hashes in places | AnTT's cache and the list of logic libraries go by it | A collision could pass a verdict for earlier text. "An author can also make them collide" for weak checksums | A verdict refuses two items with one id among those it hashed | TMD ("What is trusted"); `rattle/compiler/cli/rattle/src/ids.rt` |
| How the front end and the prover read the compiler's own source and contracts | Same reason as the front end | "Prove another compiler than the one that runs" | None at the user level | TMD ("What is trusted") |
| Symbolic links into `third_party` (parts of the logic and specs) | "Each is trusted, and hashed, as the file at the link's place" | A different file than intended | "Unpack the source with a tool that keeps links" | TMD ("What is trusted") |
| Prechecked proofs (`--define checked=take`) | "Nothing checks them again" | "Make any claim pass" | Don't use it, or trust whoever produced them | TMD ("What is trusted") |

### The compiler's own proofs, read carefully

The compiler is written in Rattle and has contracts, so it might seem to remove itself from the ledger. It doesn't, for the reasons in `THREAT_MODEL_DETAILS.md` ("What the compiler's own proofs say"):

| Claim | What it actually covers |
|---|---|
| "From MIR to bytes" | If the function that makes a verdict's executable returns bytes, they meet `IsBuiltFrom`. "Nothing says that a build succeeds, ends or optimizes anything." |
| The front end, prover and command line | Proved to have no undefined behavior "if each call of AnTT is safe". None of their contracts "relates source to MIR, or a contract to its statement." |
| `verified`, the compiler without its prover | Has a full verdict for its MIR-to-executable step, given MIR that "has all that it names, gives each static a value of its type, and never faults", which the filter doesn't check |
| `rattle`'s own verdict | The weaker kind, with foreign code (AnTT, linked as a Rust library), so it is about MIR alone and lists about 140 axioms. "The bootstrap's binary isn't made by that verdict." |
| "Doesn't panic" outside AnTT | Rests on `AnttMayPanic` being opaque to every proof. "So the claim rests on that opacity, and isn't a theorem." |

## A.3 The ledger for an AnTT verdict

A Rattle verdict inherits all of this. You also meet it directly when you run `antt check` or `antt-core` yourself. The table follows `antt/docs/overview.md` ("What a verdict rests on") and `antt/README.md` ("Trusted base"). Line counts are AnTT's own, as of 2026-12-16.

| For the claim | It rests on | Size (lines) | Reduce reliance | Source |
|---|---|---|---|---|
| "This term has this type", `antt check --no-cache` | The main kernel (its heap, bytecode compiler and interpreter), the code that hands it terms (`door`, `wire`, `session/kernel.rs`), the tables of `antt-terms`, seven built-in definitions "that only a test checks", rustc, std's threads and atomics, the allocator (`mimalloc`), `libc`, and any enabled native extensions with `num-bigint` | 17,238 + 8,233 | Recheck with `antt-core` | `antt/docs/overview.md` |
| The cache, on by default | The cache folder's integrity, the reader of checked files, the rules for what may be skipped | 5,453 + 18,601, and part of 50,574 | `--no-cache`, or an empty `ANTT_CACHE_DIR` per run | `antt/docs/what-accepted-says.md` |
| "None of these finished terms proves ⊥", by `antt-core` with the proved kernel | The proved kernel's theorem statement; its driver; that its heuristics depend only on their arguments; Charon, Aeneas and Lean's kernel; `num-bigint`; rustc and the allocator. *Not* the main kernel, the cache or the elaborator | 1,586 + 4,179 unproved, of 16,574; 2,985 for the verdict | This is the reduction | `antt/docs/overview.md`; `antt/docs/core-checker.md` |
| "This text means this term" | The elaborator and any plug-in, "as in Lean and Agda" | 410,123 | `antt print FILE NAME`, or `antt-core --show NAME`, and read the core term | `antt/docs/what-accepted-says.md` |
| Axioms are the ones you allowed | The check lists axioms by name. "An accepted axiom whose type changes stays accepted" | — | Read each axiom's printed statement, not just its name | `antt/docs/what-accepted-says.md` ("Axioms") |
| Build configuration | "Hosts should build AnTT with `overflow-checks = true` so that wrapping arithmetic does not yield proofs of `⊥`" | — | Use x86-64 Linux builds with overflow checks; other targets "have had no more than trial runs" | `antt/README.md`; `antt/docs/overview.md` |

The proved kernel's theorem is narrower than its name suggests. From `antt/docs/overview.md`: it is about "its own rules, which are looser than AnTT's on universe levels, sealing and annotations … and stricter elsewhere, so the consistency of AnTT's own rules doesn't follow." It "gives no model under any axiom". "The kernel was written from the main one's code, so where the theorem is silent it is no independent judge." And "neither the proof nor our patches of the translators are published, so you have our word for it."

What exit status 0 from `antt-core` does *not* say, from `antt/docs/core-checker.md` ("What it does not say"):

| Not said | Why it matters |
|---|---|
| That a project is accepted | A refused module may have left no file, or an old one. Ask for the theorem by name |
| That a file is of today's source | Stale files pass |
| That a refused folder is wrong | A cache folder can keep stale files that `antt check` skips |
| That an allowed axiom states what you mean | `--allow-axioms` goes by name, and outside `Prim` the input chooses the statement |
| That an item over an allowed axiom has a model | The proved kernel's theorem gives none there |

Chapter 14 tells the history behind this table: the LCF architecture, the de Bruijn criterion, and Pollack's question of how to believe a machine-checked proof.

## A.4 Assumptions about the machine and the kernel

Nothing checks these at run time, and "a program can break some of them itself" (`THREAT_MODEL.md`). They come from `THREAT_MODEL_DETAILS.md` ("The machine") and `rattle/compiler/backend/refinement/DETAILS.md` ("What is assumed"). The full list is longer; this table keeps the ones a user can check or violate.

| Assumption | If it's false | Proved? | Source |
|---|---|---|---|
| The processor is x86-64-v3 that the model covers (Intel from Haswell or Gracemont, AMD from Zen), with no feature newer than the model; AVX-512 parts if `--processor` asks for them | Undefined. On a processor without the requested AVX-512 parts it "may die by `SIGILL`" | Tested | TMD; RD |
| The kernel behaves as Linux 6.18 intends, with no chip or kernel defect | "Other releases differ, as in loading, signals and how threads end" | Tested (Lean twin) | TMD |
| No debugger, tracer or uprobe; no other process changes memory, registers or stack limit | Anything | Assumed | TM |
| The program never opens a special file, such as `/proc/self/mem`, even through a symlink, and changes nothing in `/proc` or `/sys` | "Without it even memory safety is lost: with `lseek` or `pwrite64`, a write to that file reaches any address" | Not checked | RD |
| Descriptors 0, 1 and 2 are open at startup | A print or panic message can land in a file the program opened | Not checked | TMD |
| Resource limits leave room to start; no seccomp filter blocks a call the runtime needs (including `mremap`, `madvise`, `sched_yield` if it has threads or timed waits, and `pwritev2` if it can panic) | Startup fails, or a needed call fails | Not checked | TMD |
| Only `SIGPIPE`, subscribed signals and ordinary fatal ones arrive | Safety holds only "until the signal is sent" for some signals | Not checked | TM; RD |
| No thread is starved | Real-time or deadline policies are allowed "but it can starve a thread, and then even a total program may hang" | Assumed | TMD ("The machine"); RR |
| The vDSO's `clock_gettime` acts like the system call and uses at most 4,088 bytes of stack | Undefined | "Its code isn't proved" | RD |
| A call restarted after a freeze finds its inputs unchanged, but for a time limit | Undefined | "We haven't proven this" | RR |
| Threads' use of newly mapped memory meets the model's condition L20 | Undefined | Two premises are proved, the second "with a few exceptions"; that they, with the subset and the allowed calls, meet L20 is "an argument that isn't checked" | RR; RD; TMD |

The model also has known gaps of its own. "The model is known to miss some rare executions, and our theorems say nothing about those" (`THREAT_MODEL.md`).

### Not a trust assumption, but often mistaken for one

Running out of resources is *allowed by the theorem*, not assumed away. Chapter 1 explains why. The ledger entry is short:

| Event | Status | Source |
|---|---|---|
| Stack overflow at any call | Allowed. "An executable that overflows immediately therefore satisfies the theorem" | RR ("Limits") |
| Heap exhaustion | Allowed, unless `main`'s limit bans `runs_out_of_heap` | `rattle/logic/guarantees/README.md` ("Limits") |
| A type too large or too deeply nested | Allowed. "No limit rules out the abort for a type that is too large or too deeply nested" | TMD |
| Time, memory use, side channels, leaks | Not claimed | TMD ("What isn't claimed") |
| What ends up on disk | Not claimed. "A contract about IO describes only the program's system calls" | TMD |

## A.5 Untrusted by design

The design rule behind this table appears in Chapters 7 and 11: a component that produces *evidence* for a checker doesn't have to be trusted. The cost of a bug moves from "false theorem" to "missing proof" or "slower program".

| Component | What it does | Why it needn't be trusted | A bug costs | Caveat | Source |
|---|---|---|---|---|---|
| Borrow checker | Checks moves, mutability, loans and lifetimes of a typed body | Its answer becomes a derivation that AnTT checks. "A mistake here costs a good program or a missing proof, never a false theorem" | A rejected good program, or a missing proof | "A returned closure's contract assumes bounds between lifetimes that the borrow checker and the prover's `closures/nested.rt` pick," so a bug "could leave a library's theorem saying nothing of that closure". A verdict shows them at each call | `rattle/compiler/borrowck/README.md`; TMD ("What is trusted") |
| Derivation and proof generator | Chooses typing rules from the borrow checker's answer; `proof-terms` turns them into goals and a proof | "A function's theorem mentions neither, so nothing here is trusted" | A proof that doesn't check, or no proof for valid code | My reading: the generator decides which goals exist, but AnTT checks the generated proof against the contract, so a wrongly omitted goal shows up as a proof that fails | `rattle/compiler/proving/derivation/README.md` |
| The proof author (`proofs/`) | Writes the answers to goals | Proofs "can't contain holes or add their own axioms, and specifications can't depend on `proofs/`." Bazel refuses a crate whose `proofs/` has a non-`.antt` file | A proof that fails | `lemmas/` is checked with `specs/` and can be imported by specs; "read it as you would `specs/`" | TM; TMD ("The adversary") |
| `prove!` | States a fact in a body for later goals | "It is a hint for the generated proof, and no part of any theorem" | A wasted goal | Don't put what has to hold in a `prove!`; put it in a contract | TMD ("What isn't claimed") |
| Tactics, including the default tactic | Search for proofs of goals | The kernel checks what they produce | A goal left open | A tactic *inside a `specs/` definition* is different: "means whatever it found, since the kernel checks only that value's type" | `derivation/README.md` ("Answers"); TMD |
| Inferred closure `pre`/`post` | Reads a local closure's contract off its body | "Those aren't trusted, and a written clause is never changed" | A missing proof | — | `rattle/compiler/proving/statements/README.md` ("Closures") |
| Optimizer heuristics | Choose what to specialize, inline, and how far a frame may grow | Each optimizer run yields a `Rewrite` whose `IsRewrite` is proved; "`AreDerived` … leaves the choice of calls to a heuristic" | Speed, size, or extra stack | The optimized build "may overflow its stack where the original's executable doesn't", which the theorem allows | `rattle/compiler/backend/passes/optimize/README.md` |
| Profiles (`--profile`) | Guide O3's inlining, spill placement and ordering | "The file reaches only those choices" | "A stale or wrong one costs only speed, and stack where it has a call inlined" | There is no tool yet to profile your own program | `rattle/compiler/backend/README.md` ("O3") |
| Hints, plans and object files in a build | Say where things go | "The last step compares. It works out the MIR that the executable has to be the code of, so hints, plans and object files needn't be trusted" | A failed build | A build without a verdict has no theorem, whatever it compares. And "only tests run `executable_from`, the last step of a build in steps", the crate-at-a-time O3 path | `rattle/compiler/backend/build/README.md` |
| Bootstrap backend's hints (`Survey`, shell) | Place each item in the stage-1 build | "The theorem holds for any hints, though they can add unused items, which take memory" | Memory, or a function that overflows as it starts | `Survey` "isn't proved"; the check that no function would overflow needlessly "isn't proved complete" | `rattle/bootstrap/BACKEND.md` |
| AnTT's parser of core text, in `antt-core` | Reads core text into items | "What it misreads, the kernel checks as read, and that is what is printed" | A refusal, or a printed statement you'll notice is wrong | — | `antt/docs/core-checker.md` |

My interpretation: several rows trade a correctness risk for a *progress* risk. The program might not build, might be slow, or might overflow its stack sooner. The reasons differ by row. The borrow checker, the proof generator and tactics are untrusted because AnTT checks what they produce. Build hints and plans are untrusted because the last step compares. For the optimizer specifically, the docs say it "may overflow its stack where the original's executable doesn't, since that statement lets any call overflow, and only heuristics limit a frame" (`passes/optimize/README.md`). The allowance comes first, and the heuristics benefit from it. The docs give a separate reason why stack can't be promised at all: "there is no way to state or prove a program's stack requirements" (TMD).

## A.6 Reducing reliance: a checklist

Each item removes or narrows one row above. None removes the need to read the contract. Sources are TMD, TM, `antt/README.md` and `rattle/bootstrap/README.md`.

| Step | Narrows | How |
|---|---|---|
| State `main`'s claim yourself | Contract reading, front end's reading of clauses | Write the claim in AnTT and prove `main-guarantee ≡ …` by `refl`, as `rattle/tests/programs/allowing/frugal/proofs/Guarantee.antt` does. "Use only the logic's names, and don't rely on the author's copy of that file." |
| Recheck with the proved kernel | Main kernel and cache, for proofs of ⊥; `--show` also prints the statement, so you can check the elaborator's reading by eye | Fresh `ANTT_CACHE_DIR`, `antt check`, then `antt-core --show NAME` |
| Recheck with AnTT alone, then compile with the bootstrap backend | The `rattle` executable | Works "for a program without `async`, assembly, or foreign code". Set `KERNEL=both`, and "run it in a sandbox, or recheck in a fresh checkout that is given only its caches". For the compiler itself, the recheck covers only the `verified` that it builds: "That doesn't cover stages 2 to 5" (`rattle/bootstrap/recheck/README.md`) |
| Build under Bazel, from clean, with nothing edited during the build | Cache, stale files, editing during a build | "Delete the build's outputs and caches, and then build again" after any mid-build save |
| One library order everywhere | Inference in axioms | "List your libraries in the same order everywhere" |
| Bound memory for untrusted code | Elaborator's unchecked 32-bit counts | "Such as 15 GiB" resident; "`ulimit -v` won't do" |
| No axioms, no foreign code, no `asm fn` | Axioms, FFI ledger, assembly description | The logic, library and compiler use none |
| Read the foreign axioms the verdict prints | Foreign axioms | `NAME.verdict.axioms` is "where to look after an up-to-date rebuild", but a stale one can be left behind, so "go by the axioms that the verdict prints" |
| Run the executable | Progress | "Only running the verdict's own executable does, since another build may need less stack" |

## A.7 Summary

- The adversary is the proof author. Proofs, the borrow checker, the proof generator, tactics, optimizer heuristics, profiles and build hints are all untrusted.
- What stays trusted: the statements you read, the definitions under them, AnTT's kernel, elaborator and cache, the toolchain from front end to Bazel, and the machine model.
- AnTT calls its cache "its weakest part". The docs also stress the new elaborator, the front end's known miscompilations and misleading contracts.
- Running out of resources is an outcome the theorem allows, not an assumption. The optimizer may add stack overflows because of that allowance. The other untrusted parts are untrusted because a checker or a comparison follows them.

## Further reading for Appendix A

- Rattle: `rattle/docs/THREAT_MODEL.md`; `rattle/docs/THREAT_MODEL_DETAILS.md`; `rattle/bootstrap/README.md`; `rattle/bootstrap/BACKEND.md`; `rattle/compiler/backend/refinement/README.md`; `rattle/compiler/backend/refinement/DETAILS.md`; `rattle/logic/README.md` ("What to read"); `rattle/logic/guarantees/README.md`; `rattle/compiler/borrowck/README.md`; `rattle/compiler/proving/derivation/README.md`; `rattle/compiler/backend/README.md`; `rattle/compiler/backend/build/README.md`; `rattle/compiler/backend/passes/optimize/README.md`.
- AnTT: `antt/README.md` ("Trusted base"); `antt/docs/overview.md`; `antt/docs/what-accepted-says.md`; `antt/docs/core-checker.md`; `antt/docs/soundness-record.md`.
- Machine: `x86-model/x86-user/docs/CLAIM.md`.
- Background: Robert Pollack, "How to believe a machine-checked proof" (1998); Ken Thompson, "Reflections on Trusting Trust" (1984), on why a verified compiler's *binary* still has to be trusted; Ross McConnell, Kurt Mehlhorn, Stefan Näher and Pascal Schweitzer, "Certifying algorithms" (2011).
