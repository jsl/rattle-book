# Appendix B. Reading a Rattle contract

<p class="pin">Describes Rattle at commit <code>3237c1496</code> (17 December 2026).</p>

> A contract is the only part of a verified program you have to read. So it pays to read it the way the logic does, not the way it looks.

This appendix is a reference card. B.1 to B.6 cover notation, the clauses, marks and limits, and B.7 the names of goals. B.8 reads four real contracts from the repository line by line. B.9 lists the reading traps the docs warn about. Chapter 8 explains where goals come from, and Appendix A explains why you, not the compiler, are trusted to read contracts correctly.

The docs warn that the surface is provisional. `rattle/docs/REFERENCE.md` says "The syntax in this section is still changing", and several forms in `rattle/compiler/proving/statements/README.md` are marked "This form is provisional." Paths below are relative to the `rattle/` folder of [Rattle's repository](https://github.com/anthropics/rattle).

## B.1 Where a contract lives

| Place | What it holds | Who must read it |
|---|---|---|
| `src/*.rt`, after a signature | Clauses and marks | You |
| `specs/` | AnTT definitions that clauses cite, under `specs.` | You |
| `lemmas/` | Proofs other crates may import; specs may import them too | You, "as you would `specs/`" (`docs/THREAT_MODEL_DETAILS.md`) |
| `specs/Allows.antt` | A crate-wide table, by module path, of what functions may do (B.5) | You |
| `specs/Impls.antt` | What a hand-written impl such as `Ord` computes (the ghost members it owes). "A function goes in `specs/`, and a law in `proofs/`": its laws are proved in `proofs/Impls.antt` | You |
| `proofs/` | Answers to goals | Nobody; AnTT checks them |
| `proofs/Invariants.antt` | Loop invariants, measures, sizes, ghost arguments, descriptions of statics | Nobody, except descriptions of statics when you rely on a library theorem (Appendix A) |

`docs/GUIDE.md`: "To learn what a crate promises, you only need to read its contracts, its `specs/`, the definitions that they import, and its Bazel file."

## B.2 Notation

A clause's braces hold an AnTT proposition, which never runs. It sees mathematical values: "a `u8` is a natural number and a `Vec` is a list" (`docs/REFERENCE.md`).

### Logic

| Written | Reads as | Notes |
|---|---|---|
| `a ≡ b` | `a` equals `b` | A path type in AnTT (Chapter 13) |
| `A × B` | A and B | Also a pair type |
| `A ⊎ B` | A or B | A sum type; a proof says which side |
| `A → B` | A implies B | Also a function type |
| `¬ A` | not A | |
| `⊤`, `⊥` | true, false | `panics_only_if { ⊥ }` means "never panics" |
| `(x : A) → B` | for every `x` of type `A`, B | Used for universal claims |
| `(x : A) × B` | some `x` of type `A` with B | A dependent pair. `cat`'s specs use `(waiting : List ℕ) × …` as "there is a `waiting` such that" |
| `λ x. e` | a function, like `\|x\| e` | |
| `f x y` | `f(x, y)` | No parentheses for application |
| `elim e [ p ↦ a \| q ↦ b ]` | `match e { p => a, q => b }` | |
| `Lift P` | `P` at a higher universe level | Needed for small conditions inside a `spec` |

### Numbers and lists

| Written | Means | Notes |
|---|---|---|
| `ℕ` | Natural numbers, `Prim.Native.Nat`'s | Every unsigned integer type is seen as `ℕ`. A `usize`'s bound is `address_space target` |
| `ℤ` | Signed integers, `RattleIntegers.Integer`'s | "not `std.Int`'s" |
| `pos n`, `negsuc n` | `n` and `-(n+1)` | Write -5 as `pos 0 -ℤ pos 5` |
| `<ℤ`, `+ℤ`, `-ℤ` | Signed operators | As in `x <ℤ pos 100` |
| `a - b` on `ℕ` | Truncated subtraction | "`-` stops at 0" |
| `a / 0` | `0` | "a division by 0 gives 0" |
| `a ^ b` | Power, not xor | |
| `[ a, b ]`, `x ∷ xs`, `xs ++ ys` | List literal, cons, append | |
| `length`, `take n`, `drop n` | As in Haskell | From the prelude |

### Names a clause sees

| Name | What it is | Source |
|---|---|---|
| A parameter's name | The argument's value | `docs/GUIDE.md` |
| `result` | The return value. In `main`, the exit status as a number | `compiler/proving/statements/README.md` ("`main`") |
| `x.now` | What a `&` points to | `library/core/README.md` |
| `x.old`, `x.new` | What a `&mut` points to at the call, and "its value when the borrow ends" | `docs/REFERENCE.md` |
| `io.old`, `io.new`, `io.log` | The caller's system calls so far, before and after; `main`'s `ensures io` sees every call as `io.log`. Outside `main`, "of a `File`'s calls, those have only the ones that name a path under a claim": its `openat`, and those of `rename`, `remove` and `metadata_of`. Loop invariants and `prove!` see `io.old` and `io.now` | `library/core/README.md`; `compiler/proving/derivation/README.md` |
| `after.x` | A closure's capture after the call | `statements/README.md` ("Closures") |
| `specs.NAME` | The crate's own `specs/` library | `docs/GUIDE.md` |
| `types.NAME`, `types.mod-NAME` | Generated AnTT definitions for constants and types | `docs/GUIDE.md`; `THREAT_MODEL_DETAILS.md` |
| Prelude names (`length`, `max`, `⊤`, …) | `logic/generated/src/Prelude.antt`, in scope unless a parameter, field, ghost member or variable of that name hides it | `statements/README.md` ("The prelude") |
| `this-call` | The call itself; `this-call.inputs` in `main` only, `this-call.lock_limit` for lock ordering | `statements/README.md`; `library/core/README.md` |
| `T-Trait.member` | A bound's member, as `T-Ord.cmp`, `A-Allocator.allocate-allows`, `F-FnMut.pre` | `statements/README.md` |
| `x-model`, `x-mir`, `T-name`, `result-model` | A value as the logic and as MIR see it, and a type's name; for starred clauses | `library/core/README.md` |
| `bounds-end`, `bounds-panic` | Every bound's method ends; some may panic | `statements/README.md` |
| `«data»` | A parameter whose name is an AnTT keyword | `docs/REFERENCE.md` |

`ghost { from Rattle.CRATE.specs use larger };` in a `.rt` file imports a name for clauses. An AnTT operator's name has a `◌` per operand, as in `◌≡◌`.

## B.3 Clauses

Clauses follow the signature and any `where`, in any order. This table combines `docs/GUIDE.md`, `docs/REFERENCE.md` ("Each clause") and `library/core/README.md` ("Reading a contract").

| Clause | Means | Notes |
|---|---|---|
| `requires { P }` | Each verified caller proves `P` | "Nothing checks it at run time" |
| `ensures { Q }` | `Q` holds if the function returns | Says nothing about a run that aborts or never returns (Chapter 1) |
| `ensures sum { … }` | A named clause | Goal `returns-clause-sum`; a caller sees `.ensures.sum`. An unnamed one is `.ensures.value` |
| `ghost limit: { ℕ }` | A parameter only clauses see | Given in the caller's `Invariants.antt`, as `below-ghosts = record { limit = 5 }` |
| `total_if { T }` | It ends if `T` holds | A total caller gets the goal `-ends` |
| `panics_only_if { K }` | If it panics, `K` held | `⊥` means never |
| `canceled { … }` | On an `async fn`: holds if the future is dropped before it's ready | |
| `requires io { … }` | About the caller's own system calls so far | |
| `always io { … }` | Holds of `io.log` after each call that the function makes, "or that is made on a file that it opens" | "says nothing of a `File` that the function is handed" |
| `ensures io { … }` | About those calls, once it returns | Alone, it "allows any IO" outside `main`; pair it with `always io` |
| `requires* { A }`, `ensures* { B }` | Ownership taken and given back, in separation logic | Needs a proof by hand (`docs/BY_HAND.md`) |
| `spec { λ run. … }` | The whole contract as one predicate on the run | The other clauses are "sugar for one" |
| `spec rows` | Hand-written triples, where the types don't say what is owned | Not a spec, despite the name |
| `spec defaults { … }` | A proof that `total_if` and `panics_only_if` give what `#[total]` would | A lemma, not a claim |
| `prove! { P }` (in a body) | A fact for later goals, as `known.prove` | "never runs and isn't part of the function's contract" |

## B.4 Marks

| Mark | Means |
|---|---|
| none | "No undefined behavior and does no IO of its own. It may panic, or never return." |
| `#[never_panics]` | It doesn't panic |
| `#[total]` | It doesn't panic, and it ends, if no thread is starved. "A system call may block, so total code does no IO, except through a foreign function whose axiom says that it returns" |
| `#[unconfined]` | It may exit and do any IO. "Such a `main` can promise nothing, but may have a `limited_to`" |
| `#[partial]` | Cancels a crate's `#![total]` |
| `#![total]`, `#![never_panics]` | Crate defaults. A function's `total_if` or `panics_only_if` replaces the default |
| `#![total(derives)]` | `#![total]` except for bodies an author or a macro wrote |

On a generic function, a mark "assumes the same of its bounds' methods", including ones it never calls. If it calls none, the reference says to write `total_if { ⊤ }` and `panics_only_if { ⊥ }` instead, "so that its callers needn't show anything of them." B.8 shows this in `Vec::set_len`.

### What the marks desugar to

From `statements/README.md` ("The spec that each word means"):

| Written | The spec |
|---|---|
| Nothing | `partial any_effects ⊤ run ⊤` |
| `requires { P }`, `ensures { Q }` | `partial any_effects P run Q` |
| With `panics_only_if { K }` | `partial (panics_only_if K) P run Q` |
| With `total_if { T }` | `total_if T (panics_only_if K) P run Q` |
| `#[never_panics]` | `K` is "some method of a bound may panic", so `⊥` with no bounds |
| `#[total]` | That, and `T` is "every method of its bounds ends", so `⊤` with no bounds |
| `ghost x: { X }` | `(x : X) → …` around the whole spec |

`partial allows pre run post` reads: from `pre`, the function is safe, does only what `allows` says, and returns only with `post`. `total` adds that it ends.

## B.5 Limits and allowances

A triple's first argument says what the call may do. It covers "its callees and the threads that it starts" (`statements/README.md`, "What a call may do").

### In one function: `limited_to`

```rust,quoted=rattle/compiler/proving/statements/README.md
fn len(&self) -> usize
    ensures { result ≡ length self.now }
    spec { λ run. limited_to (λ _ _. no_effects) this-clauses run }
```

`this-clauses` is what the other clauses and the crate's mark say, and "a limit only adds to them". The inner `λ` binds the call, then each parameter. The words come from `logic/generated/src/Prelude/Allowed.antt`:

| Word | Allows |
|---|---|
| `no_effects` | Nothing |
| `any_effects` | Anything |
| `panics` | A panic (a user abort) |
| `system_calls` | Any system call. "An exit is a system call, and mapping pages or waiting isn't" |
| `call_named "openat"` | That row of Linux's call table |
| `spawns`, `futexes` | Starting threads; waits and wakes |
| `maps_pages`, `unmaps_pages` | Mapping and unmapping. "A remap counts only as mapping" |
| `runs_out_of_heap` | The heap's abort |
| `all_but E` | Everything except `E` |
| `only_if C E` | `E`, and only when `C` |
| `panics_only_if K` | Everything else, and a panic only if `K` |

Each call in a limited function gets the goal `-allowed`. Two cautions from the docs: "No limit bans a write to memory, or an atomic" (`statements/README.md`), and "a ban on `write` leaves `writev` and `pwrite64`… so list the calls that are allowed" (`THREAT_MODEL_DETAILS.md`).

### For many functions: `specs/Allows.antt`

"A crate's `specs/Allows.antt` limits many functions at once." Its entries are module paths.

```antt,quoted=rattle/compiler/proving/statements/README.md
abbrev pub allowances {𝓁} : List (String × Allowance {𝓁})
allowances = [
  ("", no_more),
  ("cell", unrestricted),
]
```

| Allowance | Adds |
|---|---|
| `no_more` | Nothing |
| `heap_aborts` | The heap's abort |
| `fallible_allocations` | Mapping, remapping and unmapping pages, waits and wakes |
| `allocations` | Both |
| `calls_named [ "openat", "close" ]` | `allocations`, and those calls |
| `unrestricted`, or no entry | Anything |

The longest matching path wins. The table "passes over `main`", `async` and foreign functions, and functions with IO contracts or their own `spec`, among others. So "give `main` a `limited_to`" (`THREAT_MODEL_DETAILS.md`). A call that might do more than the caller's allowance gets the goal `-effects`.

## B.6 Contracts on types

| Construct | Means | Source |
|---|---|---|
| `ghost even: { n % 2 ≡ 0 }` in a struct | An invariant. Code that builds or changes the value proves it; code that has one assumes it | `docs/GUIDE.md` |
| `impl Model for T { ghost Value = { ℕ }; ghost T = { λ n. n }; }` | What clauses see of a `T`, and how to compute it from the fields | `docs/GUIDE.md` |
| `impl Owns` | For types that own raw memory: `Value`, `decode`, `definition` | `library/core/README.md` |
| `ghost facts = { … }` | What holds of every value, proved once by the type's crate | `statements/README.md` ("A type's facts") |
| `#[keyed_by(Ord)]` | Lets an invariant cite a bound's members, as `T-Ord.cmp` | `statements/README.md` ("Invariants") |
| `ghost value: { Self → ℕ };` in a trait | A ghost member each impl defines | `docs/REFERENCE.md` |
| `Seen<T>`, `Slot<T>` | A zero-size snapshot; room for a `T` that clauses see as an `Option T` | `docs/REFERENCE.md` |

## B.7 Goal names

A function `f`'s goals are fields of a record type `needs.f-needs`, and an answer is a value of it (Chapter 8). The names are stable under unrelated edits: "editing other statements renames a goal only if it changes the goal's arm or its loop's first exit, or adds or removes an earlier step of the same name" (`compiler/proving/derivation/README.md`).

| Goal | Asks | Arises from |
|---|---|---|
| `returns`, `returns-clause-NAME` | The first unnamed `ensures`, or a named one | A return |
| `returns-in-Last-clause-found` | The same, on the return in arm `Last` | A return inside a `match` |
| `overflow_add-sum`, `overflow_div` | No overflow; named for the variable assigned | `+`, `-`, `*`, signed `/` |
| `nonzero_div-q` | A nonzero divisor | `/`, `%` |
| `cast-small` | The value fits | `as` |
| `not_nan_add-x` | No NaN | Float arithmetic |
| `in_bounds-a` | The index is in bounds | `a[i]` |
| `CALL-requires` | The callee's precondition. `CALL` is the call's step name: the callee, then the variable that a `let` binds to its result, if any. So `write_number-requires` for a bare call, but `near_vacancy-home-requires` for `let (home, lane) = near_vacancy(…)`. "A call takes its variable's name from a `let`, but not from an `if let`." An arm or a count can follow, as in `read_written-start-in-Apply-requires` and `copy_shallow-children_at-2-requires` | A call whose `requires` isn't trivial |
| `-ends` | The callee's `total_if` | A total caller |
| `-allowed`, `-effects` | The callee does no more than allowed | A limit or an `Allows.antt` entry |
| `loop-x-init`, `loop-x-preserved` | The invariant holds on entry, and each turn keeps it | A loop with an invariant |
| `loop-x-smaller`, `loop-x-finite`, `loop-x-bounded` | The measure drops; a `for`'s iterator starts finite; the measure starts within its bound | A loop in a total function, or under a lock with a level. A `for` with no given measure still has `-smaller`, which the default tactic answers |
| `f-size` (given), `X-size-settled` | A recursive function's measure | Total recursion |
| `invariant_of-x`, `invariants_of-NAME` | A type's invariant before a changed value is used whole; a static's | Ghost fields |
| `prove` | The fact in a `prove!` | `prove!` |
| `NAME-threads` | A type with `impl Owns` is really `Send`/`Sync` | `Send`, `Sync` |
| `X-is_parametric` | An invariant that mentions `T`'s values doesn't depend on `T`'s model | Generic invariants |

Answers are found by name: `pub f {𝓁} : f-needs {𝓁}` answers all goals, `pub f-GOAL {𝓁} : f-GOAL-goal {𝓁}` one goal, and `pub f-by_hand : goals.f` the whole contract by hand. The function `m::f` is `m-f`. In an answer, `known` (a binder the author names; the docs use `known` by convention) holds the facts on the way to the goal:

- `known.if-x-y.is` for a test, inside each arm, and `known.if-x-y.branch` once the arms join.
- `known.CALL.ensures.value` for a call. `CALL` is the callee, followed by `-VAR` if a `let` binds its result, as in `known.push.ensures` and `known.len-start.ensures`. The bare-callee form is the more common one in the repository. A named clause replaces `value` with its name. With IO clauses the fields are `ensures.plain` and `ensures.io`, and after an `await` they are `ensures.lower`.
- `known.prove` for a `prove!`.

## B.8 Four contracts, read slowly

### `Vec::push`: a limit beside a plain clause

From `library/alloc/src/vec.rt`. The crate `alloc` has `#![total]`, and the impl has `A: Allocator`.

```rust,quoted=rattle/library/alloc/src/vec.rt
pub fn push(&mut self, value: T)
    ensures { self.new ≡ self.old ++ [ value ] }
    spec {
        λ run. limited_to
            (λ this-call _ _.
                specs.vec.allocating_or_aborting (A-Allocator.allocate-allows this-call) (A-Allocator.deallocate-allows this-call)
                    (A-Allocator.allocate_zeroed-allows this-call) (A-Allocator.reallocate-allows this-call))
            this-clauses run
    }
```

Line by line:

1. `self.new ≡ self.old ++ [ value ]`. When the borrow of `self` ends, the vector is the old list with `value` appended. This holds *if push returns*.
2. The crate's `#![total]` applies, because a `limited_to` spec "only adds". With the bound `A: Allocator`, my reading of the desugaring in B.4 is that push ends if the allocator's methods end, and panics only if one of them may. A comment in `library/alloc/specs/Vec.antt` supports this: "At a panic, these two are just what `#[total]` gives a function whose only bound is the allocator."
3. `limited_to (λ this-call _ _. …)` binds the call, then `self` and `value`, which the limit ignores.
4. `allocating_or_aborting`, in `library/alloc/specs/Vec.antt`, is `by_allocator operation ⊎ runs_out_of_heap operation`. So push does only what one of the allocator's four methods may do, or aborts for lack of heap.

What it doesn't say: push may abort for lack of heap, and then the `ensures` is vacuous, as Chapter 1 explains. Nothing here rules out a stack overflow, which no contract can.

### `Vec::set_len`: replacing a mark

From `library/alloc/src/vec/raw_parts.rt`.

```rust,abridged=rattle/library/alloc/src/vec/raw_parts.rt
/// A proof can only shorten a vector this way, which leaks the rest, since nothing lends it the spare room.
pub unsafe fn set_len(&mut self, len: usize)
    requires { len ≤ length self.old }
    ensures { self.new ≡ take len self.old }
    total_if { ⊤ }
    panics_only_if { ⊥ }
    spec defaults { record { ends = λ _. tt; panics = λ cause. absurd cause } }
```

1. `requires { len ≤ length self.old }`. A proved caller can only shorten. Rust's `set_len` can also lengthen into initialized spare capacity; this contract doesn't allow that.
2. `ensures { self.new ≡ take len self.old }`. The new list is a prefix of the old one. The doc comment says the rest leaks; linearity doesn't promise drops (Chapter 5).
3. `total_if { ⊤ }` and `panics_only_if { ⊥ }`. Under `#![total]` alone, ending would depend on `A`'s methods. `set_len` calls none, so it states unconditional answers.
4. `spec defaults`. A proof that those two clauses give everything `#[total]` would, so "a caller that needs no more proves nothing." `ends = λ _. tt` proves ending trivially; `panics = λ cause. absurd cause` refutes a panic from `⊥`.

It's `unsafe`, but its clauses are plain: no `requires*`. The doc comment gives the reason: nothing lends `set_len` the spare room, so a proof can only shorten. No ownership of raw memory changes hands, and the clauses can stay plain.

### `cat`: IO clauses

From `tests/programs/cat/src/main.rt`, a crate with `#![never_panics]`. The specs are in `tests/programs/cat/specs/Lib.antt`.

```rust,abridged=rattle/tests/programs/cat/src/main.rt
fn write_all(mut bytes: &[u8]) -> Result<(), Errno>
    requires io { specs.Behind io.old bytes.now × (length bytes.now ≤ 4096) }
    always io { specs.Own specs.Copying io.log }
    ensures io { elim result [ Ok _ ↦ specs.Behind io.new [] | Err _ ↦ specs.HasFailed io.new ] }

#[never_panics]
fn main() -> u8
    always io { specs.Own specs.Copying io.log }
    ensures io { specs.Exits result (specs.all_calls io.log) }
```

The vocabulary first:

| Spec | Says of a list of calls |
|---|---|
| `Lags calls waiting` | Every call is a read of fd 0 or a write to fd 1, and bytes written ++ `waiting` ≡ bytes read |
| `Copying calls` | Some `waiting` of at most 4,096 bytes lags |
| `Behind calls waiting` | `Lags`, and no call has failed |
| `HasFailed calls` | The last call was a read or write that returned an error |
| `IsDone calls` | The last call was a read of fd 0 that returned 0, and nothing is waiting |
| `Exits status calls` | Status 0 and `IsDone`, or status 1 and `HasFailed` |

Then the reading:

1. `write_all`'s `requires io`. Before the call, the output trails the input by exactly `bytes`, every call has succeeded, and `bytes` fits in one buffer.
2. `always io { specs.Own specs.Copying io.log }`. After each call it makes, or that is made on a file it opens, the log is still a copy at most one buffer behind. `Own` is std's form "for a function that opens no file".
3. `ensures io`. On `Ok`, it has caught up. On `Err`, the last call failed.
4. `main`. After each completed call, the bytes written to fd 1 are a prefix of the bytes read from fd 0, at most 4,096 behind. If it exits, status 0 means the input ended and was all copied, and status 1 means a read or write failed.

What it doesn't say: `main` isn't total. The module comment says "The input may never end", and any system call may block. The claim is about calls, not about what reaches disk. `main`'s `always io` "says nothing of" a call "that never returns" (`THREAT_MODEL_DETAILS.md`).

### `frugal`: banning the heap's abort

From `tests/programs/allowing/frugal/src/main.rt`. Its comment: "This program's verdict says that it never aborts for lack of heap, so it can't meet its `ensures` that way."

```rust,abridged=rattle/tests/programs/allowing/frugal/src/main.rt
fn half(number: u8) -> u8
    ensures { result ≡ number / 2 }
    spec { λ run. limited_to (λ _ _. no_effects) this-clauses run }

fn main() -> u8
    ensures { result ≡ 42 }
    spec { λ run. limited_to (λ _. all_but runs_out_of_heap) this-clauses run }
```

1. `half` does nothing observable: no panics, calls, allocation or heap abort.
2. `main`'s limit binds only the call (`λ _.`), since `main` has no parameters. It allows everything except the heap's abort.
3. `result ≡ 42` is the exit status.

The program's own `proofs/Guarantee.antt` states what the verdict claims, and proves it by `refl`:

```antt,quoted=rattle/tests/programs/allowing/frugal/proofs/Guarantee.antt
its_claim {𝓁} : main-guarantee {𝓁} ≡ λ _. apart_from_reports (record {
  always = NoIo;
  ensures = λ status _. status ≡ 42;
  may_panic = true;
  total = none;
  detaches = true;
  limit = some (all_but {0} (runs_out_of_heap {0}));
})
its_claim = refl
```

This is Appendix A's top recommendation in practice. It shows details the source leaves implicit: `may_panic = true`, `total = none` (the claim says nothing about termination) and `always = NoIo`. My reading is that the first comes from the crate having no `#![never_panics]` and the last from `main` not being `#[unconfined]`; the file itself doesn't explain them.

What it doesn't say: the program can still overflow its stack, and "there is no way to state or prove a program's stack requirements" (`THREAT_MODEL_DETAILS.md`). The limit closes one of Chapter 1's escape routes for satisfying an `ensures` vacuously, not all of them.

## B.9 Reading traps

`THREAT_MODEL_DETAILS.md` ("Contracts that mislead" and the lists after it) gives cases that compile with no warning. The most common:

| Looks like | Actually | Write instead |
|---|---|---|
| `result ≡ Some LIMIT` in a pattern | `LIMIT` binds a new variable and matches any `Some` | `result ≡ Some types.LIMIT` |
| `Some 1u8`, `Some -1`, `Some 'a'` in a pattern | Each binds a variable | No suffix, sign or quotes in a pattern |
| `x∷[]`, `n+1` with no spaces | One variable name | Put spaces around operators |
| `--` anywhere in a clause | "A clause is AnTT: `--` starts a comment" | Avoid `--` in clauses |
| `a - b`, `a / b` | Truncated subtraction; division by 0 is 0 | Add the side condition |
| `requires { x.new … }` | Can make a contract empty | Use `.old` in preconditions |
| `result ≡ a` for cells | Clauses see nothing inside a `Cell`, `Mutex` or atomic, so any two are equal | Don't rely on equality of cells |
| `ensures io { … }` alone | Outside `main`, allows any IO | Add `always io` |
| `#[total]` on generic code | Holds only if the bounds' methods are total | Check the bounds' marks |
| `types.LIMIT` | Whatever the code defines now; editing the constant changes the claim | Read the constant too |
| `(s : types.S) → s.a < 256` | False: "A `u8` field may be any number" in a clause | State ranges explicitly |
| An `Allows.antt` entry naming `main` | Doesn't limit `main` | `limited_to` on `main` |

The docs' advice when the author isn't trusted: "No command prints what a clause resolves to … so if you don't trust its author, state what you need yourself" (`THREAT_MODEL_DETAILS.md`). For a program, that's the `refl` check in B.8.

## B.10 Summary

- Clauses are AnTT propositions over mathematical values: `ℕ`, `ℤ`, lists, models.
- `.now`, `.old` and `.new` describe references; `io.old`, `io.new` and `io.log` describe system calls.
- Most clauses desugar to one `spec`, a triple `partial` or `total_if` of allows, pre, run and post, and marks fill in its defaults. `spec rows`, `canceled`, `spec defaults` and `#[unconfined]` are the exceptions.
- Limits (`limited_to`, `Allows.antt`) say what a call may *do*. They are the only way to rule out the heap's abort. Nothing rules out a stack overflow.
- Goals have stable, readable names, and a proof is a record of answers.
- Read contracts as the logic does. When in doubt, state the claim yourself and prove it equal by `refl`.

## Further reading for Appendix B

- Rattle: `rattle/docs/GUIDE.md`; `rattle/docs/REFERENCE.md` ("Contracts", "Imports", "Each clause", "Invariants and models"); `rattle/compiler/proving/statements/README.md`; `rattle/library/core/README.md` ("Reading a contract"); `rattle/compiler/proving/derivation/README.md` ("Goals", "Answers", "What a goal knows"); `rattle/logic/generated/src/Prelude/Allowed.antt`; `rattle/docs/THREAT_MODEL_DETAILS.md` ("Contracts that mislead").
- Examples: `rattle/library/alloc/src/vec.rt`; `rattle/library/alloc/src/vec/raw_parts.rt`; `rattle/library/alloc/specs/Vec.antt`; `rattle/tests/programs/cat/src/main.rt` and `specs/Lib.antt`; `rattle/tests/programs/allowing/frugal/src/main.rt` and `proofs/Guarantee.antt`.
- Background: C. A. R. Hoare, "An axiomatic basis for computer programming" (1969); Bertrand Meyer's Design by Contract in Eiffel; the JML and ACSL specification languages, which use `\old` much as Rattle uses `.old`.
