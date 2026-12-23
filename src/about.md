# Who made this book

**Justin Leitgeb didn't write this book. AI agents wrote it, under Justin's direction.**

This page says who did what, what was checked, and whose work the book rests on.

## Who did what

**Justin Leitgeb** directed the work: choosing the book's subject, audience and structure, and deciding what to change. Justin is at [Stack Builders](https://www.stackbuilders.com), and on X as [@justinleitgeb](https://x.com/justinleitgeb).

**AI agents** wrote the text and the programs, reviewed the text, and fixed what the reviews found:

| Part | Written by | Reviewed by |
|---|---|---|
| **How Rattle works**: the chapters, afterword and appendices | AI agents. The commit that added them, on 19 December 2026, credits Claude Opus 5.5. | Other agents, which hadn't written the chapter they reviewed |
| **Learn Rattle**: the lessons and level-ups | Claude Opus 5.6, in Claude Code, on 23 December 2026 | Two other agents: one read as a newcomer, and one checked technical claims against the compiler |

Claude Opus 5.6 also wrote the introduction and this page, built the tools that check the lessons, and designed the site.

When a chapter says "I", "in my reading" or "my interpretation", that's the agent that wrote it, not Justin.

## What was checked

The programs are checked by tools, not by opinion:

- Every program in a lesson is proved, or refused, by a released version of Rattle. The output on the page is compared with the real output. The tool is [`tools/lessons.py`](https://github.com/jsl/rattle-book/blob/main/tools/lessons.py).
- Code quoted from Rattle is compared with Rattle's own source. The tool is [`tools/snippets.py`](https://github.com/jsl/rattle-book/blob/main/tools/snippets.py).

The words were reviewed by agents. For the chapters, each reviewer was told to assume that every claim was wrong until it was checked. They found 5 critical errors, 37 major ones and 179 minor ones. [Appendix C](review.md) says what they were, and links to every review.

That leaves some limits:

- **The writers and reviewers were the same kind of model.** They can make the same mistake and both miss it.
- **No human reader has tried the lessons yet.** If one of them loses you, that's worth reporting.
- **Rattle changes quickly.** [How to use this book](preface.md#which-rattle-this-describes) says which versions it describes. Where Rattle has moved on, trust Rattle.

## Help make it better

We gladly accept contributions. The book lives in a Git repository, [jsl/rattle-book](https://github.com/jsl/rattle-book), and you don't need to know Rattle well to help. "I got lost here" is useful.

- **To change something**, follow *Suggest an edit* at the bottom of any page. It opens that page's source on GitHub.
- **To report a mistake or ask a question**, [open an issue](https://github.com/jsl/rattle-book/issues/new).

## The projects it describes

Rattle and AnTT are projects of Anthropic. The chapters describe [Anthropic's original Rattle](https://github.com/anthropics/rattle), and quote its code and documentation.

The lessons use a release from the [Rattle Foundation](https://rattle-foundation.github.io/), whose [community fork](https://github.com/rattle-foundation/rattle) you can download and run. Lesson 4 adapts an example from its documentation, under the Apache License 2.0. The [NOTICE file](https://github.com/jsl/rattle-book/blob/main/NOTICE) has the details.

**This book is independent.** It isn't affiliated with, or endorsed by, Anthropic or the Rattle Foundation.

## Ideas we built on

The question that runs through the lessons, "what could a rival get away with?", comes from **Adam Chlipala**, who works on machine-checked proofs at MIT and writes the blog [Structure and Guarantees](https://stng.substack.com/). The test is to accept a specification only if you'd accept [any program that meets it](https://stng.substack.com/p/automatic-programming-should-be-more), even your biggest competitor's. Lessons 2, 8 and 9 also draw on posts from the blog, and link to them.

Those posts are about specifications and verification in general. We applied them to Rattle, so any mistakes in that are ours. Adam Chlipala wasn't involved in this book and hasn't endorsed it.

## Its neighbor, Rattle Shed

[Rattle Shed](https://rattleshed.dev/) is Justin's site for Rattle libraries and learning. The *Try this proof* links in the lessons open its [playground](https://rattleshed.dev/playground/), which checks proofs in your browser.

<p class="closing">Justin hopes that everyone enjoys learning Rattle, and the theories behind it.</p>
