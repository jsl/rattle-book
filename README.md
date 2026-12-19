# Proofs All the Way Down

*The ideas inside the Rattle compiler.* A book in fifteen chapters, an afterword and three
appendices on the concepts behind [Rattle](https://github.com/anthropics/rattle): what a
verified program promises, MIR's semantics, memory and threads, linear types, generics,
the borrow checker, separation logic, termination, verified compilation, the machine model,
cubical type theory and machine-written proofs.

The book describes Rattle at commit `3237c1496` (17 December 2026); see `RATTLE_COMMIT`.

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

- `src/`: the book (`SUMMARY.md`, `preface.md`, `chNN.md`, `afterword.md`, `appA.md`,
  `appB.md`, `review.md`), plus `src/review/`, the adversarial review reports that
  Appendix C summarizes.
- `tools/snippets.py`: checks the code blocks, and labels them in the site (it runs as an
  mdBook preprocessor).
- `book.toml`, `theme/book.css`: the site's configuration and style.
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
| `rust` | real Rust, for comparison | not checked |
| `excerpt` | an adapted fragment or pseudo-code | not checked; the site says so |

```sh
# Quoted and abridged blocks only: needs a Rattle checkout at the pinned commit.
python3 tools/snippets.py check --no-compile --rattle-repo /path/to/rattle

# Everything, including compile checks: needs a built compiler (bootstrapping one takes
# about 1.5 hours on a large machine).
RATTLE=/path/to/rattle/rattle/build/rattle python3 tools/snippets.py check --rattle-repo /path/to/rattle
```

CI (`.github/workflows/book.yml`) runs the quote checks against a fresh checkout of Rattle,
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
(`LICENSE`). Excerpts quoted from Rattle remain under its Apache License 2.0. See `NOTICE`.
