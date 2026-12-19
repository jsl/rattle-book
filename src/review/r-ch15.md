# Adversarial review: Chapter 15 ("When machines write the proofs") and the Afterword

Reviewer's scope: `chapters/ch15.md` and `ch15.claims.md`, checked against Rattle's repository, the author's earlier experiments (unpublished; their history settles several of the writer's open questions), and web sources for the shakiest citations.

## Overall verdict

The chapter is mostly accurate. Almost every verbatim quote from Rattle and AnTT matches character for character, and the experiment numbers in the mutation table are read correctly. That covers the threat model, the skill, `large.md`, the zlib and exprc READMEs, the AnTT README and overview, the mutation-report headers, and `PROOF-STATUS.md`. The history section is sound, with small exceptions (Fonseca et al.'s categories, IronSpec's method, Clover, and the "as in Haskell" comparison).

The serious problems are in two places. **First, the Afterword's answer to the memory question is wrong about Rattle.** It says MIR may stop with an overflow "at every call and allocation". In fact only stack and table reservations run out nondeterministically. Heap exhaustion is an explicit `abort heap_overflow` executed by library code, and a contract *can* rule it out. This contradicts Chapter 1, which gets it right. **Second, the experiment evidence is older than what the repo now shows.** The experiments' history settles the "order of mutation runs" question that the writer marked as an inference. It also shows a recorded verdict and a re-run for `verify_password`, which the chapter says it couldn't find. It shows that `sha1` itself got an `exact` clause, so the chapter's leading example of an "unspecified core" is out of date. Finally, the `find_head_end` argument rests on a 0-survivor run in which the key mutant (always `None`) was *not* killed by the contract: it was refused without a goal, which by the tool's own definition proves nothing. None of this breaks the chapter's thesis, but §15.6–15.7 should be revised to state these facts.

## Findings

### Critical

**C1. The Afterword gets the MIR semantics of running out of memory wrong**
- **Location:** Afterword, "And running through all of it, resources": "MIR's semantics says that at every call and allocation the run may stop with an overflow. … Whether it gets far enough to speak is a question for running it."
- **Problem:** This is false for heap allocation. In MIR, only stack and table room run out nondeterministically. `runs_out` returns `stack_overflow` for `reserve for_frame`, `reserve (for_scope _)`, `allocate_stack` and `find_thread_local`; it returns `table_overflow` for `reserve for_tables`; and it returns `none` for everything else. Allocation is not on that list. `heap_overflow` is an ordinary, deterministic `abort heap_overflow` that *library code* executes. The allocator path reaches it (`alloc`'s `out_of_memory`, which `Box::new` and a growing `Vec` call), for example when Linux refuses memory and the allocator gives up. It is a possible MIR run because a request to Linux may be refused, not because "allocation may stop". Because heap exhaustion is reached only through explicit code, a contract can exclude it with a limit, and then the proof must show that no `abort heap_overflow` is reachable. The test program the chapter itself quotes in §15.7 does exactly this (`limit = some (all_but {0} (runs_out_of_heap {0}))`; its source comment says "This program's verdict says that it never aborts for lack of heap"). So "whether it gets far enough to speak is a question for running it" holds for the stack (and tables), not for memory in general. The paragraph also contradicts Chapter 1 §1.7 (`ch01.md:95–166`, especially the table at :151–152 and :166), which draws exactly this two-route distinction.
- **Evidence:** `rattle/logic/semantics/machine/src/Machine.antt:57–64` (the comment "Only these operations can run out of room. When there is enough is for a backend to promise."). `rattle/tests/programs/allowing/frugal/src/*.rt` (header comment; `main`'s `spec { … all_but runs_out_of_heap … }`) and `proofs/Guarantee.antt`. `ch01.md:122–138`. `rattle/examples/exprc/README.md:35`: "The only way for compilation to fail is to run out of heap or stack memory."
- **Fix:** Replace the sentences from "MIR's semantics says…" to the end of the paragraph with: "MIR's semantics names the few operations that may run out of room: reserving a stack frame, scope or table, and finding a thread's stack or thread-local storage. At each of these, a run may stop with a stack or table overflow, at a point the source program can't predict. The heap is different. Running out of heap is an explicit `abort heap_overflow` in library code, which the allocator executes when, for example, Linux refuses memory. That run is one the semantics allows because Linux may refuse. A theorem covers every behavior the semantics allows, so it covers these too, the way a partial-correctness triple covers a loop that never ends. What the proof rules out is the other kind of failure: the wrong answer, the corrupted byte, the undefined behavior. A contract may also rule out the heap abort with a limit, and then the proof must show that it is unreachable. No contract can rule out running out of stack. A verified Rattle program is right whenever it speaks and stops when it can't go on. Whether it has enough stack to get far enough to speak is a question for running it."

### Major

**M1. The `find_head_end` evidence: the cited 0-survivor run never killed the always-`None` mutant**
- **Location:** §15.6 Family 1: "The `exact` clause … is what rules that out. A later run on the three parsers … reports 0 survivors out of 95 mutants." Also the §15.7 table row "`core`, three parsers after … 0".
- **Problem:** Logically, an `exact` clause tying the result to `specs.find_head_end` does exclude always-`None`. But the run the chapter cites as confirmation did not show this. In the three-parser mutation report, the mutant that replaces the guard with `false` is **`invalid`** (refused without a goal; error: "module … has no 'find_head_end-returns-then-buffer-eq10-clause-exact-goal' that can be named"). So is the early `return None;` ("'find_head_end-given' takes 1 level argument(s), 2 given"). The tool's header says such outcomes say "nothing definite about the contract". Several of the earlier literal survivors also moved to `invalid`, not `killed`. "0 survivors" is literally true but suggests the strengthened contract killed the earlier survivors, and the file doesn't show that for the very mutant the paragraph is about.
- **Evidence:** the three-parser mutation report (95/55/0, 40 refused without a goal), its entries for these two mutants, and its header definition; the mutation tool's own outcome definitions.
- **Fix:** After "is what rules that out.", add: "A later run on the three parsers reports 0 survivors out of 95, but 40 of the 95 were refused without an open goal because the existing proofs no longer fit. The always-`None` mutant was one of them, so that run doesn't by itself show the contract killing it. The argument for `exact` is the logical one: `specs.find_head_end` returns `Some` whenever a blank line exists."

**M2. The order of mutation runs is settled by git, and the earlier contract text exists**
- **Location:** §15.7, "Two cautions apply. First, I'm inferring the before-and-after order of the `core` runs…". Also claims #40 and #41.
- **Problem:** The caution is unnecessary, and the inference turns out to be correct. In the experiments' history, the sample was recorded on 2026-12-18 at 21:07 (a real mutation run on core, with samples and findings). The strengthening came in a later revision at 21:48, which added functional specs and proved ensures clauses for find_head_end, split_lines, and split_urlencoded (reporting 0 surviving mutants across 95), and its diff adds exactly the `ensures exact` line. The earlier contract, without `exact`, survives verbatim in an earlier copy of the crate, with the guard placed as in the sample.
- **Evidence:** the strengthening revision's diff of the `core` crate, and the history of the core mutation sample.
- **Fix:** Replace the first caution with: "The order is recorded in the framework's history. The sample was committed at 21:07 on 18 December, and the commit that added the `exact` clauses followed at 21:48. The earlier contract, without `exact`, is preserved in an earlier copy." Drop "I'm inferring" from §15.6 as well.

**M3. A verdict for `verify_password` does exist, and so does a re-run**
- **Location:** §15.6 Family 1: "A later copy … adds `ensures exact { result ≡ specs.verify_password_spec stored.now attempt.now }`. I found no status file recording that clause's verdict."
- **Problem:** A subsequent revision (2026-12-19 01:02, strengthening the `hex_decode`, `unseal`, `open_session` and `verify_password` specs) updates the `authz` status file. Its row reads "Exact match against `specs.verify_password_spec` … plus `true → length stored ≡ 106`". The same revision re-ran the mutation sample: 40 mutants, 26 killed, 1 survivor, 13 refused without a goal. For `verify_password` that is 2 killed, 0 survived and 4 refused. Separately, the crate's verified-build log ends "Build completed successfully". The writer discounted it as cached, but a Bazel cache hit for a verified-build target means the identical inputs already passed. It is not evidence of nothing. (Note: the new status row's prose mentions a ``b"pb1$"`` prefix that `verify_password_spec` doesn't check; the spec checks a version byte `1`. That is another instance of the chapter's legibility point and could be used.)
- **Evidence:** that revision's `authz` status file and mutation sample; the definition of `verify_password_spec` in the crate's specs.
- **Fix:** Replace the last sentence with: "A later revision records that clause as proved, and a re-run of the mutation sample left no survivor in `verify_password`, though four of its six mutants were refused without a goal."

**M4. The `sha1` "unspecified core" example and the authz "Tested, not proved" line are out of date**
- **Location:** §15.6 Family 6: "`sha1` promises only `length result ≡ 20`…". The table row "Unspecified core | `sha1` gives 'length 20' only". "The authorization crate draws the same line for SHA-256, HMAC and PBKDF2: 'Tested, not proved,' because 'the specs contain no functional model of SHA-256.'"
- **Problem:** The quote is accurate for the stale `PROOF-STATUS.md`. But the source the chapter read, and the main line from a revision at 2026-12-18 22:22 (strengthening the `sha1`, `accept_key` and `parse_close` contracts, +104 lines in `specs/Lib.antt`), give `sha1` itself `ensures exact { result ≡ specs.sha1 message.now }`. The chapter mentions only `accept_key`'s new clause, so the reader is left thinking `sha1` is still unspecified. Likewise, the subsequent revision's authz status says the functional contracts "now relate `sha256`, `hmac_sha256`, `pbkdf2_sha256` … to their AnTT specs".
- **Evidence:** as cited, and the 22:22 revision's change summary.
- **Fix:** Put Family 6 in the past tense, and add: "Within hours the team gave `sha1` itself an `exact` clause over a SHA-1 specification, `ensures exact { result ≡ specs.sha1 message.now }`, and did the same for the authorization crate's SHA-256, HMAC and PBKDF2. The status files lagged behind the code, which is itself a hazard for a reader." In the table, mark the `sha1` row "(before strengthening)".

**M5. The second kernel is presented as an answer to correlated failure, which the overview disclaims**
- **Location:** §15.4: "AnTT's answer is the de Bruijn one: a second, slower kernel with a (so far unpublished) consistency proof, and a public ledger…"
- **Problem:** The paragraph's own argument is about correlated mistakes (Knight & Leveson). The overview says the proved kernel "was written from the main one's code, so where the theorem is silent it is no independent judge". It also says the theorem is about the proved kernel's *own* rules, "which are looser than AnTT's … so the consistency of AnTT's own rules doesn't follow". And "the de Bruijn one" implies a small *independent* checker (that is how Chapter 14 §14.3 defines the criterion, `ch14.md:51`). Presenting it as the answer to the correlation worry overstates it. The reference checker the overview describes is likewise "no independent judge of the main kernel".
- **Evidence:** `rattle/antt/docs/overview.md:12`, `:64`, `:66` (reference checker), `:89`.
- **Fix:** "AnTT's mitigation is partial and says so. A second, slower kernel has an unpublished theorem that it accepts no proof of ⊥ under its own rules, which differ from AnTT's. But it was written from the main kernel's code, and the overview calls it 'no independent judge' where the theorem is silent. There is also a public ledger of what has gone wrong. It doesn't claim the correlation problem is solved."

**M6. The "as in Haskell or ML" comparison is wrong for Haskell and OCaml**
- **Location:** §15.6 Family 3: "In a pattern, a capitalized name that isn't a constructor in scope *binds a variable*, as in Haskell or ML."
- **Problem:** In Haskell and OCaml, a capitalized identifier in a pattern is always a constructor. If none is in scope, that is an error, not a binding. Their classic pitfall is a *lowercase* name that shadows a top-level constant. Standard ML, where binding depends on whether the name is a constructor in scope and not on case, and Rust itself (`LIMIT` not in scope binds, with only a lint) are the real analogues. Also, the Rattle rule isn't about capitalization. The skill says "A name in a clause's pattern binds a variable, so `Some LIMIT ↦ ..` matches anything" (`skills/rattle/SKILL.md:220`), and `LIMIT` is a constant, which in Rust would be matched by value when it's in scope. That is the surprise for a Rust reader.
- **Evidence:** `SKILL.md:220`; `THREAT_MODEL_DETAILS.md:116–117`; Haskell 2010 Report §3.17 (constructor patterns); OCaml manual §patterns.
- **Fix:** "In a clause's pattern, a name binds a new variable unless it is one of AnTT's constructors in scope. A Rust constant such as `LIMIT` isn't one, so where Rust would compare against the constant, Rattle binds. Standard ML has the same rule, and Rust itself binds a name that isn't a constant in scope. In Haskell and OCaml the equivalent trap is a lowercase name that shadows a constant."

**M7. §15.9 lists "memory" among the things no contract says**
- **Location:** §15.9: "And what no contract says (time, memory, side channels, whether the program gets far enough to do anything)…"
- **Problem:** Running out of heap can be excluded by a contract (see C1, the `frugal` test). What no contract can exclude is running out of stack or tables, along with time and side channels.
- **Evidence:** `Machine.antt:57–64`; the `frugal` program; `ch01.md:166`.
- **Fix:** "(time, stack depth, side channels, and whether the program gets far enough to do anything; heap exhaustion can be excluded by a limit)".

### Minor

**m1. The planted bugs were refused by the trial, and some refusals were only proof-fit failures**
- **Location:** §15.1: "The same file lists thirteen deliberately planted bugs … and the checker refused every one."
- **Problem:** The status says "Each mutation ran against the full trial". Several refusals were the existing proof no longer applying ("Encode.antt proof no longer applies (missing field)", "`grind` fails in Encode.antt/Numbers.antt"). By §15.7's own taxonomy, those say nothing definite about the contract.
- **Evidence:** the JSON crate's status file, planted-bug table.
- **Fix:** Write "the trial refused every one, most at a goal of the contract and a few because the existing proof no longer fit".

**m2. The goal-count arc is non-monotone, and its cause is interpretation**
- **Location:** §15.1: "the count rises (to 39 goals at `step4i`) as new invariants expose new obligations, then falls".
- **Problem:** The counts by file are 14, 14, 5, 5, 6, 36, 29, 11, 11, 14, 39, 39, 0, 1, 0, 0, 0, 0, 0. The last six "goal-free" files still have 12 down to 2 errors each. "As new invariants expose new obligations" is the writer's reading and isn't marked as such.
- **Evidence:** `grep -c '^    goal'` over the `step*.goals` files.
- **Fix:** "the count swings, up to 39 at `step4i`, then reaches zero, after which the remaining errors are tactic and naming failures".

**m3. Two loose paraphrases in §15.2**
- **Location:** §15.2: "The guide to large programs opens with: 'Redoing proofs…'" and "A loop's goal takes the name of its `for` variable or label".
- **Problem:** The guide's first sentence is "Work in this order.", and the quoted sentence follows it. Goal names "come from the code's shape. `n > i` makes `loop-n`", so they aren't simply named after the `for` variable.
- **Evidence:** `skills/rattle/references/large.md:3`; `skills/rattle/references/errors.md:11`.
- **Fix:** Write "begins:" and "Goals take their names from the code's shape (a loop's condition variable, a `let`'s name) or from a label".

**m4. The "too weak and still prove" sentence closes a different section**
- **Location:** §15.7: "The skill ends its section on answering goals with: 'A contract can be too weak and still prove…'"
- **Problem:** That sentence closes "Rust habits that fail", not "Answering goals".
- **Evidence:** `SKILL.md:212–222`.
- **Fix:** Write "The skill's guidance on writing contracts ends with:".

**m5. The mutation table hides the "refused without a goal" column**
- **Location:** §15.7 table.
- **Problem:** For the `core` sample, 150 + 33 ≠ 193 (10 were refused without a goal), and `authz` likewise (26 + 7 + 7 = 40). The later `db_query` sample (11 mutants, 7 killed, 0 survived, 4 refused) is omitted, although the Summary says `ddl_check` was strengthened. The `ws` later-sample "0.2 s baseline" doubt in claim #43 doesn't matter: a Bazel cache hit on the verified target is a pass for identical inputs.
- **Evidence:** the mutation samples for `core`, `authz` and `db_query`.
- **Fix:** Add a "Refused w/o goal" column (10, 40, 0, 0, 0, 7) and a row "`db/query` `ddl_check`, after (sample) | 11 | 7 | 0 | 4 refused".

**m6. IronSpec mutates specifications, not implementations**
- **Location:** §15.7: "IronSpec (Goldweber and colleagues, OSDI 2024) tests the specifications … including by mutation".
- **Problem:** The paper's techniques are automated sanity checks, SpecTesting Proofs, and *spec* mutation testing. It mutates the specification and checks that the test proofs notice. That is the reverse direction of the body mutation just described. It evaluated 14 specs and found "ten specification bugs across all six real-world verified systems". The authors (Goldweber, Yu, Vakil Ghahani, Kapritsos) and the venue are correct.
- **Evidence:** https://www.usenix.org/conference/osdi24/presentation/goldweber
- **Fix:** "…tests specifications with automated sanity checks, hand-written 'spec-testing proofs', and mutation of the *specification* itself, and reports ten specification bugs across six real-world verified systems."

**m7. Fonseca et al.'s bug categories are paraphrased loosely**
- **Location:** §15.5: "All were in the places where verification ended: unverified shim code, assumptions about the environment, and specifications".
- **Problem:** The paper's categories are the specification, the shim layer, and *auxiliary tools*. It reports no protocol-level bugs, and it puts the OS and the verifier out of scope.
- **Evidence:** EuroSys 2017 abstract (https://www.cs.purdue.edu/homes/pfonseca/papers/eurosys2017-dsbugs.pdf).
- **Fix:** "…16 bugs, none in the verified protocols, all at the interface between verified and unverified parts: specifications, shim layers and auxiliary tools."

**m8. Clover is misdescribed, and one venue is wrong**
- **Location:** §15.3: "Dafny (for example Clover and the DafnyBench benchmark)…".
- **Problem:** Clover (Sun et al., 2023) is chiefly a closed-loop *consistency check* among docstring, annotations and code. It fits §15.7 better than a list of proof-writing agents. Separately, "Formal Mathematics Statement Curriculum Learning" was an arXiv paper in 2022 and appeared at ICLR 2023. (unverified beyond memory)
- **Evidence:** —
- **Fix:** Describe Clover as checking that code, annotations and docstring agree, and give "2022 preprint, ICLR 2023" for the curriculum paper.

**m9. The `Guarantee.antt` listing is abridged without marking**
- **Location:** §15.7 code block.
- **Problem:** The import lines and the `mod Guarantee …` line are removed without any marking.
- **Evidence:** `rattle/tests/programs/allowing/frugal/proofs/Guarantee.antt`.
- **Fix:** Add `-- (imports omitted)`.

**m10. The cells-and-`≡` behaviour is attributed to chapters that don't explain it**
- **Location:** §15.6 Family 4: "These follow from deliberate choices in the logic (Chapters 3 and 9)".
- **Problem:** Neither chapter explains why `≡` doesn't see inside cells (Chapter 3 discusses cell niches; Chapter 9 discusses heap cells in the separation-logic sense). The threat model only lists the behaviour.
- **Evidence:** `ch03.md:133–137`; `ch09.md:21–48`.
- **Fix:** Either drop the attribution or write "Presumably these follow from…" (interpretation).

**m11. The "hostile" items come from another threat-model list**
- **Location:** §15.6 Family 3: "Then the deliberately hostile cases: 'a `--` after a tab…'".
- **Problem:** That item is from the threat model's out-of-scope "hostile `src/`" item (`THREAT_MODEL_DETAILS.md:97`), not the "Contracts that mislead" list. The lookalike-import item (`:193`) is in the misleading-contracts section. Claim #29 says every quote is from that section.
- **Evidence:** `THREAT_MODEL_DETAILS.md:97`, `:193`.
- **Fix:** Add "(the first from the threat model's list of hostile source, which it treats as out of scope)".

**m12. The `Allowed` handler claim overreaches**
- **Location:** §15.8: "A handler that takes an `Allowed` needs no contract of its own to be safe."
- **Problem:** Taking an `Allowed` guarantees that an authorization check happened. It doesn't make the handler "safe" in general.
- **Evidence:** —
- **Fix:** "…needs no contract of its own to know the request was authorized."

**m13. The x86-model quote is attributed to a chapter rather than its source**
- **Location:** Afterword: "'whose match with the real ones is tested, not proved' (Chapter 12)".
- **Problem:** The quote's source is Rattle's top-level README.
- **Evidence:** `rattle/README.md:74`.
- **Fix:** Cite `README.md` (and Chapter 12).

## Items checked and found correct (abridged)

- **Facts from the author's earlier experiments:**
  - The 19 `.goals` files, with mtimes from 23:08:34 to 23:38:25 on 2026-12-18.
  - `step2` has 4 errors and 14 goals, and its `SortLemmas.antt:117:45` error is quoted verbatim.
  - `step4p`'s `omega` counterexample and its "has no field `value`" error with the list of fields.
  - The final trial line is verbatim.
  - `PROOF-STATUS`: the 7 open goals, the `parse_string` finding (verbatim), the `literal` finding, 13 planted bugs, 56 total functions, and `DecodeGoals.antt` at 1,575 lines.
  - The contract guide's list of bugs found only by the verified build, and its three further checks.
  - The handoff note's first line.
  - Mutation numbers: 193/150/33, 95/55/0/40 (strict 87%), 34/29/5, 34/33/1, 6/0/6 and 40/26/7, with the named survivors.
  - The `accept_key` exact clause (the quoted fragment matches `src/lib.rt:253`) and its doc comment.
  - `verify_password`'s doc comment and its earlier contract; the authz table row and "39 public functions".
  - The `lock.py`, `diff.py` and `lint.py` quotes.
  - Report quotes ("close to the machine", "much less than the proof", "Worst for regeneration", "throw-away automatic byproduct").
- **Rattle and AnTT quotes:**
  - Threat model and details: :3, :5, :29, :56, :91, :97, :103, :105, :107, :112, :116–119, :123, :133–134, :147–148, :169–170, :191, :193, :383–386.
  - `SKILL.md` :16–24, :218, :222.
  - `large.md` steps 4, 7 and 12.
  - zlib README :3, :166, :282; README :14, :46, :82.
  - AnTT README :9, :13 and the `sum` example; overview :10, :73, :89, :94; docs/README :8.
- **History:** these match standard sources.
  - Klein et al. SOSP 2009 figures.
  - Matichuk ICSE 2015 (quadratic).
  - Ringer et al. FnTPL 2019.
  - Robinson 1965.
  - Blanchette et al. JFR 2016.
  - CoqGym ICML 2019.
  - GPT-f.
  - miniF2F ICLR 2022.
  - Baldur FSE 2023.
  - AlphaProof 2024.
  - Knight & Leveson TSE 1986.
  - DeMillo, Lipton & Sayward 1978.
  - Beer et al. CAV 1997.
  - Kupferman & Vardi CHARME 1999.
  - IronSpec's authors and venue.

## Counts

Critical 1 · Major 7 · Minor 13

## Resolution

I checked each finding against the sources (Machine.antt:57–64, the frugal test program, `antt/docs/overview.md`:12 and :64, the experiments' history at each relevant revision, and the samples and status files), then edited `chapters/ch15.md` in place.

- **C1 — applied.** I rewrote the Afterword's resources paragraph along the lines of the suggested fix, matching Ch. 1 §1.5:
  - `runs_out` covers stack and table room only.
  - The heap is an explicit `abort heap_overflow` in `alloc`'s `out_of_memory`, reached when Linux refuses memory or by the allocator's choice.
  - A limit can ban the heap abort; the paragraph quotes frugal's "never aborts for lack of heap".
  - "Get far enough to speak" now refers to stack.
- **M1 — applied.** The 0/95 run's 40 refusals without a goal are stated, including the always-`None` mutant, and the case for `exact` is now argued logically.
- **M2 — applied.** I dropped the inference caveat and cite the recorded order (sample, then strengthening). The mutation table now names each row's stage.
- **M3 — applied.** The subsequent revision's verdict and re-run are described (2 killed, 4 refused, 0 survived). I added the `pb1$`-versus-version-byte prose drift as a further legibility example (verified against `verify_password_spec`).
- **M4 — applied.** Family 6 is now in the past tense. It cites the later revisions (`sha1`'s and `accept_key`'s `exact` clauses, the follow-up sample, and authz SHA-256/HMAC/PBKDF2), notes that status files lagged, and marks the table row "(before strengthening)".
- **M5 — applied.** The proved kernel is described as checking its own looser rules and as "no independent judge". The "de Bruijn" framing is removed, and the Summary bullet is adjusted.
- **M6 — applied.** I used the suggested wording: AnTT's rule, with Standard ML and Rust as the analogues and the Haskell/OCaml lowercase-shadowing trap.
- **M7 — applied.** §15.9 now says "stack depth", and adds that heap exhaustion can be excluded by a limit.
- **Minor m1–m13 — all applied:**
  - m1: planted bugs refused by the trial, some only by proof fit.
  - m2: non-monotone goal counts; the interpretive cause is removed.
  - m3: "begins:" with the full first sentences; goal-naming wording fixed.
  - m4: the skill quote is now attributed to its guidance on writing contracts.
  - m5: added a "Refused w/o goal" column and `db/query` after (11/7/0/4); also an `authz` after-row (40/26/1/13).
  - m6: IronSpec mutates specifications; ten bugs across six systems; authors named.
  - m7: Fonseca categories corrected.
  - m8: Clover recast as a consistency check; curriculum paper "2022 preprint, ICLR 2023" (in Further reading).
  - m9: listing marked as abridged.
  - m10: the Ch. 3/9 attribution is replaced with "The threat model lists these behaviors without explaining them".
  - m11: `--`-after-tab attributed to the hostile-source list.
  - m12: the `Allowed` claim is narrowed to "know the request was authorized".
  - m13: the quote is cited to `README.md`.
- **Length.** To absorb the additions I made some tightening cuts (§15.4 attacks paragraph, §15.8, Summary). Body prose is about 6,500 words.
- **Claims file.** `ch15.claims.md` has an appended "Revision after review" section.
