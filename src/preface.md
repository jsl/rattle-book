# Preface

*The ideas inside the Rattle compiler.*

This book explains the core ideas in [Rattle](https://github.com/anthropics/rattle), Anthropic's research-preview language that asks programmers to prove Rust-like code correct and carries those proofs down to a model of the machine. Each chapter takes one idea, traces its history and theory, compares how other languages and systems handle it, and then describes precisely what Rattle does, including what it does not yet do.

## Which Rattle this describes

Rattle is a research preview and changes quickly. Every chapter describes Rattle at commit `3237c1496` (17 December 2026), and says so under its title. Where Rattle has moved on, trust the repository over the book.

## How to read a chapter

- **The trust-status box** at the top of each chapter says what, in that chapter's subject, Rattle has *proved*, what it has *tested*, and what it *trusts* or only *argues*. The distinction runs through the whole book.
- **Notes** at the end of each chapter hold the sourcing: the file and line in Rattle's repository behind each claim. The running text stays readable; the notes let you check it.
- **Code blocks are labeled** with how they were checked:
  - *compiles*: accepted by `rattle build --unproved` at the pinned commit. This checks types, linearity and borrows, not proofs.
  - *refused*: rejected by the compiler, as the text says it should be.
  - *quoted*: copied from the named file in Rattle's repository, and checked against it.
  - *excerpt*: an adapted fragment that isn't compiled on its own.

  The checker is `tools/snippets.py` in the book's repository.
- **Exercises** close each chapter. Some are on paper, some ask you to read a file in Rattle's repository, and some need a built `rattle` compiler.

## Sources and their limits

Statements about Rattle, AnTT and the x86 model come from the documentation and code in Rattle's repository at the pinned commit. Some examples come from the author's earlier, unpublished experiments with Rattle, and each says whether a result was observed with the real compiler. History, theory and comparisons with other systems are written from general knowledge, not fresh research, and interpretation is marked as such. Rattle itself is a research preview with known holes; nothing here is advice to deploy it.

Every chapter went through an adversarial review against the repository. [Appendix C](review.md) describes how, and links each review.

## License

The text is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT-licensed. Excerpts quoted from Rattle remain under its Apache License 2.0. See `NOTICE` in the [book's repository](https://github.com/jsl/rattle-book).
