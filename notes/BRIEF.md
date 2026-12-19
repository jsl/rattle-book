# Brief for chapter writers: "Proofs All the Way Down: The Ideas Inside the Rattle Compiler"

You are writing one or more chapters of a book that explains the core ideas in the Rattle compiler and type system, for an experienced programmer (knows Rust/Haskell, some PL theory, not a type theorist). Each chapter treats one concept *historically and comparatively*: where the idea came from, the theory behind it, how other languages/systems handle it, and then how Rattle does it, precisely.

## Read first
- The outline (`chapters/outline.md`; your chapter's entry defines its scope) and Chapter 1, the style model.
- Chapter 5, a second style model.
Don't repeat what those chapters cover; cross-reference them ("Chapter 1", "Chapter 5") instead.

## Sources
- Rattle facts come ONLY from [Rattle's repository](https://github.com/anthropics/rattle) (README.md, rattle/, antt/, x86-model/). Read the relevant docs and code there. Quote doc sentences verbatim when quoting, and name the file. When the docs are silent, say so; never invent a Rattle feature, file, flag, number or behavior.
- The author's own earlier experiments with Rattle (unpublished). You may use them as examples, but say which claims were *observed* with the real compiler (per the experiments' recorded status notes) and which were not.
- The author's earlier report and podcast scripts on Rattle.
- History, theory and other-language material come from your own knowledge. Use only well-established facts (authors, years, venues, what a system does). Paraphrase rather than quote unless you are certain of exact wording. If unsure of a detail (year, venue, exact claim), either leave it out or soften it.
- Do NOT build or run Rattle (building takes hours). Read-only access to everything outside your output files. Do not use the web unless a detail is essential and cannot be softened.

## Style
- Markdown. Front matter like Chapter 5's (title, subtitle "Chapter N. ...", date 2026-12-19). Start with `# Chapter N. Title`, an epigraph blockquote (your own words, not a fake quotation), numbered sections `## N.1 ...`, a `## N.k Summary` of bullets, and `## Further reading for Chapter N` listing papers and the exact Rattle files used.
- 4,500–6,500 words. Plain, direct prose; define terms when first used; short code examples in fenced blocks (use `rust` for Rattle code, `antt` for AnTT). Tables where they help.
- Mark your own interpretation explicitly ("My interpretation:" or "In my reading"). Be as candid about limits as the Rattle docs are.
- Refer to people by name; do not use gendered pronouns for anyone.
- No marketing tone. Accuracy beats coverage.

## Output
- Write the chapter to `chapters/chNN.md` (two-digit number; appendices `appA.md`, `appB.md`).
- Also write `chapters/chNN.claims.md`: a list of every claim you are less than confident about (history, citations, Rattle details you inferred), with your confidence and where you got it. A reviewer will use this.
- Your final message: the file paths, word count, and the 3 claims you are least sure of.
