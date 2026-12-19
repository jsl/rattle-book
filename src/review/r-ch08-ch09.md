# Adversarial review: Chapter 8 ("From code to goals") and Chapter 9 ("Separation logic and ownership")

Reviewer method. I checked every verbatim quote in both chapters against Rattle's repository (github.com/anthropics/rattle) with a script that normalizes whitespace and comment markers. Every Rattle/AnTT quote except the ones flagged below matches character for character, ignoring dropped `**bold**` markers. I read the relevant sources in full or in part: `compiler/proving/derivation/README.md`, `compiler/proving/proof-terms/README.md`, `logic/README.md`, `logic/typing/README.md`, `logic/statements/README.md`, `docs/BY_HAND.md`, `docs/GUIDE.md`, `docs/REFERENCE.md`, `docs/THREAT_MODEL.md`, `RELATED_WORK.md`, `logic/ownership/src/{Formula,Shift,Marking,Setting}.antt`, `logic/ownership/src/Stored/{Meaning,World}.antt`, `logic/ownership/src/Observations/Tracking.antt`, `logic/assertions/src/{Assertion,Shares,Ghost}.antt`, `logic/sep/src/Triple.antt`, `logic/triples/src/Triple.antt`, `logic/specs/src/Spec.antt`, `library/core/specs/Cells/PlainCell.antt`, `library/core/src/cell/plain_cell.rt`, `library/core/README.md`, `antt/docs/primer-tactics.md` and `antt/docs/overview.md`. I also checked the captured `.dev` goal output and status notes from the author's JSON decoder experiment. For external facts I read the RustBelt (POPL 2018) and RustHornBelt (PLDI 2022) PDFs and searched for the Nola paper.

Consistency note (MIR resource exhaustion: only stack and table room run out nondeterministically, and `heap_overflow` is an explicit abort executed by library code). Neither chapter states anything about resource exhaustion that conflicts with this. `logic/README.md` "What `IsCorrect` doesn't say" (lines 128–130) is consistent with it: stack and tables are allowed everywhere, and heap only "unless it says otherwise". So is "Panics, running out of heap, … each need the triple's permission" (line 33). No finding.

---

## Chapter 8: From code to goals

### Findings

**C8-1. Severity: major.**
- **Location:** §8.9: "When either fails, it often says why. The primer says 'The goal does not follow' comes 'with values at which the hypotheses hold and the goal fails, which the call has checked.' That's a checked counterexample, similar to an SMT model. The [captured goal output] in the JSON experiment has a real one, from `omega` …: 'All of that holds, and the goal fails, at `after` = 1, ...'"
- **Problem:** This conflates two tactics. The "which the call has checked" sentence in the primer is about `grind` and `grind_qf`. The primer gives `omega` no such guarantee. It says `omega`'s values come from "what it read", and that where an atom names a variable "it says that the values may be no real counterexample". The quoted goal-output line says exactly that, immediately after the part the chapter quotes: "These values may be no real counterexample: `omega` takes `length (take … ++ …)` …". So the chapter calls "real" and "checked" a counterexample that the compiler itself labels as possibly spurious. The ellipsis hides the disclaimer. (The claims file, item 25, says the quote was "copied verbatim"; it was truncated.)
- **Evidence:** `antt/docs/primer-tactics.md:605-608` (omega: "may be no real counterexample"), `:678` and `:703` (the "checked" sentences, for `grind`/`grind_qf`); the experiment's captured goal output.
- **Fix:** "`grind` and `grind_qf` back 'The goal does not follow' with values that the call has checked, much like an SMT model. `omega` prints values too, but warns when they may be no real counterexample. The experiment's captured goal output has such a case: 'All of that holds, and the goal fails, at `after` = 1, … These values may be no real counterexample: …'. That is why the skill file says that impossible values mean a fact is missing."

**C8-2. Severity: minor.**
- **Location:** §8.3, wp table: "`while b inv I do S` | `I`, plus separate checks that `I ∧ b` gives `wp(S, I)` and `I ∧ ¬b` gives `Q`".
- **Problem:** The chapter defines `wp` as total correctness ("guarantees `S` terminates"). The row given is the partial-correctness (`wlp`) rule. Total correctness also needs a variant that decreases. The chapter later makes much of `loop-i-smaller`, so the omission is noticeable.
- **Evidence:** Dijkstra 1976 / standard presentations.
- **Fix:** Add "(for `wlp`; `wp` also needs a variant that decreases on each iteration, Chapter 10)".

**C8-3. Severity: minor.**
- **Location:** §8.7: "The trusted base is still not small: AnTT's kernel, elaborator and cache, the front end that lowers source to MIR, and the logic's definitions and theorem statements."
- **Problem:** The list reads as complete but isn't. `THREAT_MODEL.md` also trusts the standard library's contracts ("which are what rule out heap overflows, use after free, and double frees"), the x86/Linux machine model ("tested … but not proven"), the driver, the `rattle` executable's bootstrap and the libraries it links, and Bazel with its caches.
- **Evidence:** `rattle/docs/THREAT_MODEL.md:21-29`.
- **Fix:** "…the logic's definitions and theorem statements, the standard library's contracts, the machine model, the driver and the build, among others (`docs/THREAT_MODEL.md`)."

**C8-4. Severity: minor.**
- **Location:** §8.5: "A `&mut T` is the only way to reach its target while it lives, and nobody mutates the target of a `&T`."
- **Problem:** Stated without the interior-mutability exception (`Cell`, `RefCell`, atomics, `Mutex`). Chapter 9 §9.5 and §9.11 rely on exactly that exception (`Cell`'s sharing predicate allows writes).
- **Fix:** "…and, except through interior mutability (`Cell`, atomics, locks), nobody mutates the target of a `&T`."

**C8-5. Severity: minor.**
- **Location:** §8.11, Twins: "Rattle always needs a twin."
- **Problem:** This overstates permanence. The source says contracts "cannot *yet* call Rattle functions directly".
- **Evidence:** `rattle/examples/exprc/README.md:47`.
- **Fix:** "Today Rattle always needs a twin; the exprc README says clauses can't call Rattle functions 'yet'."

**C8-6. Severity: minor.**
- **Location:** §8.7: "VST, RefinedC and RefinedRust generate their proofs inside Coq, whose kernel checks everything."
- **Problem:** VST proofs are mostly written interactively, with the VST-Floyd tactics, not generated. RefinedC and RefinedRust do generate proofs automatically through Lithium. "Generate" fits the latter two only.
- **Fix:** "VST proofs are written in Coq, and RefinedC and RefinedRust generate theirs inside Coq; either way Coq's kernel checks everything."

**C8-7. Severity: minor.**
- **Location:** §8.4: "Extended static checking, developed at DEC's Systems Research Center in the 1990s … ESC/Java (… PLDI 2002)".
- **Problem:** ESC/Modula-3 was DEC SRC. ESC/Java was largely done at Compaq SRC, after Compaq bought DEC in 1998. This is harmless imprecision.
- **Fix:** "developed at DEC's (later Compaq's) Systems Research Center".

**C8-8. Severity: minor (quote form).**
- **Location:** §8.8: "Editing other statements renames a goal only if…".
- **Problem:** The source reads "So editing other statements…". The quote silently drops "So" and changes the capitalization.
- **Evidence:** `compiler/proving/derivation/README.md:139`.
- **Fix:** Quote as "[E]diting other statements renames a goal only if…", or quote with "So".

**C8-9. Severity: minor.**
- **Location:** §8.10: "A `#[total]` function needs one for every loop except a `for`".
- **Problem:** The sentence is incomplete in a way that can mislead. In a non-total function, "a loop under a lock with a level" also needs a measure.
- **Evidence:** `compiler/proving/derivation/README.md` ("Goals", first bullet).
- **Fix:** Add "(and in any function, a loop under a lock with a level)".

### Verified, no finding (selected)
- All ghost-name mechanics: `mut γ now`, `.old` = `now`, `.new` = `π γ` (`docs/BY_HAND.md:253`); `observed λ π. P` (BY_HAND table); `borrow-p` / `end-p` (derivation README, "What a goal knows"); `through_borrows` proof verbatim (`proof-terms/tests/examples/claims/proofs/Lib.antt`); `last_mut` invariant and the `returns-in-Last-clause-updates` field verbatim (`…/lists/proofs/{Invariants,Lib}.antt`); the five goal names; `loop-i-settled`; `f-size` "mustn't depend on a `&mut`'s last value".
- The three ghost-name quotes come from `derivation/README.md:9`, `logic/README.md:37` and `logic/typing/README.md:8`. They are correct apart from dropped bold markers.
- The goal-output excerpt is a fair trim of the real output. The `.dev` "gives no verdict" quote is at `skills/rattle/SKILL.md:20`. The experiment's status notes confirm the open Accepts/Rejects goals and the reason.
- The `max`, `average`, `prove!` and exprc quotes, and the Answers table, all match.
- History in §8.2–8.5 (Turing 1949, Floyd 1967, Hoare 1969/1971, Dijkstra 1975/1976, King 1969 CMU, Nelson–Oppen TOPLAS 1979, Flanagan–Saxe POPL 2001, Barnett–Leino PASTE 2005, ESC/Java PLDI 2002, Boogie FMCO 2005, Z3 TACAS 2008, Dafny LPAR 2010, Why3 ESOP 2013, Prusti OOPSLA 2019 with pledges, Creusot ICFEM 2022, Verus OOPSLA 2023 / SOSP 2024, Abadi–Lamport TCS 1991, RustHorn ESOP 2020, RustHornBelt PLDI 2022, confirmed from the PDF, and "The Future is Ours" POPL 2020) is correct as far as I can tell. The Stanford Pascal Verifier is only loosely tied to Nelson–Oppen in the text, which is safe.
- §8.6's statement that in RustHornBelt "ownership assertions may depend on" prophecies is right. RustHornBelt's ownership predicate takes a clairvoyant value `â ∈ Clair A = ProphAsn → A` (RustHornBelt §3.2). Chapter 9 contradicts it; see C9-4.

### Overall verdict, Chapter 8
This is a strong, carefully sourced chapter. Every Rattle quote I checked is real, the ghost-name explanation matches the derivation README, BY_HAND.md and the logic, and the goal-record exposition is accurate. The one substantive error is in §8.9. It presents `omega`'s counterexample in the experiment's captured goal output as "checked" and "real", by borrowing a guarantee the primer gives only to `grind`/`grind_qf`, and it cuts off the file's own warning that the values "may be no real counterexample". The other findings are small: an incomplete trusted-base list, the wp `while` row being the partial-correctness rule, a missing interior-mutability caveat, and "always" where the source says "yet". Fix C8-1 before publication; the rest are polish.

---

## Chapter 9: Separation logic and ownership

### Findings

**C9-1. Severity: critical.**
- **Location:** §9.11 (last sentence): "The source language keeps Rust's rules, but the logic can't justify the distinction, so the guarantee that a guard stays on its thread comes from the untrusted front end, not the theorem."
- **Problem:** The front end is explicitly *trusted* in Rattle's threat model. Only the borrow checker and proof generator are untrusted. Calling the type checker part of an "untrusted front end" misstates the trusted base. The accurate statement is that this guarantee rests on the (trusted, unproved) front end's type checking, outside the theorem.
- **Evidence:** `rattle/docs/THREAT_MODEL.md:22` ("**The front end**: Proofs are about MIR, so a bug in lowering source to MIR … means that we verify the wrong program"); `:29` ("The borrow checker and proof generator are not trusted"); `logic/README.md:194` ("only the type checker keeps a lock's guard on its thread").
- **Fix:** "…so the guarantee that a guard stays on its thread rests on the front end's type checker, which is trusted but not proved, and not on the theorem."

**C9-2. Severity: major.**
- **Location:** §9.10: "When code takes `&x` of a place holding a `T`, RustBelt converts a full borrow of the place into `T`'s sharing predicate. That conversion is a law each type must satisfy, and it has to be proved when the sharing happens. Rattle postpones it." Also the summary bullet: "Sharing is delayed, so no spec has to prove a type's sharing law up front."
- **Problem:** The chapter presents delayed sharing as Rattle's departure from RustBelt. But Rattle's own `RELATED_WORK.md` credits *RustBelt* with "delayed sharing", and §9.5 even quotes that line. The two sections contradict each other. RustBelt's POPL paper does state `ty-share` as an update applied at the moment of sharing; I checked the PDF. But RustBelt's model (Jung's Coq development and thesis) already defers the inner type's sharing behind pointers. As I recall, the sharing predicates of `Box`/`&mut` hold a persistent update that produces the pointee's `shr` on first use. That is where the "delayed sharing" credit comes from. (I could not retrieve the thesis text to quote it, so the RustBelt-internals part is unverified. The RELATED_WORK credit is verified.) What Rattle changes is the *granularity and default*: every `&T` stays a full borrow inside an invariant until someone looks, "one level deep", so no spec carries a type's laws. RustBelt has no such general deferral.
- **Evidence:** `rattle/RELATED_WORK.md:102` ("*RustBelt* (POPL 2018): the lifetime logic, a type's ownership and sharing, and delayed sharing"); RustBelt POPL 2018 §4 (ty-share); `logic/ownership/src/Stored/Meaning.antt:58-63, 81-83`.
- **Fix:** Replace the first paragraph of §9.10 with: "RustBelt's typing rule for `&x` uses each type's sharing law (`ty-share`), and its model already postpones sharing what lies behind a pointer until it is used; `RELATED_WORK.md` credits RustBelt with this 'delayed sharing'. Rattle makes the postponement uniform: a `&'κ T` holds an invariant of `delayed T`, which stays a full borrow until somebody uses `T`'s sharing law on it, one level deep."

**C9-3. Severity: major.**
- **Location:** §9.7: "How does this avoid circularity in the end? In my reading, by universe levels in place of step indices. … The README's limits name exactly where this bites:" (followed by four limits).
- **Problem:** The reading is marked as interpretation, but the repository answers the question differently and explicitly. In `Stored/Meaning.antt`, "Ownership is the least solution of every crate's definitions". It is built as `holds k T m s = exists λ n. to_depth n k T m s`, where `to_depth` unfolds type definitions to a finite depth that "counts the boxes and fields of a finite value, and stops at each borrow. It isn't a step index, since running a program doesn't spend it." What stops the recursion is (a) storing formulas as syntax and (b) a least fixed point by finite depth that stops at borrows and invariants. The fixed point needs monotone definitions, which is why `mean_by false` makes wands and `∀` false (`Formula.antt`: "so every definition is monotone"). Universe levels only stop a formula from quantifying over assertions. The attributed limits also have their own stated reasons that aren't about universes, e.g. "There is no weakest precondition, *since a triple is a derivation*."
- **Evidence:** `logic/ownership/src/Stored/Meaning.antt:4, 93-104, 148-160`; `logic/ownership/src/Formula.antt:63`; `logic/README.md:201`.
- **Fix:** "How does this avoid circularity? A stored borrow or invariant holds a formula, which is data. And what a type owns is defined as the least solution of all the crates' definitions: `holds` unfolds a type's definition to any finite depth, and stops at each borrow, whose contents are read only when it is opened. The source notes that this depth 'isn't a step index, since running a program doesn't spend it.' A least solution needs every definition to be monotone, which is why a wand or a `for all` is false outside a borrow or an invariant (`mean_by`'s `in_full`). Universe levels add one more restriction: `Formula` lives in `Type (𝓁 + 1)` and `Assertion` in `Type (𝓁 + 2)`, so a formula can't quantify over assertions." Then present the README limits as limits, each with its own stated reason.

**C9-4. Severity: major (also a cross-chapter contradiction).**
- **Location:** §9.9: "Prophecies are subtle in a separation logic, because an assertion that depends on one is 'true' now for reasons that haven't happened yet. RustHornBelt needed careful machinery to keep ownership from depending on prophesied values."
- **Problem:** This describes RustHornBelt backwards. Its ownership predicate is *parameterized by* a clairvoyant (prophecy-dependent) value: `⟦T⟧(â, t, v)` with `â ∈ Clair A ≜ ProphAsn → A`. Its "parametric prophecies" let reasoning *refer to* prophesied values while staying parametric in them. Chapter 8 §8.6 gets this right ("In RustHornBelt … ownership assertions may depend on them"), so the two chapters contradict each other. The contrast Rattle draws ("Ownership never depends on a last value") only makes sense if RustHornBelt's ownership *does*.
- **Evidence:** RustHornBelt, PLDI 2022, §3.1–3.2 ("the ownership predicate has the form ⟦T⟧(𝑎, 𝑡, v)… clairvoyant monad Clair 𝐴 ≜ ProphAsn → 𝐴"); `ch08.md:164`; `logic/typing/README.md:8`.
- **Fix:** "In RustHornBelt, a type's ownership predicate takes a *clairvoyant* value, a function of the prophecy assignment, and the proof stays parametric in that assignment until a prophecy is resolved. Rattle's typing rules keep ownership free of last values altogether."

**C9-5. Severity: major.**
- **Location:** §9.9: "In my reading, the `π` here plays the same role as RustHorn's prophecy assignment… The difference is where it's allowed. Only observations (pure facts) may depend on `π`, never ownership, and an observation becomes usable only once the name is settled. That's a safety rule by construction…"
- **Problem:** (a) "Only observations may depend on `π`" is false. Rattle's *values* depend on `π` too: "A value is a function of the last values of ghost names, and a fact is an observation about them." Chapter 8 states this correctly ("last values appear only in the *values* the logic computes with and in observations about them"). (b) "An observation becomes usable only once the name is settled" has no support I could find. `tracks γ x` is `note γ e ∗ observed λ π. x ≡ note_value π e`, an observation that is held from the start, and `observed_both` joins such facts while the names are live.
- **Evidence:** `logic/typing/README.md:8`; `logic/ownership/src/Observations/Tracking.antt:30-34`; `docs/BY_HAND.md:311` (`observed_both`).
- **Fix:** "…The difference is where it's allowed: values and observations may depend on `π`, but ownership never does (`logic/typing/README.md`). Giving up a reference adds the observation that its last value is its current one."

**C9-6. Severity: minor.**
- **Location:** §9.2: "That holds for a language where accessing memory you don't own is a *fault*, not a silent read of whatever is there. … separation logic needs a semantics in which touching unowned memory is an error the proof has to rule out."
- **Problem:** This is fine as a statement about classic separation logic. But it sits directly before "Rattle's logic states the frame rule as a lemma", which invites the reading that Rattle's frame rule rests on a faulting semantics. §9.13 then quotes `logic/README.md` saying that heap overruns, use-after-free and double frees "needn't fault on the machine. Only the logic refuses them." In Rattle, ownership is tracked by the triple's machine-state assertions (`triples/src/Memory.antt`, "What a thread can own of the machine"), not by faults.
- **Fix:** Add after the frame-rule lemma: "Rattle gets the frame property differently: as §9.13 explains, MIR need not fault on a heap overrun, and the triple instead makes each access spend an owned resource."

**C9-7. Severity: minor.**
- **Location:** §9.8: "A function can declare several rows, and each call site picks the one it needs. `Mutex::lock`, for example, has rows for a mutex with no lock level, and a caller that requires a level can use another (`logic/README.md`, 'Termination and deadlock')."
- **Problem:** The source sentence is about the termination theorem, not row choice. That theorem needs every declared row to give a total row's precondition. `Mutex::lock` "doesn't have it, since it has rows for a mutex with no level; a caller that requires a level can [have it]." Used as an illustration of call sites picking rows, it misses the point and implies a guarantee the source denies.
- **Evidence:** `logic/README.md:142`.
- **Fix:** "Because the machine doesn't see which row was picked, the theorem that total calls return needs *every* row to give a total row's precondition. `Mutex::lock` has rows for a mutex with no level, so it doesn't get that theorem, though a caller that requires a level does (`logic/README.md`)."

**C9-8. Severity: minor.**
- **Location:** §9.3: "…the limits section of `logic/README.md` says plainly: 'Shares split only in halves.' The same file's `Changes` says that 'only the owner of a whole cell can change it'."
- **Problem:** `Changes` is in `logic/assertions/src/Shares.antt`, not `logic/README.md`. The quoted comment there begins with a capital "Only".
- **Evidence:** `logic/assertions/src/Shares.antt:24-27`.
- **Fix:** "`Shares.antt`'s `Changes` says 'Only the owner of a whole cell can change it'."

**C9-9. Severity: minor.**
- **Location:** §9.3: "Rattle uses shares, but with a deliberate restriction."
- **Problem:** This is unmarked interpretation. The README lists halves-only under *Limits* ("Types and the machine"), which reads as a limitation, not a design goal.
- **Fix:** "…but with a restriction that its README lists among its limits."

**C9-10. Severity: minor (misquote).**
- **Location:** §9.7: "And one, `fspec`, says 'this callee's crate declares this spec for it'."
- **Problem:** The source says "The callee's crate declares this spec for it." The text is in quotation marks but altered.
- **Evidence:** `logic/ownership/src/Formula.antt:66`.
- **Fix:** Quote exactly, or drop the quotation marks.

**C9-11. Severity: minor.**
- **Location:** §9.9: `fn bump(x: &mut u32) ensures { x.new ≡ x.old + 1 } { *x += 1; }`.
- **Problem:** Besides being invented (claims R13), this would not verify as written. `*x += 1` on a `u32` gives an overflow goal (`overflow_add-…`), and without a `requires` such as `x.old < 4294967295` that goal is false. A reader may take it for a verifiable contract.
- **Evidence:** `compiler/proving/derivation/README.md` ("An integer operator … has a goal, such as `overflow_add-sum`").
- **Fix:** Add `requires { x.old < 4294967295 }`, and mark it "(illustrative, not compiled)".

**C9-12. Severity: minor.**
- **Location:** §9.8: "In my reading, Chapter 1's partial-correctness escape clause comes down to that one flag."
- **Problem:** This oversimplifies. `MayRepeat` only allows a partial system to repeat forever. Totality also comes from the fold (`total_fold m`, a measure) and the claim's fairness assumptions. Chapter 1's other escape clause, running out of stack or tables, is separate: it is a machine abort that every contract allows (`logic/README.md:128-129`), and it has nothing to do with this flag.
- **Fix:** "…the part of Chapter 1's partial-correctness escape clause that allows looping forever comes down to that flag; resource exhaustion is a separate allowance."

**C9-13. Severity: minor.**
- **Location:** §9.9: "Ghost names. Rattle takes the approach `RELATED_WORK.md` credits to RefinedRust…"
- **Problem:** The credit is incomplete. `RELATED_WORK.md` also credits RustHornBelt for "observations of a reference's last value" (line 163), which Chapter 8 mentions. Without it, §9.9 frames Rattle as RefinedRust *versus* the prophecy line, when it borrows from both.
- **Fix:** Add "…and RustHornBelt for 'observations of a reference's last value'."

**C9-14. Severity: minor (unmarked elisions).**
- **Location:** §9.11, the `PlainCell.antt` block, and §9.12, the typing README quote.
- **Problem:** The `Cell` code block silently drops the `abbrev pub definition : ⦃D : Declarations⦄ → Concrete → Name → Definition` line between the comment and `definition c T = …`. The typing quote ends "So lifetimes end in any order." where the source continues ", and a context is a formula that a coroutine can store."
- **Evidence:** `library/core/specs/Cells/PlainCell.antt:20-30`; `logic/typing/README.md:9`.
- **Fix:** Restore the signature line, or mark both cuts with `…`.

### Verified, no finding (selected)
- `frame` lemma verbatim at `logic/sep/src/Triple.antt:101-105`. `Triple` record and `MayRepeat = ¬ (IsTotal c.fold)` at `logic/triples/src/Triple.antt:26-49`. `Run`/`Spec`/`changes` at `logic/specs/src/Spec.antt:44-70`. `Row`, `Definition`, the `Formula` header and constructors (`fboth feither`, `fsome₀`, `fwand`, `fspec`, `fhere`, the lifetime-logic constructors) in `Formula.antt`. `delayed` and `shared_as` (invariant of `delayed`) in `Stored/Meaning.antt`. `foreseen` in `Stored/World.antt`. Assertion `grows`/`seen`/`at`/`Objective` and the affine comment in `Assertion.antt`. `Table.objective`/`entry_objective` in `Ghost.antt`. The `Tracking.antt` header.
- Send/Sync: `IsMarked.owned` checks only `owned` for `Send` and `.lent` checks `lent` for `Sync` (`Setting.antt:51-53`). That supports the chapter's reading that `Cell<T>` can be `Send` (owned has no `fhere`) but not `Sync` (lent says `fhere`). Only `unsafe impl<T: Send> Send for Cell<T>` exists (`plain_cell.rt:24`), and I found no `Sync` impl. `sync_sends` and the "So here a `Sync` type is `Send` too" comment are as quoted.
- BY_HAND.md: the `clear` proof steps (`mut_open`, `mut_close`, `mut_drop`, `to_clause`, lines 263–287), the `element_mut` / `ε` / `"ends"` text (line 301), the `Held` definition (lines 352–380), the atomic example, and "What has no tool yet". The `main` script is about 15 steps.
- History: Burstall MI7 1972, Morris (general axiom of assignment, early 1980s), Bornat MPC 2000, O'Hearn–Pym BSL 1999, Ishtiaq–O'Hearn POPL 2001, ORY CSL 2001, Reynolds LICS 2002 and 2000, Yang–O'Hearn FoSSaCS 2002, CSL/Brookes CONCUR 2004 with the 2016 Gödel Prize, Boyland SAS 2003, BCOP POPL 2005, RGSep/CAP/Views, Iris POPL 2015/ICFP 2016/ESOP 2017/JFP 2018/IPM POPL 2017, RustBelt POPL 2018 (the thread-id reading of Send/Sync is confirmed from the paper's §4), RBMRM POPL 2020, Kaiser et al. ECOOP 2017, Appel–McAllester TOPLAS 2001, Ahmed 2004, AMRV POPL 2007, XCAP POPL 2006, and Nola PLDI 2025. Nola's title is "Later-Free Ghost State for Verifying Termination in Iris", which confirms the termination motivation. As far as I can tell all are correct.

### Overall verdict, Chapter 9
The quotations are accurate and the Iris/RustBelt/separation-logic history is sound. The chapter's problems are in its comparisons and interpretations, which are exactly where it claims to add value. Four of them are wrong or contradicted by the sources:
- It presents delayed sharing as a departure from RustBelt, although Rattle's own related-work file credits RustBelt with it.
- It explains Rattle's escape from step-indexing by universe stratification, although `Stored/Meaning.antt` says it is a least fixed point by finite depth that stops at borrows, and says that depth "isn't a step index".
- It describes RustHornBelt as keeping ownership independent of prophecies, which is backwards and contradicts Chapter 8.
- It says that only observations may depend on `π`, although Rattle's values do too.

One sentence also misstates the trusted base by calling the front end untrusted. These need fixing before publication. The remaining findings are small attribution and quoting slips.

---

## Counts

| Chapter | Critical | Major | Minor |
|---|---|---|---|
| 8 | 0 | 1 | 8 |
| 9 | 1 | 4 | 9 |

## Five most serious findings
1. **C9-1 (critical).** §9.11 calls the front end "untrusted". `THREAT_MODEL.md` lists it as trusted, and only the borrow checker and proof generator are untrusted.
2. **C9-3 (major).** §9.7 attributes Rattle's avoidance of step-indexing to universe levels. The repository says it is formulas stored as syntax, plus ownership as a least solution by finite depth that stops at borrows (`Stored/Meaning.antt`: "It isn't a step index").
3. **C9-2 (major).** §9.10 contrasts Rattle's delayed sharing with RustBelt, although `RELATED_WORK.md:102` credits RustBelt with "delayed sharing". §9.5 quotes that line, so the chapter contradicts itself.
4. **C9-4 / C9-5 (major).** §9.9 gets RustHornBelt backwards: its ownership predicate takes clairvoyant values. This contradicts ch08 §8.6. The same section also says only observations may depend on `π`, although Rattle's values do too (`logic/typing/README.md:8`).
5. **C8-1 (major).** §8.9 calls `omega`'s counterexample in the experiment's captured goal output "real" and "checked". The primer guarantees checked values only for `grind`/`grind_qf`, and the file itself continues "These values may be no real counterexample".

## Resolution (Chapter 8)

I checked each finding against the cited sources and applied all nine to `chapters/ch08.md`. The claims file was updated to match.

- **C8-1 (major): fixed.** I confirmed `primer-tactics.md` (the omega section says "the values may be no real counterexample"; the "which the call has checked" wording is for `grind`/`grind_qf`) and the experiment's captured goal output. §8.9 now limits the checked-counterexample guarantee to `grind`/`grind_qf`, quotes omega's caveat from the primer, and restores the file's own "These values may be no real counterexample: …" after the quoted line. The words "real" and "checked" for omega's values are gone. Claims item 25 is corrected.
- **C8-2: fixed.** The wp `while` row now says it is the `wlp` rule and that `wp` also needs a decreasing variant (Chapter 10).
- **C8-3: fixed.** The trusted-base list now adds the standard library's contracts, the machine model, the driver and the build, "among others", citing `docs/THREAT_MODEL.md`.
- **C8-4: fixed.** Added the interior-mutability exception (`Cell`, atomics, locks).
- **C8-5: fixed.** Now reads "Today Rattle always needs a twin", quoting the exprc README's "cannot yet call Rattle functions directly."
- **C8-6: fixed.** VST proofs are "written in Coq"; RefinedC and RefinedRust "generate theirs inside Coq."
- **C8-7: fixed.** Now "DEC's (later Compaq's) Systems Research Center."
- **C8-8: fixed.** Quote now begins "[E]diting other statements…". I also rechecked the chapter's other truncated quotes. The rest are sentence prefixes, or carry an explicit ellipsis.
- **C8-9: fixed.** Added that in any function, a loop under a lock with a level needs a measure.
- **Stanford Pascal Verifier / Nelson–Oppen (noted under "Verified"): tightened.** §8.3 no longer links the two. It names King's thesis as an early verifier with its own prover, and says separately that Nelson–Oppen combination is "commonly described as an ancestor" of SMT solvers.

---

## Resolution (Chapter 9)

All 14 findings were checked against the cited evidence and applied in `chapters/ch09.md`. `ch09.claims.md` has an addendum listing the changes.

- **C9-1 (critical): applied.** §9.11 now says that the guard-stays-on-thread guarantee rests on the front end's type checker, which is trusted but not proved. It quotes `docs/THREAT_MODEL.md` (front end trusted; only the borrow checker and proof generator untrusted). The summary bullet is updated to match.
- **C9-2: applied.** §9.10 credits RustBelt with delayed sharing (consistent with §9.5 and `RELATED_WORK.md:102`), and says Rattle's change is making the postponement uniform, one level deep. The claim about RustBelt's model internals is marked unverified.
- **C9-3: applied.** The universe-levels interpretation is removed. §9.7 now quotes `Stored/Meaning.antt`: ownership as "the least solution of every crate's definitions", the `to_depth`/`holds` definitions, and "It isn't a step index, since running a program doesn't spend it". It explains that the least solution needs monotone definitions, which is why wands and `∀` are false outside borrows and invariants (`mean_by`'s `in_full`, `Formula.antt`). Universe levels are kept only as a separate, smaller restriction. The README limits are listed with their own reasons.
- **C9-4: applied.** RustHornBelt's ownership predicate takes clairvoyant values. §9.9 now says so, consistent with ch08 §8.6.
- **C9-5: applied.** The text now says that values and observations may depend on `π` and ownership never does, quoting `logic/typing/README.md`. The unsupported "settled name" claim is dropped.
- **C9-6: applied.** §9.2 notes that Rattle's frame property comes from the triple spending owned resources, not from MIR faulting.
- **C9-7: applied.** The `Mutex::lock` example is reframed around the termination theorem needing every row to give a total precondition.
- **C9-8 and C9-9: applied.** `Changes` is attributed to `Shares.antt` and quoted exactly. The halves-only restriction is described as a listed limit, not a deliberate restriction.
- **C9-10: applied.** The `fspec` comment is quoted exactly.
- **C9-11: applied.** `bump` has `requires { x.old < 4294967295 }` and is marked illustrative.
- **C9-12: applied.** The `MayRepeat` sentence is narrowed to looping forever. The text notes the measure, and that resource exhaustion is a separate allowance.
- **C9-13: applied.** The text now also credits RustHornBelt for "observations of a reference's last value".
- **C9-14: applied.** The `PlainCell` signature line is restored, and the typing README quote is completed.
