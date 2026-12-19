# Adversarial review: Chapters 3 and 4

Reviewer scope: `chapters/ch03.md`, `chapters/ch04.md`, checked against `ch03.claims.md`, `ch04.claims.md`, Rattle's repository (github.com/anthropics/rattle), and the web for a few external citations. Paths below are relative to the repository's `rattle/` directory unless they start with `x86-model/` (relative to the repository root).

Background fact used throughout (verified for this review): in MIR, only **stack and table room** run out nondeterministically (`logic/semantics/machine/src/Machine.antt:57-63`, `runs_out`). **Heap exhaustion** is an explicit `abort heap_overflow` that library code executes (`library/alloc/src/alloc.rt`, see ch01 §1.5). A `map_pages` refusal is a *returned value* (`none`), not an abort. **Use-after-free of heap boxes is not a MIR fault** (`logic/README.md:132`; `logic/semantics/README.md:71`).

---

## Chapter 3: Memory is bytes, pointers have pasts

### Findings

**C3-1. major. §3.6: the stack's "run out" mechanism is misattributed to `MemoryChoice`'s `none`**
- *Location:* §3.6, "The start address isn't computed. It arrives as the machine's choice (`MemoryChoice`: 'What the machine chooses at each operation: an address, or `none` to run out of memory'), and `allocate` *assumes* it is sane." and, later, "If no placement passes the `assume`s, the only way on is an abort."
- *Problem:* The passage is about stack allocation, and it suggests that a stack allocation runs out when the machine picks `none`. It doesn't. For `allocate_stack` the choice type is a bare `ℕ`, with no `none`. Only `map_pages` gets `Option ℕ`. A stack allocation runs out by a separate machine-level rule: `runs_out` lets the thread take `abort stack_overflow` at any `allocate_stack`, `reserve for_frame`/`for_scope`, or `find_thread_local`, and `table_overflow` at `reserve for_tables`. The semantics README says "Each may always abort." The `none` of `map_pages` isn't an abort at all. It is handed back to the program, and the allocator library decides whether to return null or execute `abort heap_overflow`. This is exactly the distinction the user is confused about ("where memory can run out but the theorem can still be satisfied"), so getting it slightly wrong here matters more than usual. The comment's conclusion, that deleting a stack allocation needs an address-space assumption, is still right.
- *Evidence:* `logic/semantics/memory/src/Memory.antt:174-177` (`MemoryChoice (allocate_stack _ _) = ℕ`, `MemoryChoice (map_pages _) = Option ℕ`), `:186-200` (`perform_memory … (map_pages _) none memory = done (none, memory)`); `logic/semantics/machine/src/Machine.antt:57-63` (`runs_out … allocate_stack … = some stack_overflow`); `logic/semantics/README.md:76` ("Only named operations can run out of stack or of room for witness tables … Each may always abort.").
- *Fix:* Replace the parenthetical with: "The start address isn't computed. It arrives as a choice the machine makes (for a stack block, any natural number), and `allocate` *assumes* it is sane. Running out is a separate rule. At every stack allocation, frame reservation or thread-local allocation, the machine may instead take `abort stack_overflow` (`runs_out` in `machine/src/Machine.antt`). Only `map_pages` has a `none` choice, and that `none` is returned to the program as a refusal. It isn't an abort." Then add one sentence to §3.8 or §3.11 that says outright: stack and tables run out nondeterministically in MIR, while the heap runs out only when library code executes `abort heap_overflow`.

**C3-2. minor. §3.7: which `as` casts expose**
- *Location:* §3.7, "Lowering turns an `as` cast from a raw pointer into `expose_provenance`".
- *Problem:* Only casts from a raw pointer to a *non-pointer* type expose. A raw-pointer-to-raw-pointer cast is just an operand. The chapter does say correctly that a *constant* integer to pointer gives a plain constant with no provenance.
- *Evidence:* `compiler/lower/src/emitter/values.rt:186-199`.
- *Fix:* "…turns an `as` cast from a raw pointer to an integer into `expose_provenance`…"

**C3-3. minor. §3.3: the `Cell` niche explanation is mechanically wrong**
- *Location:* §3.3, "code holding a `&Cell<bool>` into the `Some` could write 2 through the cell and silently turn the enum into `None`."
- *Problem:* A `Cell<bool>` can only hold a valid `bool`. Storing 2 through it is already an invalid `bool`, and decoding it would fault. Valid writes (0 or 1) never land in the niche. Rattle's own justification is different: the bytes "can change while an enum around it is matched", meaning the enum's tag would be read from memory that interior mutability lets change underneath a shared borrow. That matters for multi-byte cells written in pieces, for a shared `&Option<Cell<…>>` that is matched while another path writes, and for an optimizer that assumes a `&` keeps the tag fixed. The Rust history sentence ("Rust hit the same problem and made `UnsafeCell` hide its niche") is broadly right (rust-lang issue #68206, PR #68491, 2020), but I didn't re-check the exact motivating example.
- *Evidence:* `logic/semantics/language/src/Syntax.antt:338` ("for a cell, whose bytes can change while an enum around it is matched").
- *Fix:* "If `Option<Cell<bool>>` kept its tag in the bool's niche, the tag would live in bytes that a shared `&Cell` lets anyone change. A match on the enum would then depend on memory that a shared borrow doesn't freeze. Rattle avoids the question: the cell gives up its niche and the `Option` pays a byte."

**C3-4. minor. §3.6: quote attributed to the wrong file**
- *Location:* §3.6, "Function and table addresses are choices too (`any_pointer` in `denotation/src/Expressions.antt`), with one regularity: 'Within one static, a function or a table has one address.'"
- *Problem:* The quoted sentence is in the semantics README, not in `Expressions.antt`.
- *Evidence:* `logic/semantics/README.md:70`; `any_pointer` is at `denotation/src/Expressions.antt:223`.
- *Fix:* Add "(`logic/semantics/README.md`)" after the quote.

**C3-5. minor. §3.7: "since live blocks don't overlap"**
- *Location:* §3.7, "since live blocks don't overlap, 'inside' is never ambiguous."
- *Problem:* Live blocks can overlap in address range. A new block may be placed inside an unmapped *hole* of a live mapping, because `is_clear_of` uses `has_address`, which excludes holes. The lookup is still unambiguous, but the reason is that `has_address` requires the address to be live, in range, and outside the holes.
- *Evidence:* `logic/semantics/memory/src/Memory.antt:66-77` (`has_address`, `is_clear_of`), `:156` (`exposes`).
- *Fix:* "since no two live blocks both hold an address (an unmapped hole doesn't count), 'inside' is never ambiguous."

**C3-6. minor. §3.2: field sorting is narrower than stated**
- *Location:* §3.2, "Rattle sorts them too, but before MIR … generic types keep their declared order."
- *Problem:* Only *simple* types are fully sorted: no generic parameters, holding only scalars, thin pointers, arrays and other simple types. Other parameterless structs move their simple fields to the end "if that looks smaller". Types with a `repr` also keep their order, and so do some cross-crate types. The 24-byte example is simple, so it would become 16. That's fine.
- *Evidence:* `compiler/lower/order/src/lib.rt:4-12`.
- *Fix:* Append: "Only 'simple' types are fully sorted. A type with a `repr`, or a generic one, keeps its declared order."

**C3-7. minor. §3.1: Defect Report 260 dating**
- *Location:* §3.1, "The C committee's response to Defect Report 260 (around 2001)".
- *Problem:* DR 260 was *submitted* around 2001 (by Clive Feather). The committee's response, saying implementations may track the origin of a bit pattern, is usually dated 2004. Unverified against the WG14 log in this review.
- *Fix:* "In its response to Defect Report 260 (raised in 2001, answered a few years later), the C committee said…"

**C3-8. minor. §3.7 / Further reading: TS 6010 status can now be stated**
- *Location:* §3.7, "This became the basis of ISO's technical specification TS 6010." The year is omitted.
- *Problem:* This is a missed precision, not an error. ISO/IEC TS 6010:2025, *Programming languages — C — A provenance-aware memory object model for C*, was published in May 2025.
- *Evidence:* https://www.iso.org/standard/81899.html; BSI listing (published 15 May 2025).
- *Fix:* "…ISO/IEC TS 6010:2025, *A provenance-aware memory object model for C*."

**C3-9. minor. §3.8: link the heap-exhaustion facts explicitly to Chapter 1**
- *Location:* §3.8, "Chapter 1's heap abort lives here too … Whether that becomes an abort or a returned error is the allocator library's decision."
- *Problem:* This is correct, but too compressed for the reader's stated confusion. The chapter never says in one place that (a) use-after-free of a heap box is not a MIR fault, which it does say earlier in §3.8, (b) heap exhaustion is an explicit `abort heap_overflow` executed by library code, and (c) only stack and table room run out nondeterministically.
- *Fix:* Add: "So MIR has two kinds of running out. Stack and table room can run out at any reservation, as a nondeterministic step of the machine. The heap runs out only when library code, after a refused `map_pages`, executes `abort heap_overflow`. In both cases the run is one of the MIR program's own runs, so the compiler's theorem still holds (Chapter 1, §1.5)."

### Checked and confirmed (no finding)
- Verbatim quotes, checked character for character: semantics README lines 7, 15, 58, 66-69, 71, 117; `Value.antt` `Value`/`Byte` and the comment at line 99; `Layout` record; `ByteBelow` (`Proofs/Information.antt:22-26`), the `LoadsGrow`/`CopiesLose` comments; `Padding is uninitialized.` (`Layout/Shapes.antt:39`); `Memory.antt` header, `allocate` (82-91), `access` (98-104), `cast_pointer` comment (168-170), "A freed block stays in the list…" (52); `Result.antt` constructors; `Rules.antt:272`; `Syntax.antt:326-327, 338`; `MemoryOp.antt:18`; `Intrinsics.antt:128, 148`; `logic/README.md:132, 201, 37`; `heap/README.md:7`; `THREAT_MODEL_DETAILS.md:19`; `RELATED_WORK.md:72, 77`; `DETAILS.md:96` (getdents); `simplify/README.md:27` and `motion/versions.rt:4-5`; `ptr/addresses.rt` `without_provenance`.
- Layout table (`language/tests/src/Layouts.antt`): type indices 1, 2, 4, 5 and 10 are `Option<&T>`, `Option<*const T>`, `Option<Option<bool>>`, `Option<Option<&T>>` and `Option<Cell<bool>>`. Sizes (8,8), (16,8), (1,1), (16,8), (2,1) match. `fields_are_padded` is (24,8). `two_functions_do_not_mix` splices two function pointers (ids 1 and 2) at the same origin 64.
- `pointer_layout target 1` has niche `range 0 lowest`, so exactly the number 0 (`Layout/Scalars.antt:124-151`).
- **Transmute provenance** (claim 23): the conclusion is correct. `transmute` encodes with the old layout and decodes with the new. An integer layout decodes via `read_number`, which ignores provenance. An integer encodes with `no_provenance`, and `read_provenance` then yields none. Pointer → int → pointer by transmute gives a pointer with no provenance. The chapter labels this as inference, which is appropriate.
- **No exposure API in `core`** (claim 24): confirmed. A grep of `library/` finds no `expose_provenance`. `core::intrinsics` and `operations.rt` declare `addr`/`with_addr`.
- **Optimizer alias tests** (claim 25): the quotes are accurate, and the causal reading is marked as interpretation. The refinement function README backs it ("Code can't load a byte that MIR hasn't", `refinement/function/README.md`, Limits), so the chapter could cite that too.
- Pointer comparison compares only addresses (`Operators.antt:159`).
- External: Rust strict/exposed provenance APIs stable in 1.84 (std docs list `with_exposed_provenance` "1.84.0"). Tree Borrows is PLDI 2025. Kang et al. PLDI 2015 author list. CompCert memory model v2 (INRIA RR, 2012) with fragments. The Memarian et al. example and GCC output are consistent with the POPL 2019 / N2012 material.

### Verdict, Chapter 3
This is an accurate and careful chapter. Almost every Rattle quote checks out verbatim, the layout numbers are right, and the inferences it flags (transmute provenance, no `core` exposure API) hold. The one substantive problem is §3.6. It tells the reader that a stack allocation runs out through `MemoryChoice`'s `none`. In fact that `none` exists only for `map_pages`, where it is a returned refusal. Stack and table exhaustion are a separate nondeterministic `runs_out` rule in `Machine.antt`, and heap exhaustion is an explicit library abort. This is precisely the concept the reader has said they don't get, so §3.6 and §3.8 should spell it out. The rest is minor precision: the `as`-cast direction, the `Cell` niche rationale, one misattributed quote, overlapping blocks through holes, and the narrower sorting rule.

---

## Chapter 4: Threads and what each one has seen

### Findings

**C4-1. critical. §4.3 and §4.12: "41 ways" is wrong**
- *Location:* §4.3, "`MEMORY.md` lists 41 ways in which Intel's or AMD's processors may depart from plain TSO". §4.12 repeats "lists 41 ways real chips may depart from plain TSO".
- *Problem:* `MEMORY.md`'s summary table has **42** numbered entries (1-42, under groups A-F, the last being "42. A store to a monitored line does not end MWAIT"), plus a separate unnumbered group **G, memory types**. It also has 42 `### N.` sections. Several entries aren't visible from user code: the "Ring 3" column says "no" or "observable" for many in group E. "Depart" also slightly overstates the file, which says processors "may behave differently from plain x86-TSO on ordinary memory".
- *Evidence:* `x86-model/x86/docs/MEMORY.md:3`, summary table lines ~37-82 (row 42 and row "G. Memory types"). `grep -c '^### [0-9]' MEMORY.md` = 42.
- *Fix:* "`MEMORY.md` lists 42 numbered ways, plus a group on memory types, in which Intel's or AMD's processors may behave differently from plain TSO. Some are visible only to a kernel." Fix §4.12 to match.

**C4-2. major. §4.8: the flagged contradiction can be settled, and the chapter leaves it unresolved**
- *Location:* §4.8, "What isn't proved", the quote of `logic/README.md` ("No theorem says that `SeqCst` accesses are sequentially consistent, or that x86's usual mapping stays within the machine…"), and the next paragraph, "I can't fully square the second half of that sentence with the backend's documents … Readers who need certainty should read `threads/src/Theorem.antt` themselves."
- *Problem:* I read the actual statements. The backend has a **proved** theorem that covers exactly x86's usual mapping, for compiled programs:
  1. `compiler/backend/refinement/threads/src/Theorem.antt` defines `ThreadsAreCorrect`. For any processor, host and source, if every function in every region `Implements` its MIR (`IsLinked`), the start is valid, the target is `x86_64`, and the source is `IsSafe`, then the process on the store-buffer machine `FollowsSource`. `threads/src/Proofs/Theorem.antt:119` proves it (`pub threads_are_correct : ThreadsAreCorrect`). `DETAILS.md:125` says "None of this is trusted, except `x86`'s `Subset`". `docs/THREAT_MODEL.md:3` says "Proofs can't contain holes or add their own axioms."
  2. The mapping is fixed by `Implements` itself, not left to a backend's discretion. `refinement/function/src/Operations.antt:134-138`: `atomic_access _ atomic_load _ = reads` (every atomic load, `SeqCst` included, is a plain load); `atomic_access acquire_release (atomic_store _) false = writes` ("A release store needn't be locked"); everything else is `updates`, "a locked read and write, which is also a full fence" (`function/src/Processor.antt:58`). So a `SeqCst` store or any RMW must be a locked instruction, and a fence is a locked update of a private byte (`Operations.antt:150-153`). `threads/src/Buffers.antt:106-108` gives the store-buffer meaning of each. This is the standard C++→x86 mapping (load = MOV, release store = MOV, `SeqCst` store = XCHG, RMW = LOCK-prefixed). The threads proof explicitly handles `seq_cst` and the global view (`threads/src/Proofs/Endless/Growth.antt:189-204`, `Proofs/Landing/Atomic.antt`, which uses `fenced`).
  
  So the second clause of `logic/README.md:211` is contradicted, or at best stale, as a statement about Rattle's compiled code. The README and the backend came in the same "Initial release" commit (`3237c1496`), so git history can't tell which is older. What genuinely remains unproved is the **first** clause: no theorem says MIR's `SeqCst` accesses are sequentially consistent (no DRF-SC-style theorem). There are also caveats on the threads theorem itself: it holds only for fault-free (`IsSafe`) sources, its machine is the `threads` store-buffer machine (connected to the x86 model by the `x86` library, with `Subset` trusted), and it's per-program rather than an abstract theorem about the mapping. The chapter's §4.11 row ("tested, not proved, to be SC") is right. The "I can't square" paragraph, and the summary's implication that the mapping is only tested, should go.
- *Evidence:* As listed above. Also `refinement/function/README.md` ("`../threads` deals with threads, once for all backends"; "Each of MIR's atomic steps is one instruction").
- *Fix:* Replace the paragraph beginning "I can't fully square…" with: "The second half of that sentence is out of step with the backend. `compiler/backend/refinement/threads` proves, with no trusted parts beyond the x86 model's `Subset`, that a compiled program whose functions each meet `Implements` behaves, on a machine with store buffers, as its MIR allows, provided that MIR is fault-free (`threads_are_correct`). `Implements` fixes the mapping: every atomic load is a plain load, a release store may be a plain store, and a `SeqCst` store, every read-modify-write and every fence must be a locked instruction (`refinement/function/src/Operations.antt`). That is x86's usual mapping, so for the code Rattle emits, the mapping *is* proved to stay within MIR's machine. What remains unproved is the first half: no theorem says that MIR's `SeqCst` accesses are sequentially consistent." Also add to §4.8's backend paragraph that the quick backend's `SWAP` for a `SeqCst` store isn't a free choice: `Implements` requires a locked instruction.

**C4-3. minor. §4.8 "What's tested": overstates what `OnlyIfWeak` checks**
- *Location:* §4.8, "With `SeqCst` accesses, SB, 2+2W and IRIW give only SC outcomes (the table above)." The §4.7 table makes a similar implication.
- *Problem:* `OnlyIfWeak test outcome` checks only that the *one named* non-SC outcome is reachable under acquire/release and unreachable under `SeqCst`. It doesn't enumerate all `SeqCst` outcomes and compare them with an SC set.
- *Evidence:* `logic/semantics/machine/tests/src/Litmus.antt:96-100`.
- *Fix:* "With `SeqCst` accesses, the characteristic weak outcome of each of SB, 2+2W and IRIW is unreachable."

**C4-4. minor. §4.7 litmus table: the untested cell isn't marked**
- *Location:* §4.7 table, MP row, "Rattle, `SeqCst`: forbidden".
- *Problem:* `new_flag_and_old_data_is_refused` uses acquire/release only (`Threads.antt:133-146`). The `SeqCst` cell is an inference, as `ch04.claims.md` #8 admits, but the table doesn't say so. The x86-TSO column is correctly flagged as the author's analysis, and I agree with it, including that a failed `LOCK CMPXCHG` is still locked and drains.
- *Fix:* Mark the cell "forbidden (inferred; untested)", or add a footnote.

**C4-5. minor. §4.8: `mixing_is_weaker` is misdescribed**
- *Location:* §4.8, "one thread doing a release store to `x`, and two threads doing `SeqCst` loads and a `SeqCst` store."
- *Problem:* The test has three threads: a release store to byte 0; `SeqCst` load 0 then `SeqCst` load 1; and `SeqCst` store to byte 1 then `SeqCst` load 0.
- *Evidence:* `Litmus.antt:138-147`.
- *Fix:* "a release store to `x` in one thread; a second thread makes `SeqCst` loads of `x` then `y`; a third makes a `SeqCst` store to `y` then a `SeqCst` load of `x`."

**C4-6. minor. §4.11 table: the C++20 row is merged with RC11 on thin air**
- *Location:* §4.11, row "C++20 / RC11 … Thin air: RC11 forbids po ∪ rf cycles".
- *Problem:* C++20 adopted RC11's `seq_cst` repair (P0668), not RC11's ban on po ∪ rf cycles. C++20's relaxed atomics still carry only the out-of-thin-air recommendation. The merged row invites the reader to think C++20 forbids those cycles.
- *Fix:* Split the row, or write "C++20: still only a recommendation; RC11 (a proposal): forbids po ∪ rf cycles". Change the Rust row's "as C++20" to match.

**C4-7. minor. §4.5: "only in a non-normative note"**
- *Location:* §4.5, "the standards discourage them only in a non-normative note."
- *Problem:* In C++ since C++14, the text is normative *recommended practice* ("Implementations should ensure that no 'out-of-thin-air' values are computed…", [atomics.order]). It's non-binding, but it isn't a note. The C11 wording differs. Unverified clause by clause in this review.
- *Fix:* "the standards discourage them only with a non-binding recommendation."

**C4-8. minor. Further reading and §4.3: Ex86 title truncated**
- *Location:* "A. Raad et al., 'Extending Intel-x86 Consistency and Persistency' (Ex86), POPL 2022."
- *Problem:* The full title has a subtitle. The authors are Raad, Maranget and Vafeiadis (PACMPL 6, POPL, article 22, 2022).
- *Evidence:* https://popl22.sigplan.org/details/POPL-2022-popl-research-papers/22/ ; https://hal.science/hal-03426997
- *Fix:* "A. Raad, L. Maranget and V. Vafeiadis, 'Extending Intel-x86 Consistency and Persistency: Formalising the Semantics of Intel-x86 Memory Types and Non-temporal Stores,' POPL 2022."

**C4-9. minor. §4.6: what a write does to messages**
- *Location:* §4.6, "Each atomic write also leaves a message at its location".
- *Problem:* This is true but incomplete in a way that matters for coherence. *Every* write, plain ones included, first discards the messages it overlaps ("A write replaces the messages that it overlaps"). Then an atomic write inserts its new message at its age. A failed compare-exchange leaves no message.
- *Evidence:* `machine/src/History.antt:107-118`; `World.antt:156-176`.
- *Fix:* Add: "Any write, plain or atomic, first replaces the messages it overlaps. A compare-exchange that fails writes nothing and leaves no message."

**C4-10. minor. §4.9: the RMW insertion rule isn't RMW-specific**
- *Location:* §4.9, "an RMW inserts its message directly in front of the one it read, marked `is_update`, and no later write may be inserted between the two."
- *Problem:* This is accurate. But every atomic write at age *k* goes directly in front of the message at age *k* (`insert_message new age messages`). What makes an RMW special is only that it *read* that message and sets `is_update`, which stops later writes from slipping between it and the message it read. Readers may otherwise think plain stores always go to the front, which contradicts §4.7's correct statement.
- *Evidence:* `History.antt:139-145`; `World.antt:162-170`.
- *Fix:* "Like any atomic write, an RMW goes directly in front of the message at its age, which for an RMW is the one it read. It is marked `is_update`, so no later write may be inserted between the two."

### Checked and confirmed (no finding)
- Verbatim: semantics README lines 16, 72-75; `History.antt` header (4-7), `conflict` (50-55), `record_access` comment (107-108), `message_at_age` comment (132-133), message `view` comment ("what a reader acquires"), `fenced` comment; `World.antt` `SeqCst` comment (179-180), system-call comment (211-212), wait comment (253-254); `Machine.antt:134`; `Fairness.antt:76-81`; `atomic.rt:12, 24-29`; `REFERENCE.md:463`; `logic/README.md:34, 36, 151, 182, 207, 211, 212`; `x86-model/x86/docs/MEMORY.md:11-16`; `x86-model/x86/README.md:37` (`Ex86IsTso`); `Counting.antt:4-5`; `BrokenCode.antt:44` and `Broken.antt:105` (`late_read_races`); `Alive.antt:6`; `Borrowing.antt:4`; `Assertion.antt:4`; `Word.antt:4, 24-27`; `SeqCst.antt` (sep) lines 4-5; contracts `SeqCst.antt:4`; `FutexProtocol.antt:4`; `refinement/function/README.md:7, 9`; `passes/README.md:10`; `build/README.md:8`; `RELATED_WORK.md:78, 85, 86, 104`; top-level `README.md:100` cites Cho et al.
- Litmus outcomes: `store_buffering`, `buffering_by_updates`, `both_first_writes_win` and `readers_disagree` are all `OnlyIfWeak` with `(refl, refl)`; `mixing_is_weaker` is `refl`; `only_seq_cst_always_wakes` is `(loses_a_wake true ≡ false) × (loses_a_wake false ≡ true)`, matching the description. `Threads.antt`: `fences_refuse_that` refuses the schedule that gave `both_read_zero`; `new_flag_and_old_data_is_refused`; `early_free_races`.
- `Races.antt`: `these_race` includes plain/plain, write/read, `stores 4`/read, `stores 4`/`stores 8`; `these_do_not` includes read/read and `stores 4`/`stores 4`; `an_unseen_allocation_races`. All match.
- `SeqCst` rules 1-3 match `before_seq_cst`, `after_seq_cst` and `skips_nothing_fenced`. The fence semantics match `after_fence`.
- Quick backend: `codegen/quick/src/scalars/intrinsics.rt:337-338` (`AtomicStore(SeqCst) => SWAP`). `updates.rt` loop text and `#[partial]` match. `Fetching.antt` test names match.
- The thin-air argument (§4.7) is marked as interpretation and is sound for this machine. Reads only return messages already in the list, and an atomic read always acquires.
- `--unproved` exists (`docs/REFERENCE.md:52`, `docs/GUIDE.md:33`).
- External facts I'm confident of (not all re-fetched): Lamport 1979 two pages; Adve–Hill and Gharachorloo et al. ISCA 1990; Manson–Pugh–Adve POPL 2005; Ševčík–Aspinall ECOOP 2008; Boehm PLDI 2005; Boehm–Adve PLDI 2008, "Foundations of the C++ Concurrency Memory Model" (correct); Owens–Sarkar–Sewell TPHOLs 2009 and the CACM 2010 author list; Batty et al. POPL 2011; Boehm–Demsky MSPC 2014; Batty et al. ESOP 2015 author list; promising semantics POPL 2017; RC11 PLDI 2017 author list; P0668 by Boehm, Giroux and Vafeiadis; Rust docs "same as C++20"; Lahav, Namakonov, Oberhauser, Podkopaev, Vafeiadis, OOPSLA 2021 (author list consistent with my knowledge, not re-fetched).
- Cross-chapter: consistent with ch01 §1.5 on the heap and stack, and with ch12 §12 on store buffers. No contradictions found.

### Verdict, Chapter 4
The history is strong and the Rattle facts are largely accurate. Quotes check out verbatim, the litmus test names and outcomes match `Litmus.antt`/`Threads.antt`, and the race table matches `Races.antt`. Two things must change. The "41 ways" figure is wrong: there are 42 numbered entries, plus a group on memory types. More importantly, the chapter treats an apparent contradiction in the docs as unresolvable when the repository settles it. `threads_are_correct` is a proved, untrusted theorem, and `Implements` hard-wires x86's usual mapping (plain loads, unlocked release stores, locked `SeqCst` stores, RMWs and fences). So for Rattle's compiled code the mapping *is* proved to stay within MIR's machine, given a fault-free source. Only "`SeqCst` is SC" remains unproved, and the logic README's second clause is out of step with the backend. The remaining findings are precision issues: `OnlyIfWeak` checks one outcome, the MP/`SeqCst` cell is an inference, `mixing_is_weaker`'s threads are misdescribed, and C++20 is merged with RC11 on thin air.

---

## Counts

| Chapter | critical | major | minor |
|---|---|---|---|
| Ch 3 | 0 | 1 | 8 |
| Ch 4 | 1 | 1 | 8 |

## Five most serious
1. **C4-2 (major):** the "contradiction" is resolvable. `threads_are_correct` is proved, and `Implements`/`atomic_access` fixes x86's usual mapping, so the logic README's "no theorem says … x86's usual mapping stays within the machine" is stale for compiled code. Only "SeqCst is SC" is unproved.
2. **C4-1 (critical):** "41 ways" should be 42 numbered entries plus group G in `MEMORY.md`.
3. **C3-1 (major):** §3.6 attributes stack exhaustion to `MemoryChoice`'s `none`. For `allocate_stack` the choice is `ℕ`, and running out is `runs_out` in `Machine.antt`. `none` exists only for `map_pages` and is returned, not an abort. This is the reader's key confusion.
4. **C4-3 / C4-4 (minor):** the litmus claims are overstated. `OnlyIfWeak` excludes one outcome rather than proving "only SC outcomes", and the MP/`SeqCst` cell is untested.
5. **C3-3 (minor):** the `Cell<bool>` niche rationale ("write 2 through the cell") is mechanically impossible. Rattle's reason is that the bytes change while the enum is matched.

## Resolution (Chapter 3)

I checked every finding against the repository and applied all nine to `chapters/ch03.md`.

- **C3-1 (major), accepted.** I confirmed `MemoryChoice (allocate_stack _ _) = ℕ` and `MemoryChoice (map_pages _) = Option ℕ` (Memory.antt:174-177), and the `runs_out` rule (Machine.antt:57-63). §3.6 now says the stack address is any natural number. It attributes stack and table exhaustion to `runs_out` and quotes its comment. It also says `map_pages`' `none` is a refusal returned to the program, not an abort. The "address space fills" paragraph now says that the only way on is the `stack_overflow` `runs_out` always offers. §3.11's machine-choice list now includes running out of stack or table room, and describes the `map_pages` refusal correctly.
- **C3-9, accepted.** §3.8 now says that the allocator turns a refusal into null or an explicit `abort heap_overflow`. It also has a new paragraph on the two kinds of running out: stack and tables are nondeterministic, while the heap runs out at an explicit library abort. Both are runs of the MIR program, and the paragraph cross-references Chapter 1, §1.5, which is consistent with ch01.
- **C3-3, accepted.** I replaced the "write 2 through the cell" mechanism with Syntax.antt:338's reason: the tag would live in bytes that a shared `&Cell` may change while the enum is being matched. I added the 2020 date for Rust's `UnsafeCell` change, taken from the reviewer's issue and PR references.
- **C3-4, accepted.** The "Within one static…" quote is now attributed to `logic/semantics/README.md`.
- **C3-5, accepted.** The text now says that no two live blocks both *hold* an address. It notes that their ranges can overlap via unmapped holes, which `has_address` excludes.
- **C3-6, accepted.** The sorting scope is now precise: simple types are fully sorted, other parameterless structs may move their simple fields to the end, and generic types or types with a `repr` keep their order (lib.rt:4-12).
- **C3-2, accepted.** Only a raw-pointer-to-integer `as` cast exposes. A cast between pointer types is just an operand.
- **C3-7, accepted.** DR 260 is now "raised in 2001 and answered a few years later".
- **C3-8, accepted.** The text now cites ISO/IEC TS 6010:2025 (May 2025) in §3.7 and in the further reading. As the coordinator asked, I also firmed up the date for Rust's exposed and strict provenance: stable since 1.84 (January 2025).

The chapter is now about 6,500 words from the heading, within the brief's range. `ch03.claims.md` has an update section listing these changes.

## Resolution (Chapter 4)

I checked the cited evidence myself and edited `chapters/ch04.md` in place.

- **C4-1 (critical), fixed.** `grep -c '^### [0-9]' MEMORY.md` gives 42, and summary row 42 plus row "G. Memory types" are present. §4.3 and §4.12 now say "42 numbered ways, plus a group on memory types", quote the file's "may behave differently from plain x86-TSO on ordinary memory", and note that some are visible only to a kernel.
- **C4-2 (major), fixed.** I confirmed that `threads_are_correct : ThreadsAreCorrect` is proved at `threads/src/Proofs/Theorem.antt:119`, and that `atomic_access` in `function/src/Operations.antt:134-138` (with `IsAtomic`/`is_fence` to line 153, and `updates` = "a locked read and write, which is also a full fence" in `Processor.antt:58`) fixes x86's usual mapping. The "I can't square" paragraph is replaced. §4.8 now quotes `atomic_access` and states that the mapping is proved to stay within MIR's machine for compiled code, given an `IsSafe` source, on the store-buffer machine with the x86 model's `Subset` trusted. It notes that the README and the backend share one initial commit, and that only "`SeqCst` is SC" remains unproved. The quick backend's `SWAP` is now described as required by `Implements`. The summary is updated to match.
- **C4-3, fixed.** The text now says that each `OnlyIfWeak` test excludes one named weak outcome, in both §4.7 and §4.8.
- **C4-4, fixed.** The MP `SeqCst` cell reads "forbidden (inferred; not tested)", with an explanation under the table.
- **C4-5, fixed.** The three threads of `mixing_is_weaker` are described correctly.
- **C4-6, fixed.** C++20 and RC11 are now separate rows. C++20's thin-air cell reads "still only a non-binding recommendation", and Rust says "as C++20". The Rattle thin-air cell is marked "in my reading". §4.5 now says C++20 adopted the `seq_cst` repair but not the ban on cycles.
- **C4-7, fixed.** The note is now called a "non-binding recommendation".
- **C4-8, fixed.** The full Ex86 title and its authors are given in §4.3 and in Further reading. I didn't re-fetch them; this relies on the reviewer's links.
- **C4-9, fixed.** §4.6 now says that any write first replaces the messages it overlaps, and that a failed compare-exchange leaves no message (verified in `History.antt` `record_access`, `World.antt` `perform_atomic`).
- **C4-10, fixed.** §4.9 now says that, like any atomic write, an RMW goes in front of the message at its age, and `is_update` is what's special about it.

I made small trims elsewhere to stay near BRIEF.md's length limit: about 6,600 words of prose, excluding code and Further reading. `ch04.claims.md` has an update section listing these changes.
