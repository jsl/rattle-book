# Brief: reader-facing edit pass

The book is moving from a single draft page to a published mdBook site, one page per
chapter. The chapters were written and adversarially reviewed for accuracy. Many readers
are outside the project, and for them the review machinery in the running text (file:line
citations, sourcing hedges, notes about what a reviewer found) gets heavy. This pass changes
*presentation*. It does not change *substance*.

Your chapter files are in `src/` (for example `src/ch05.md`). Edit them in place. Rattle's repository is checked out at the pinned commit `3237c1496`. Use it only to
check things. Never add a claim the chapter doesn't already make, unless you have verified
it there.

## Do

1. **Version line.** Directly under the chapter's `# Chapter N. Title` heading, and before
   the epigraph, add exactly this line:

   `<p class="pin">Describes Rattle at commit <code>3237c1496</code> (17 December 2026).</p>`

2. **Trust-status box.** After the epigraph and before the first numbered section, add a
   short box that says what in the chapter's subject is proved, tested, or argued/trusted
   in Rattle. Use the chapter's own content, and only claims it already makes and sources.
   Three to six bullets, each starting with **Proved**, **Tested**, **Trusted** or
   **Argued**, a few words each, naming the theorem or test where the chapter does. Format
   it exactly like this (keep the blank lines, so the Markdown inside renders):

   ```
   <div class="trust">

   **Trust status in this chapter**

   - **Proved:** ...
   - **Tested:** ...
   - **Trusted:** ...

   </div>
   ```

   If the chapter is about history or theory and makes few Rattle claims, keep the box
   short and say so.

3. **Move sourcing into end notes.** In the running text, replace inline repository
   citations with footnote markers, and put the detail in footnotes. That covers
   ``(`rattle/logic/README.md:128`)``, "see `Machine.antt` lines 57–64", "Source:", "the
   docs say, in X," when X is just a path, and parenthetical evidence. Use Markdown
   footnotes: `text.[^m1]` and `[^m1]: rattle/logic/semantics/machine/src/Machine.antt:57–64.`
   Put all the footnote definitions under a final `## Notes` heading, after "Further
   reading". Keep the file and line in the note.
   - Keep a path in the running text when the text is *about* that file: when the reader
     needs the name to follow along, or it's a code listing's caption.
   - Verbatim quotes stay in the text, with their quotation marks. Their source moves to a
     note.

4. **Lighten review hedges.**
   - Remove meta-commentary aimed at reviewers: "the reviewer found", "an earlier draft said",
     "I verified this in...", "(checked)", "corrected after review".
   - Keep the substance of every caveat. If a claim is uncertain, say so once, briefly, in
     the text. Put the reason it's uncertain in a note.
   - Keep interpretation markers ("In my reading", "My interpretation"), but don't use one
     more than once per paragraph.
   - Prefer "Rattle's docs don't say" over long explanations of what was searched.

5. **Exercises.** Before "Further reading", add `## N.x Exercises`, renumbering so it fits
   the section sequence, with 3–5 exercises that teach the chapter's ideas.
   - Mix kinds: a paper exercise (predict, explain, or find the flaw in an argument), a
     code-reading exercise (read a named file in Rattle's repository and answer a question),
     and, where natural, a hands-on one (write or break a contract, predict whether the
     compiler refuses a program and why, find the mutant a weak contract lets survive).
   - Hands-on exercises may assume a built `rattle` compiler and `rattle build --unproved`.
     Don't assume the reader can run full proof builds.
   - Don't assert an exercise's outcome unless the chapter or the repository establishes it.
     Give a one-line hint where useful, as an italic `*Hint:*` line. No answer key.
   - Exercises must not depend on the author's private experiments. Use Rattle's public
     repository (tests, examples, library) and the chapter's own snippets.

## Don't

- Don't change code blocks. Keep every fenced block byte-for-byte identical, including its
  info string (`rust`, `antt`, ...). A separate step will tag and compile them.
- Don't change facts, numbers, quotes or the argument, and don't drop caveats. Moving a
  caveat into a note is fine; deleting it isn't.
- Don't touch files other than your assigned ones.
- No gendered pronouns. No marketing tone.
- Don't run `git`.

## Report

Your final message: per chapter, the number of notes created, the trust-box bullets, the
exercise titles, and anything you were unsure about.
