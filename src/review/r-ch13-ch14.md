# Adversarial review: Chapters 13 and 14

Reviewer's method: I read both chapters and their claims files. I checked every quotation from `antt/docs/overview.md`, `antt/README.md`, `what-accepted-says.md`, `core-checker.md`, `kernel/proved.md`, `kernel/theory.md`, `kernel/hits.md`, the primers, `lib/`, the prelude, `rattle/docs/THREAT_MODEL*.md` and `rattle/bootstrap/recheck/README.md` against Rattle's repository (github.com/anthropics/rattle), and checked the overview-derived quotes mechanically (whitespace and `**` normalized). I re-ran the §13.10 greps myself and ran a scripted scan for higher inductive types (tested on `antt/lib`, where it finds the known ones, including `≡`-form path constructors such as `SetTrunc.spoke`). I checked one citation on the web (Gratzer et al.).

**What checks out character for character.** The 591 headline sentence. The whole wrong-yes table (31/8/0; 84/21/"1, as terms that differ and convert"; 167/65/"2 in audits, 1 in everyday use"; 148/78/"1 in an audit"; 161/82/0). The breakdown 4/1/5/21. "17, 25, 200 and 349" (the sum is 591). 17,238, 8,233 and 410,123, dated 2026-12-16. The planted-fault figures 1,553/1,537 and 7,081/4,710, and 112/41/25. The estimates "150 to 200 … 60 to 600". The "Against" paragraph (identical to `overview.md:89`). The old-kernel sentence. Lean's "8", "25 other checkers, 14 through Mathlib, two with proofs", Agda's "21", Verus's "at least 97". Both kernels "**only days old**". The bold verdict-of-record sentence. The `proved.md` theorem bullets and its "What is not" quotes. The 35 min / 16 cores / 33 GB / 41 GB figures. `Claim {0, 0}`. "That doesn't cover stages 2 to 5". The `fun_ext`, `ua`, `Ring`, `∥◌∥₁`, `Bag`, `Lem`/`Ac` code blocks. The `Payloads.antt` header. The `Guarantee.antt` `refl` claim. The Gratzer et al. citation: MSCS 35, e38, 2025, DOI 10.1017/S0960129525100327 ([Cambridge](https://www.cambridge.org/core/journals/mathematical-structures-in-computer-science/article/controlling-unfolding-in-type-theory/A2865261D18E29153AB7B0F2E89BA8C8), [arXiv 2210.05420](https://arxiv.org/abs/2210.05420v2)).

---

## Chapter 13: Dependent types and the cubical turn

### Findings

**13-1. major. §13.6, "Cavallo and Harper's HIT schema has a canonicity theorem for exactly the grammar AnTT adopts (§13.7)."**
- *Problem:* Overclaim. AnTT adopts CH's *closed boundary grammar*, but it explicitly does **not** impose CH's validity condition, and CH's canonicity result depends on that condition. So CH's theorem does not cover AnTT's schema as adopted. The overview's "Against" paragraph also puts the canonicity of the V and composite-type rules, and "the combination of the parts", outside every published theorem. (`hits.md` does say that "the closed grammar is what CH's canonicity theorem is proved for". That supports the grammar, not the whole schema.)
- *Evidence:* `antt/docs/kernel/hits.md:7` ("their *empty or valid* condition, Def. 3.2(d), is not imposed"); `hits.md:34` ("there being no validity requirement on composition tubes … CH's Thm 5.6(2) would exclude the last under validity"); `antt/docs/overview.md:89`; `antt/docs/soundness-ledger.md:45`.
- *Fix:* "…Cavallo and Harper's HIT schema, whose closed boundary grammar is the one their canonicity theorem is proved for (AnTT drops their validity condition on compositions, so the theorem does not cover AnTT's schema as a whole)…"

**13-2. minor. §13.9, "A closed term that rests on `lem` or `ac` may not compute to a value.' Canonicity is given back the moment you assume one."**
- *Problem:* "Given back" reads as "restored". The intended meaning is the opposite: canonicity is *given up*.
- *Evidence:* `antt/crates/antt-elab/prelude/Axiom.antt:11-12`.
- *Fix:* "Canonicity is lost the moment you assume one."

**13-3. minor. §13.9, the quotation from `THREAT_MODEL_DETAILS.md` on consistency with LEM and AC.**
- *Problem:* The quote stops before the bullet's last sentence: "An unpublished proof in another model covers an earlier version of its rules, at two universe levels." Without it, the text and the §13.11 summary ("'expected,' not proved") omit partial evidence that the source itself gives.
- *Evidence:* `rattle/docs/THREAT_MODEL_DETAILS.md:86`.
- *Fix:* Add the sentence, or add "(the threat model mentions an unpublished proof, in another model, for an earlier version of the rules at two universe levels)".

**13-4. minor. §13.9, controlled unfolding: "each definition that can unfold gets a *proposition symbol* in the language of faces, and its body is visible only under the hypothesis that the symbol holds".**
- *Problem:* Imprecise. In `theory.md`, symbols come from *symbol declarations* (Δ7, which can be ordered by C10), and a *sealed constant* (Δ6) is guarded by ψ, a **conjunction** of symbols. It is not one symbol per definition. Its body is available as `[ψ] ⊢ out_s(f) = a`. (The claims file, R9, already flags this as the writer's reading.)
- *Evidence:* `antt/docs/kernel/theory.md:97-98` (C9, C10) and `:266-267` (Δ6, Δ7).
- *Fix:* "…a sealed definition's body is guarded by a conjunction of *proposition symbols*, constants of the face logic declared for the purpose, and is visible only under the hypothesis that they hold…"

**13-5. minor. §13.6, "gave the interval only `0`, `1` and variables … but allowed *diagonals* `i = j`, and compensated with a stronger composition".**
- *Problem:* Loose. What Cartesian theories need in exchange for dropping connections and reversal is Kan operations (`coe`, `hcom`) **from any dimension r to any s**, including variables, rather than only 0→1. The diagonal `i = j` is a cofibration (a face), which CCHM's face lattice lacks. "Stronger composition" also leaves coercion out. Also, "from Carnegie Mellon" is a simplification: ABCFHL includes Coquand (Gothenburg), Brunerie and Licata.
- *Evidence:* `antt/docs/kernel/cubical.md:7` ("Dimension terms `r ::= 0 | 1 | i`; no connections or reversal"); `primer-cubes.md:12`; general literature (AFH CSL 2018; ABCFHL MSCS 2021).
- *Fix:* "…allowed diagonal faces `i = j`, and compensated by requiring coercion and composition between any two dimensions `r` and `s`, not just from 0 to 1 (Angiuli, Favonia and Harper, CSL 2018). The line was developed mostly at Carnegie Mellon, with Coquand, Brunerie and Licata on the reference paper."

**13-6. minor. §13.10, the grep table.**
- *Problem:* The headline numbers reproduce: 0 `𝕀`, 0 `hcom`, 1 `coe`, `ua` in 2 logic files, `fun_ext` in 5+16 = 21 files, `∥…∥₁` in 4+39 = 43, `∥…∥₂` in 0/2, 0 `Prim.Axiom`, and 3,420 / 2,021 files. Two rows don't reproduce exactly. With `grep -rl`: `≡` in 2,097 / 1,304 files (the chapter says 2,096 / 1,302); `λ i.`/`λ i j.` (`grep -rlE 'λ i( j)?\.' --include='*.antt'`) in 372 / 570 (the chapter says 352 / 541). The method also matters. `grep -r` skips symlinked files (many library `.rt` files are links into `library/third_party/`), but the 3,420 file count includes them. With `grep -R`, `∥₁` in `logic/` is 43 on its own and `≡` in `library/` is 2,275. Snapshot: `git log` shows 3237c1496, 2026-12-17.
- *Evidence:* My runs, reproduced in this review's method note.
- *Fix:* State the command and that symlinks were not followed, or give approximate figures ("about 2,100", "about 370"). The qualitative conclusions stand.

**13-7. minor. §13.10, "`∥ claim.always (calls_in trace) ∥₁` … : "there merely exists a reason this holds," without exposing which."**
- *Problem:* The phrase is in quotation marks but is the writer's gloss (claims file R4), not text from the file. A reader will take it for a quote.
- *Evidence:* `rattle/logic/guarantees/src/Guarantee.antt:122,125` and `Limit.antt:48-54` contain no such words.
- *Fix:* Remove the quotation marks, or write "read as: there merely exists a reason this holds".

**13-8. minor. §13.9, "In Lean, by contrast, `Prop` is impredicative and any two proofs of a proposition are equal by computation."**
- *Problem:* Lean's proof irrelevance is a *definitional* rule of conversion, not computation (nothing reduces).
- *Fix:* "…are definitionally equal (definitional proof irrelevance)."

**13-9. minor. §13.5, "Kapulkin, Lumsdaine and Voevodsky's simplicial-set model shows it consistent."**
- *Problem:* Missing caveat. This is relative consistency, in classical set theory with inaccessible cardinals (or universes). That matters in a chapter that then makes much of constructivity (BCH, "constructive, so univalence might have computational content").
- *Fix:* "…shows it consistent relative to classical set theory (ZFC with inaccessible cardinals), though not constructively."

**13-10. minor. §13.2, "Automath project (from 1967) was the first system to check mathematics written as typed terms".**
- *Problem:* The claims file (H2) already suggests softening. "First" is defensible, but the chapter offers no source.
- *Fix:* "one of the first systems, and the most influential early one, …"

### Points I checked and found correct (ch13)

- **No HIT declarations in `rattle/library` or `rattle/logic` (R2).** Confirmed. My scanner parses `data` blocks and flags any constructor whose final codomain contains `≡` or whose type mentions `𝕀`. It finds 0 in both trees (627 `data` declarations). On `antt/lib` it finds `Circle.loop`, the torus, `Quot.eq/spoke`, and `SetTrunc.spoke` in `≡` form. I also scanned `rattle/compiler` and `rattle/tests`: one false positive, a record field. No `std.Circle` or `std.HubSpoke` imports.
- `std.Quot` has the four constructors `mk`/`eq`/`hub`/`spoke` (`lib/src/Quot/Defs.antt`), and its header text matches (`lib/src/Quot.antt:9-12,27`). `ℚ = Quot Same` (`lib/native/src/Rat/Defs.antt:18`). The float semantics use `lift` (`logic/floats/src/Value.antt:56`, `Rounds.antt:35`).
- The `coe` occurrence is `library/core/specs/Lemmas/Unsafe/Memory/Rooms.antt:67`. `ua` is in `SameName.antt:29-30` and `Payloads.antt`. `∥₂` is in `sep/src/Proofs/Model.antt` and `Units.antt`. `Map K V = List (K × V)` is at `Hashed.antt:21`, and `InAnyOrder` uses `Permᴰ` (`Hashed/Visiting.antt:49-52`).
- **H31, Cubical Agda's `transportRefl`.** Correct: CCHM and Cubical Agda lack regularity, and `transportRefl` is a path. AnTT's own `lib/src/Univalence.antt:5-10` says `ua-β` is "the PATH redtt and cubical Agda state … not a judgmental equality". That also supports R11.
- **CCHM description** (reversal, connections, De Morgan interval, Glue, Huber's canonicity, CHM LICS 2018, Cubical Agda ICFP 2019): correct.
- **The other citations:** BCH (TYPES 2013 / LIPIcs 2014), Hofmann–Streicher, Awodey–Warren 2009, CoC 1988, Miller 1991, Gilbert et al. POPL 2019, Riehl–Shulman 2017, Sterling–Angiuli LICS 2021. All are consistent with my knowledge and with `antt/docs/sources.md`.
- **Other repository quotes:** "never guesses" (`primer.md:418`), "shut to everything" (`primer.md:903`), "A tactic is a name that `Prim` exports…" (`primer-tactics.md:5`), "Every type has coercion and homogeneous composition" (`theory.md:20`), and the GUIDE `axioms = [...]` line (`GUIDE.md:190-193`). All verbatim.

### Verdict (ch13)

This is a careful, mostly accurate chapter. Its repository claims are well sourced, and its key empirical claim, that Rattle uses no HITs and only background cubical features, survives an independent re-grep and a stronger scripted scan. The one real overclaim is in the "why Cartesian" interpretation: it says Cavallo–Harper canonicity covers "exactly" AnTT's grammar, when AnTT drops CH's validity condition and the overview says no published theorem covers the whole. The rest are small: one inverted idiom ("given back"), a gloss in quotation marks, imprecise accounts of controlled unfolding and of the Cartesian Kan operations, and grep counts that aren't exactly reproducible without the command. There are no fabricated quotes or citations.

**Counts (ch13):** critical 0, major 1, minor 9.

---

## Chapter 14: Who checks the checker

### Findings

**14-1. major. §14.11, recipe "For a Rattle program", steps 6 and 7: "Check the exit status. 'It says nothing unless the exit status is 0, so check that. A compiler that always fails or never ends meets it.'" and "The recheck README lists among what a claim leaves out: 'An output that overflows at once counts as compiled.'"**
- *Problem:* Misapplied source. Both sentences come from the recheck README's section "**What a compiler's claim leaves out**". They describe the claim of the *verified compiler* (`build/verified`): its own exit status when it compiles, and its *output* (a compiled program) that overflows at once. They are not about `recheck.sh`'s exit status or about a user's program. As written, step 6 tells the reader that "a compiler that always fails … meets it" is a property of rechecking their program, which makes no sense there. The point the chapter wants for step 7 (a program that overflows its stack at once satisfies any contract) is real, but its source is `THREAT_MODEL.md`.
- *Evidence:* `rattle/bootstrap/recheck/README.md:50-53`; `rattle/docs/THREAT_MODEL.md:15` ("a program that overflows its stack immediately satisfies any contract, so you still need to run it").
- *Fix:* Step 6: "Check `recheck.sh`'s exit status. If you rely on the verified compiler itself, note that its claim 'says nothing unless the exit status is 0… A compiler that always fails or never ends meets it' (`bootstrap/recheck/README.md`, 'What a compiler's claim leaves out')." Step 7: "Run the program. 'A program that overflows its stack immediately satisfies any contract, so you still need to run it to know that it makes progress' (`THREAT_MODEL.md`)."

**14-2. minor. §14.8, "All are listed as mended." Also §14.13 "Of 591 wrong yeses … none of the false statements was met by users."**
- *Problem:* "All are listed as mended" refers to the four main-kernel cases, and that is correct (`overview.md:62`: "four of them proofs of ⊥; all are mended"). But it follows directly after the breakdown of all 31, so a reader can take it to cover all 31. The prose never says that **8 of the 31 false-statement rows are still open**, two of them whole classes ("**8** (above); two of them are classes, and a stale yes is left of one"). That is the most decision-relevant fact in the row.
- *Evidence:* `antt/docs/overview.md:79` (open column), `:62`.
- *Fix:* "The four main-kernel cases are all listed as mended. Of the 31 false statements, though, 8 are still open, and two of those are whole classes of text (§14.12)." Add the open count to the §14.13 bullet.

**14-3. minor. §14.4, trusted-base table and "The trusted base for 'this text has been proved' is about *sixteen times* that for 'this term has been typed.'"**
- *Problem:* (a) "17,238 + 8,233" is labelled "the main kernel (with the code that hands it terms)". But 8,233 is only `wire`. The overview's row also lists `door`, `session/kernel.rs`, the `antt-terms` tables, seven unchecked built-in definitions, the arena crate, rustc and the allocator, none of them counted in those figures. (b) The base for "this text has been proved" is elaborator **plus** kernel (plus the cache unless `--no-cache`), not the elaborator alone. The ratio sentence compares the elaborator with the kernel and labels that as text-proved versus term-typed.
- *Evidence:* `antt/docs/overview.md:49,53`.
- *Fix:* Label the row "the main kernel and `wire` (other trusted code in that row is not counted)". Change the sentence to "The elaborator alone, which decides what a text means, is about sixteen times the size of the kernel and wire together."

**14-4. minor. §14.6, "What exactly is proved" / "rests on".**
- *Problem:* Two omissions that make the proved kernel look more fully verified than it is. (a) Its memory store (`raw.rs`, `pool.rs`, `life.rs`, the crate `antt-proved-wide`, `num-bigint`) is trusted against hand-written Lean specifications (`Refine/Store/Raw.lean`, `Refine/Std.lean`) rather than translated. It contains `unsafe` code that is checked only by Miri, and not over a heap that grows. The chapter's Aeneas description ("translates safe Rust … avoid modeling memory explicitly") implies that the whole kernel is translated. (b) "What is not" also lists "**A live session**, or the build that rechecks: the theorem is of a whole recheck". This matters because `tools/cfg/recheck.toml` sounds as if it should be covered and isn't.
- *Evidence:* `antt/docs/kernel/proved.md:21,27`; `overview.md:52,64` ("Its `unsafe` code passes Miri (not over a heap that grows)").
- *Fix:* Add to the "rests on" paragraph: "its store and big-number code, which contain `unsafe` Rust and are trusted against hand-written Lean specifications (Miri-tested, not over a growing heap)". Add a bullet: "**A live session or the recheck build** (`tools/cfg/recheck.toml`): only a whole `antt-core` recheck is covered."

**14-5. minor. §14.3, "So the kernel needs no termination checker … Moving those checks out of the kernel and into a grammar makes the trusted part smaller."**
- *Problem:* Half the picture. The overview's next sentence says that in the main kernel "the check of signatures and the derivation of eliminators are trusted code". `I3` says a release build "trusts" the derivation. The positivity grammar check and the eliminator derivation are still trusted kernel code. They are simpler, not gone. Also, the invariants quoted (`I3`, `I5`) come from `soundness-ledger.md`, which is "**of the old kernel**". The chapter only says so four sections later.
- *Evidence:* `antt/docs/overview.md:55`; `antt/docs/soundness-ledger.md:3,10,12`.
- *Fix:* Add: "The grammar check and the derivation of eliminators remain trusted code in the main kernel, but they are simpler than a termination checker." Mark the `I3`/`I5` citation "(stated for the old kernel)".

**14-6. minor. §14.5, "Two of them were 'also accepted by nanoda.' In one case, 'a week-old nanoda passed it, by a bug of its own' … Two checkers written from the same specification can share a misreading of it."**
- *Problem:* (a) "also accepted by nanoda" is the record's wording for one fix (#14807). The overview's wording for the pair is "two also passed a build of the outside checker nanoda". (b) The conclusion doesn't follow from the evidence quoted. "By a bug of its own" is the opposite of a shared misreading. The point that independence can fail is fine. The "shared misreading" mechanism isn't shown by these cases.
- *Evidence:* `antt/docs/overview.md:113`; `antt/docs/soundness-record.md:821,824`.
- *Fix:* "Two of them 'also passed a build of the outside checker nanoda' — one because 'a week-old nanoda passed it, by a bug of its own.' A second checker catches only what it doesn't also get wrong, whether through a shared misreading or a bug of its own."

**14-7. minor. §14.5, `lean4checker` grouped with the independent re-checkers.**
- *Problem:* `lean4checker` (Lean FRO) replays `.olean` declarations through **Lean's own kernel**, so it is not independent of the kernel. The text doesn't call it independent, but it sits in the "Independent re-checkers" paragraph next to nanoda and Lean4Lean. The claims file (item 15) knows this.
- *Fix:* "There's also `lean4checker`, which replays compiled `.olean` files through Lean's own kernel rather than trusting them. That guards against tampered files, not against kernel bugs."

**14-8. minor. §14.9, "AnTT ('its kernel, elaborator and cache')".**
- *Problem:* The quotation isn't verbatim. The source says "We trust AnTT's kernel, elaborator and cache, along with our interface to them". The chapter also drops "our interface to them".
- *Evidence:* `rattle/docs/THREAT_MODEL.md:21`.
- *Fix:* "AnTT ('AnTT's kernel, elaborator and cache, along with our interface to them')".

**14-9. minor. §14.8, "The nets have measured holes. '… of 7,081 planted in the main one, before it had its compiler, 4,710.'"**
- *Problem:* The quote stops before "most of the rest are argued to be harmless". That leaves the impression that about a third of planted kernel faults go undetected in a harmful way. In this case the omission cuts against AnTT.
- *Evidence:* `antt/docs/overview.md:62`.
- *Fix:* Append "; most of the rest are argued to be harmless."

**14-10. minor. §14.3, "[Automath] was a direct ancestor of the Curry–Howard view".**
- *Problem:* De Bruijn arrived at propositions-as-types independently of, and at the same time as, Howard (1967 vs. the 1969 manuscript). The standard term is "Curry–Howard–de Bruijn". "Ancestor" misstates the relationship.
- *Fix:* "de Bruijn arrived at the propositions-as-types view independently (it is sometimes called the Curry–Howard–de Bruijn correspondence)".

**14-11. minor. §14.6, "There's a build configuration that turns most of them off".**
- *Problem:* `judge.md` says the plain-way build "turns off each that names a plain way… the others stay on". Nothing says "most".
- *Evidence:* `antt/docs/kernel/judge.md:19`.
- *Fix:* "…a build configuration (`tools/cfg/plain-way.toml`) that turns off each device that has a plain alternative…"

### Points I checked and found correct (ch14)

- **Every overview figure** listed in the method note, and the F/S/N/Q kinds (`soundness-record.md:13`). The §6 read dates 2026-11-24 and 11-25 (`soundness-record.md:804,817`). The overview says Lean's eight came in "August and September" releases, and the record says fixed "Jul–Sep". The chapter quotes the overview, which is fine.
- **The proved-kernel theorem.** The chapter's quoted bullets and the "looser/stricter rules", "axioms", "says nothing of sealing, nor of `antt-judge`", "a no", and "driver"/`census.rs` items all match `proved.md:8-23`. "Consistency for axiom-free accepted sets under its own rules, via a model" is a fair summary (it also needs "lacks no body"). Independence: the quotes from `overview.md:64` and `core-checker.md:63` are verbatim.
- **The `antt-core` quotes** (`core-checker.md:6,52-57`), the cache quotes (`what-accepted-says.md:13-14,17`), and "act as another sort of cache" (README:79).
- **The threat model**: the adversary, out of scope, `checked=take` → "Make any claim pass" (DETAILS:219), and "Contracts that mislead" (DETAILS:112, 115, 191, 193 — the last two are in the "These are rarer" sub-list of the same section). Also the frugal `Guarantee.antt` and the `elim result [ Some it ↦ … ]` clause (`tests/library/values/converting/src/lib.rt:34`).
- **History.** Stanford LCF 1972 and stored proofs, then Edinburgh LCF and the abstract `thm` type: this is the standard account (Gordon, "From LCF to HOL"). The LNCS 78 book (1979), ML as LCF's metalanguage, HOL Light's ten primitive rules, Jutting (1977/79), Pollack 1998 in *Twenty-Five Years of Constructive Type Theory*, Wiedijk ENTCS 2012, Milawa/Jitawa (ITP 2011, ITP 2014), the Candle authors (ITP 2022), MetaCoq POPL 2020 and its SN axiom, the Gödel framing, Lean4Lean (arXiv 2403.14064), nanoda by Chris Bailey (ammkrn) in Rust, and Aeneas (ICFP 2022). All consistent with my knowledge. I did not web-verify these.

### Verdict (ch14)

The chapter is strong and careful with sources. Every overview number and date is transcribed exactly, the "Against" paragraph is verbatim, and the account of the proved kernel's theorem is accurate and properly narrow. It doesn't upgrade "tested" to "proved". The one substantive error is in the practical recipe: two caveats about the verified *compiler's* claim are presented as steps for rechecking a user's *program*. Beyond that, the chapter leaves out a few caveats that make AnTT look a bit more verified than the docs allow (the 8 open false-statement rows, the trusted `unsafe` store under the proved kernel, the grammar check and eliminator derivation still in trusted code). It also leaves out one that makes it look worse ("argued to be harmless"). There are small quote and phrasing slips (nanoda, "its kernel…", "ancestor"), and the sixteen-times ratio is mislabelled. No fabricated quotes or citations found.

**Counts (ch14):** critical 0, major 1, minor 10.

---

## The five most serious findings

1. **14-1 (major):** The recipe for a Rattle program presents the verified compiler's caveats ("A compiler that always fails or never ends meets it", "An output that overflows at once counts as compiled") as steps for rechecking a program. Source: `bootstrap/recheck/README.md:50-53`. The program-level point belongs to `THREAT_MODEL.md:15`.
2. **13-1 (major):** The claim that CH canonicity covers "exactly the grammar AnTT adopts" is false. AnTT drops CH's validity condition (`hits.md:7,34`), and the overview says no published theorem covers the whole.
3. **14-2 (minor, but decision-relevant):** The prose never says that 8 of the 31 false-statement rows are still open (two are classes), and "All are listed as mended" can be read as covering all 31.
4. **14-4 (minor):** The proved kernel's `unsafe` store and big-number code are trusted against hand-written Lean specs and only Miri-tested. The theorem also doesn't cover the recheck build or a live session. Both are omitted.
5. **14-3 (minor):** The trusted-base line counts understate the kernel row (8,233 is `wire` only), and the "sixteen times" ratio mislabels elaborator versus kernel as "text proved" versus "term typed".

---

## Resolution (Chapter 14)

I checked each finding against the cited lines before editing `chapters/ch14.md`.

- **14-1 (major): applied.** Step 6 now says to check `recheck.sh`'s exit status. It presents the "says nothing unless the exit status is 0 … always fails or never ends" and "An output that overflows at once counts as compiled" sentences explicitly as caveats on the *verified compiler's own* claim (`bootstrap/recheck/README.md`, "What a compiler's claim leaves out"). Step 7 now quotes `THREAT_MODEL.md:15` for the program-level point.
- **14-2: applied.** §14.8 now limits "listed as mended" to the four main-kernel cases and states that 8 of the 31 false statements are still open, two of them classes (quoting `overview.md`'s open column). I added the same to the §14.13 bullet.
- **14-3: applied.** The table row is now labelled "the main kernel and `wire`", with a note on the trusted code it doesn't count. The sentence now reads "The elaborator alone … is about sixteen times the size of the kernel and `wire` together", and it adds that the text-proved base is elaborator plus kernel (plus the cache). I made the summary bullet match.
- **14-4: applied.** I added the store and big-number code (`raw.rs`, `pool.rs`, `life.rs`, `antt-proved-wide`, `num-bigint`), which is trusted against hand-written Lean specs, contains `unsafe` code, is Miri-tested but not over a growing heap, and "has had little attack". I added a "What is not" bullet for a live session or the `tools/cfg/recheck.toml` build. The Aeneas sentence now says "translate its rules (not all of it is translated)".
- **14-5: applied.** §14.3 now quotes `overview.md:55` that signature checking and eliminator derivation are still trusted code in the main kernel ("simpler, not empty"). The I3/I5 citation is marked "stated for the old kernel".
- **14-6: applied.** The text now uses the overview's wording ("two also passed a build of the outside checker nanoda"), and the conclusion now covers both a shared misreading and a bug of its own.
- **14-7: applied.** `lean4checker` is now described as replaying through Lean's own kernel, which guards against tampered files, not kernel bugs, and as not independent.
- **14-8: applied.** I replaced the paraphrase with the verbatim quotation, including "along with our interface to them".
- **14-9: applied.** I appended "most of the rest are argued to be harmless."
- **14-10: applied.** Automath is now described as reaching propositions-as-types independently and at about the same time as Howard ("Curry–Howard–de Bruijn").
- **14-11: applied.** The text now names `tools/cfg/plain-way.toml` and says it "turns off each device that has a plain alternative, while the others stay on".

**My self-flagged doubts, rechecked:**
1. **`Some LIMIT` in `elim result [ … ]`.** The reviewer confirmed the clause form (`converting/src/lib.rt:34`). The variable-binding rule is the threat model's own (DETAILS:112). Applying it to that form is still my uncompiled extrapolation, and the claims file keeps it at medium-high.
2. **Month labels for "17, 25, 200 and 349".** The chapter quotes the figures without labelling months and doesn't attach an as-of date to the 591 figure beyond "the copy I read". No change needed.
3. **The proved kernel being "unlikely to fool".** I weakened this. The chapter now says the proved kernel lacks the main kernel's particular devices but has its own partial evaluator (`lower.rs`), so an exploit needs a matching fault in both.

**Length:** the added caveats bring the prose to about 7,000 words (excluding tables, code and the reading list), above BRIEF's 6,500. I kept them because they're accuracy fixes. Cuts elsewhere can be made if needed.

## Resolution (Chapter 13)

I checked each finding against the repository before acting.

- **13-1 (major), CH canonicity overclaim: applied.** I confirmed `hits.md:7,34` and `overview.md:89`. §13.6 now says CH's canonicity theorem is proved for the closed boundary grammar, that AnTT drops their validity condition, and that the overview puts "the combination of the parts" outside every published theorem. §13.7's "Which HITs" paragraph gets the same caveat, quoting `hits.md` on Thm 5.6(2).
- **13-2, "given back": applied.** It now reads "Canonicity is lost the moment you assume one."
- **13-3, truncated threat-model quote: applied.** I restored the bullet's last sentence (the unpublished proof in another model, earlier rules, two universe levels) and added a parenthetical to the §13.11 summary.
- **13-4, controlled unfolding: applied.** I confirmed `theory.md` rows Δ6/Δ7/C9/C10. The text now says a sealed definition is guarded by a conjunction of declared proposition symbols (which may be ordered), with `[ψ] ⊢ out_s(f) = a`.
- **13-5, Cartesian Kan operations: applied.** The text now names diagonal faces and coercion/composition between any two dimensions r and s, says the line was developed "mostly at Carnegie Mellon", and names Coquand, Brunerie and Licata.
- **13-6, grep counts: applied.** I re-ran everything at commit 3237c1496 and now state the exact command (`grep -rlE PATTERN DIR --include='*.antt' --include='*.rt'`). The text notes that `-r` does not follow symlinks (253 of the 3,420 library files are links) and gives the `-R` counts in parentheses. Corrected rows: `λ i( j)?\.` is now 372/570 (`-R` 375/579); the old 352/541 came from a narrower regex that needed a space after the dot. My `≡` counts reproduce as 2,096/1,302 with this command (`-R` 2,274/1,327). I did not reproduce your 2,097/1,304, probably because of different include patterns, and the chapter now cites your figures and says to treat the large counts as approximate. `∥₁` in logic: 39 (`-R` 43). "About twenty" became "21".
- **13-7, gloss in quotation marks: applied.** The quotation marks are gone, and the sentence is introduced as "My reading:".
- **13-8, Lean proof irrelevance: applied.** It now says "definitionally equal (definitional proof irrelevance), a rule of conversion rather than of computation."
- **13-9, KLV relative consistency: applied.** Added "relative to classical set theory (ZFC with inaccessible cardinals), though not constructively."
- **13-10, Automath "first": applied.** It now reads "one of the first systems, and the most influential early one".
