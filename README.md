# Proofs All the Way Down

*Learning Rattle, and the ideas inside its compiler.* A book in two halves. **Learn Rattle**
is a course of lessons, from a first program to a proved one:
nine lessons and two level-ups, from judging a proof to working with an AI agent.
**How Rattle works** is fifteen chapters, an afterword and three appendices on the concepts
behind [Rattle](https://github.com/anthropics/rattle): what a
verified program promises, MIR's semantics, memory and threads, linear types, generics,
the borrow checker, separation logic, termination, verified compilation, the machine model,
cubical type theory and machine-written proofs.

The book was written by AI agents, directed by Justin Leitgeb; `src/about.md` says who did what.
Contributions are welcome: open an issue or a pull request.

The chapters describe Rattle at commit `3237c1496` (17 December 2026); see `RATTLE_COMMIT`.
The lessons use a release of [rattle-foundation/rattle](https://github.com/rattle-foundation/rattle);
see `lessons/release.json`.

## Reading it

The site is built with [mdBook](https://rust-lang.github.io/mdBook/), one page per chapter,
into `docs/`. Once GitHub Pages is enabled it is served at https://jsl.github.io/rattle-book/.

Each chapter has:

- a line under its title naming the Rattle commit it describes;
- a **trust-status box** saying what in its subject Rattle has proved, tested, trusted or
  only argued;
- **notes** at the end, holding the file-and-line sourcing for its claims;
- **exercises**: paper ones, code-reading ones against Rattle's repository, and some that
  need a built `rattle` compiler.

Every code block is labeled with how it was checked (see below).

## Layout

- `src/`: the book (`SUMMARY.md`, `cover.md`, `introduction.md`, `preface.md`, `about.md`, `download.md`, `lessonNN.md`, `levelupX.md`, `chNN.md`, `afterword.md`, `appA.md`,
  `appB.md`, `review.md`), plus `src/review/`, the adversarial review reports that
  Appendix C summarizes.
- `lessons/`: the programs of the lessons. `cases.json` in each says which ones Rattle must
  prove, which it must refuse, and with which open goals.
- `tools/lessons.py`: proves those programs and compares the output that the lessons show.
- `tools/ebook.py`: makes the EPUB and PDF from the built site. The site links to the copies on the latest GitHub release, so attach both files to each release under the same names.
- `theme/rattle-highlight/`: colors AnTT and Rattle. Use [Rattle Highlight v0.1.0](https://github.com/jsl/rattle-highlight/releases/tag/v0.1.0) and check the release checksums before copying the script and stylesheet.
- `RATTLE_PLAYGROUND=URL mdbook build -d DIR`: builds a preview whose *Try this proof* links open another playground. Leave it unset for `docs/`. `tools/snippets.py site DIR` checks the links.
- `tools/playground.mjs`: checks the "Try this proof" examples with the playground's own checker (Node, and
  a copy of the playground's `check.mjs`, `wasi.mjs` and `.wasm` file). CI doesn't run it.
- `tools/snippets.py`: checks the code blocks, and labels them in the site (it runs as an
  mdBook preprocessor).
- `book.toml`, `theme/`: the site's configuration and style. `theme/book.css` is the design,
  `theme/index.hbs` is mdBook 0.5.4's page template with a few changes (compare them when you
  move to a newer mdBook), and `tools/fonts.py` makes the web fonts and those of
  the EPUB and PDF (`theme/ebook-fonts/`). `tools/cover.py` draws their cover, `theme/cover.svg`.
- `docs/`: the built site, committed so that Pages can serve it.
- `notes/`: how the book was made: the writers' and reviewers' briefs, the edit brief, the
  outline, and each chapter's list of least-certain claims (`notes/claims/`).

## Checked code

Every ```` ```rust ```` and ```` ```antt ```` block carries a tag:

| Tag | Meaning | How it's checked |
|---|---|---|
| `compiles` | Rattle accepts it | `rattle build --unproved` at the pinned commit (types, linearity, borrows; not proofs) |
| `refused` | Rattle rejects it, as the text says | the same build must fail |
| `quoted=PATH` | copied from Rattle | its lines appear in `PATH` at the pinned commit (gaps marked `…`) |
| `abridged=PATH` | shortened from Rattle | its lines appear in `PATH` in order; unmarked omissions and added comments allowed |
| `lesson=PATH` | from a lesson's program | its lines appear in `lessons/PATH`; `tools/lessons.py` proves or refuses that program |
| `try=STATUS`, after `lesson=PATH` | the file also opens in the AnTT playground | the playground answers STATUS; `tools/playground.mjs` checks it |
| `rust` | real Rust, for comparison | not checked |
| `excerpt` | an adapted fragment or pseudo-code | not checked; the site says so |

```sh
# Quoted and abridged blocks only: needs a Rattle checkout at the pinned commit.
python3 tools/snippets.py check --no-compile --rattle-repo /path/to/rattle

# Everything, including compile checks: needs a built compiler (bootstrapping one takes
# about 1.5 hours on a large machine).
RATTLE=/path/to/rattle/rattle/build/rattle python3 tools/snippets.py check --rattle-repo /path/to/rattle
```

A `console` block tagged `output=LESSON/CASE` shows real output of `cargo-rattle prove`. To
check the lessons, unpack the release that `lessons/release.json` names (3.2 GB) and run:

```sh
python3 tools/lessons.py --rattle /path/to/rattle-x86_64-linux
```

CI (`.github/workflows/book.yml`) proves the lessons, runs the quote checks against a fresh checkout of Rattle,
builds the site, and fails if the committed `docs/` is stale.

To move the book to a newer Rattle: update `RATTLE_COMMIT` and each chapter's pin line, run
the checker, and fix what it reports.

## Building

```sh
cargo install mdbook --version 0.5.4 --locked   # once
mdbook build                                     # writes docs/
mdbook serve                                     # live preview at http://localhost:3000
```

## Publishing

GitHub Pages, served from `docs/` on `main`: Settings → Pages → Deploy from a branch →
`main` / `/docs`.

## License

The text is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
(`LICENSE-TEXT`). Code (the tooling and the book's original code examples) is MIT-licensed
(`LICENSE`). The fonts in `theme/fonts/` are under the SIL Open Font License; their licenses are beside them. Excerpts quoted from Rattle remain under its Apache License 2.0. See `NOTICE`.
