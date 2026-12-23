# How to use this book

*Learning Rattle, and the ideas inside its compiler.*

This book has two halves:

- **Learn Rattle** is a course. Its lessons teach you to say what a program should do, prove that it does, and judge whether a proved program, yours or an AI agent's, is the one you wanted. You don't need to have proved anything before.
- **How Rattle works** explains the ideas underneath. Each chapter takes one idea, traces its history and theory, compares how other languages handle it, and describes precisely what Rattle does, including what it does not yet do.

Lessons show how, and chapters explain why. Each lesson ends with links to the chapters behind it.

> **Both halves are complete, and the lessons are new.** Every program in them has been checked, but they haven't yet been tried out on readers. If something is unclear, please [open an issue](https://github.com/jsl/rattle-book/issues).

## Where to start

Everyone starts with [Lesson 1](lesson01.md). Two level-ups then teach the ways of thinking that Rattle combines, and you need only the ones that are new to you:

| If you know | [Level-up A](levelupa.md): functions | [Level-up B](levelupb.md): ownership |
|---|---|---|
| Python, Java or Kotlin | Read it | Read it |
| Haskell | Skim it for AnTT's syntax | Read it |
| Rust | Read it | Skim it for linear types |

**AnTT** is the language that Rattle's specifications and proofs are written in. Level-up A teaches functional programming in it, so you learn both at once. From Lesson 2 on, everyone follows the same path.

If you already know some type theory or program verification and want to know how Rattle is built, go straight to [Chapter 1](ch01.md).

## Which Rattle this describes

Rattle is a research preview and changes quickly, so each half says which version it uses.

- **The lessons** use release 0.1.0-preview.1 of [rattle-foundation/rattle](https://github.com/rattle-foundation/rattle), a community fork that you can download and run.
- **The chapters** describe [anthropics/rattle](https://github.com/anthropics/rattle) at commit `3237c1496` (17 December 2026).

Where Rattle has moved on, trust the repository over the book.

## Who wrote it

AI agents wrote this book, and Justin Leitgeb directed them. When a chapter says "I", "in my reading" or "my interpretation", that's the agent that wrote it. [Who made this book](about.md) has the details.

## How to read a lesson

Type the programs in and run them. Lessons break programs on purpose, because reading a refused proof is most of the work. Notes marked "If you know Haskell" and so on are for you if you do, and safe to skip if you don't. Exercises have solutions.

A link marked **Try this proof** opens an AnTT example in the [AnTT playground](https://rattleshed.dev/playground/), which checks it in your browser. You can edit it there, with nothing to install.

Every program in a lesson is proved, or refused, by the release above, and the output shown is checked against the real output. The checker is `tools/lessons.py` in the book's repository.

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

Statements about Rattle, AnTT and the x86 model come from the documentation and code in Rattle's repository at the pinned commit. Some examples come from earlier, unpublished experiments with Rattle, which AI agents ran under Justin's direction. The text calls them "our experiments", and each says whether a result was observed with the real compiler. History, theory and comparisons with other systems are written from the agents' general knowledge, not fresh research, and interpretation is marked as such. Rattle itself is a research preview with known holes; nothing here is advice to deploy it.

Every chapter went through an adversarial review against the repository. [Appendix C](review.md) describes how, and links each review. The lessons had a lighter review by two agents, and their programs are checked by running them.

## License

The text is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT-licensed. Excerpts quoted from Rattle remain under its Apache License 2.0. See `NOTICE` in the [book's repository](https://github.com/jsl/rattle-book).
