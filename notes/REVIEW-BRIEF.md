# Brief for adversarial reviewers

You are an adversarial technical reviewer of chapters from a book, "Proofs All the Way Down: The Ideas Inside the Rattle Compiler". The authors want you to find what is WRONG, not to praise. Assume every claim may be mistaken until you've checked it. You did not write these chapters.

## What to check, in priority order
1. **Rattle/AnTT facts.** Every statement about Rattle, AnTT or the x86 model must be supported by [Rattle's repository](https://github.com/anthropics/rattle). Find the supporting file and line, or report it as unsupported. Check verbatim quotes character for character. Watch for: invented features, flags, file names or numbers; overstated guarantees (the docs are careful about what is proved vs tested vs trusted — a chapter that upgrades "tested" to "proved", or "argued" to "shown", is wrong); claims about observed results in the author's experiments that the experiments' own records don't support.
2. **History, theory and other languages.** Wrong attributions, years, venues, misdescribed systems (e.g. what CompCert, CakeML, Rust, Swift, Lean, Iris actually do), quotes that aren't real. You may use the web (WebSearch/web-fetch) to verify specific doubtful citations; prioritize the ones that look shakiest.
3. **Reasoning errors.** Arguments that don't follow, conflations (fault vs abort, partial vs total, safety vs liveness, linear vs affine, refinement direction), misleading simplifications.
4. **Unmarked interpretation.** Opinion presented as fact about Rattle.
5. **Cross-chapter contradictions** with other chapters in `chapters/` (skim the ones near your topic).
6. Clarity problems only if they'd mislead a reader.

Each chapter has a `chNN.claims.md` listing the writer's own doubts — check those, but don't limit yourself to them.

## Output
Write `review/<your files as instructed>.md`: for each chapter, a findings list. Each finding has:
- **Severity**: `critical` (false statement about Rattle/AnTT, or a fabricated quote/citation), `major` (wrong history/attribution, overclaim, broken reasoning), `minor` (imprecision, missing caveat).
- **Location**: section number and a short quote of the offending text.
- **Problem**: what's wrong.
- **Evidence**: file path + line numbers in the repo, or a source for external facts. Say "unverified" if you couldn't settle it.
- **Fix**: concrete replacement text or action.
Also give each chapter a one-paragraph overall verdict. Do NOT edit the chapters. Your final message: counts by severity per chapter and the 5 most serious findings.
