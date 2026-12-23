# Lesson 4. Loops and invariants

<p class="pin">Uses Rattle 0.1.0-preview.2 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

In this lesson you'll prove that a loop does what a recursive function says. An AI agent will often write this part for you. It's worth doing yourself a few times, because then you can tell whether a refused proof means a wrong program or just a missing fact.

When you're done, you'll be able to:

- say what a loop computes, as a pure function;
- write the loop's invariant;
- tell from a refused proof which part of the invariant is wrong.

<details>
<summary><strong>Starting here?</strong> What you need from the earlier lessons</summary>

[Lesson 1](lesson01.md) shows how to install Rattle, and what a proof does and doesn't tell you.

Three things about contracts:

- `ensures { … }` is what a function promises. `result` is its return value, and `≡` means "equals".
- `#[total]` says that the function never panics and always returns. `#[unconfined]` lets `main` print.
- For a borrowed argument `xs`, `xs.now` is the value that it points to. A slice's value is a list.

</details>

## Say what you want

Some sensor readings come in, and we want to know how many are above a limit. Make a package:

```console
$ cargo-rattle new spikes
$ cd spikes
$ mkdir specs
```

Before the loop, write down what the answer *is*. That goes in `specs/Lib.antt`, in AnTT:

```antt,lesson=loops/spikes/specs/Lib.antt
from Prim.Native.Nat use ℕ
from RattleGenerated.Prelude use List, [], ◌∷◌, ◌+◌
from native.Bool use ltb
from std.Bool use cond

abbrev pub above : ℕ → List ℕ → ℕ
above _ [] = 0
above limit (x ∷ rest) = cond (ltb limit x) 1 0 + above limit rest
```

The first four lines are imports. The last three are the specification:

- An empty list has no readings above the limit.
- Otherwise, count 1 if the first reading `x` is above the limit and 0 if not, then add the count for the rest. `cond` is an `if`, and `ltb limit x` asks whether `limit < x`.

> **If you know Haskell:** this is `above limit = length . filter (> limit)`, written as one recursion. `∷` is `:`.
>
> **If you know Python, Java or Kotlin:** this is `sum(1 for x in readings if x > limit)`, written as a function that handles the first item and calls itself on the rest.
>
> **If you know Rust:** this is `readings.iter().filter(|x| **x > limit).count()`. It never runs, so its speed doesn't matter.

## Write the loop

The real function goes in `src/main.rt`. It's an ordinary loop with a mutable counter:

```rust,lesson=loops/spikes/src/main.rt
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≡ specs.above limit readings.now }
{
    let mut count = 0;
    for &x in readings {
        if x > limit {
            count += 1;
        }
    }
    count
}

#[unconfined]
fn main() {
    let readings = [3, 9, 4, 12, 7];
    println!("{} readings are above 5.", count_above(&readings, 5));
}
```

The generated `proofs/Lib.antt` turns on the default tactic, which tries to prove each goal for us:

```antt,lesson=loops/spikes/proofs/Lib.antt
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

Before you run it, remember that **preview 2 skips bounds and overflow checks in unproved code**. An out-of-bounds index can silently give you a value instead of stopping the program.

Run it with `cargo-rattle run`, which builds and runs the program *without* proving anything. It prints `3 readings are above 5.` That's right for these five readings. Now ask about all of them.

## Watch the proof fail

```console,output=loops/no-invariant
$ cargo-rattle prove
...
error: `count_above` has goals that its tactic doesn't prove
...
      -- each loop's invariant is ⊤ until Invariants.antt gives these
...
    goal overflow_add-count, line 8 : (loop-x.count + 1) < (address_space target)
...
    goal returns, line 11 : ⟦result ≡ specs.above limit readings.now⟧ where readings = args.readings, limit = args.limit, result = loop-x.count
...
error: the theorem of `spikes` failed, so nothing is proved
```

The real output is much longer. Most of it lists what the checker knows at each point. Look for the lines that start with `goal`, since those are the questions it couldn't answer:

- **`overflow_add-count`**: does `count + 1` fit in a `usize`?
- **`returns`**: is the final `count` the number that the specification gives?

Both look obviously true, so why can't it tell? The line about `⊤` explains it. A loop can run any number of times, so the checker doesn't follow it round. It only knows what you tell it is true on *every* turn. So far that's `⊤`, the statement that is always true, which says nothing. As far as the checker knows, `count` could be anything.

The fact you need to give it is called the loop's **invariant**.

## Find the invariant

Here's the loop at work on our five readings, with a limit of 5. "Still to count" is what the specification gives for the readings that are left.

| Readings left | `count` | Still to count | Total |
|---|---|---|---|
| 3, 9, 4, 12, 7 | 0 | 3 | 3 |
| 9, 4, 12, 7 | 0 | 3 | 3 |
| 4, 12, 7 | 1 | 2 | 3 |
| 12, 7 | 1 | 2 | 3 |
| 7 | 2 | 1 | 3 |
| none | 3 | 0 | 3 |

`count` changes and the readings run out, but the total stays the same. That's the invariant:

> what I've counted + what's left to count = the answer for the whole list

This pattern works for many loops that build up a result, so it's a good first guess.

> **If you know Haskell:** it's the fact you'd prove about a helper with an accumulator, `go count rest = count + above limit rest`. The loop is `go`, and `count` is the accumulator.

Now write it in `proofs/Invariants.antt`:

```antt,lesson=loops/cases/half-invariant/proofs/Invariants.antt
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.spikes.crate.given use count_above-given
from Rattle.spikes.specs use above
from Prim.Native.Nat use ℕ, ◌+◌, ◌≤◌
from native.List use length
from std.Path use ◌≡◌

abbrev pub count_above {𝓁} : count_above-given {𝓁, _}
count_above = record {
  loop-x = λ now. (now.count + above now.limit now.x-iterator ≡ above now.limit now.readings.now);
}
```

Everything above `record` is boilerplate that you can copy. For another program, change these names: the package (`spikes`), the function (`count_above`, also in `count_above-given`) and the definitions that you use from `specs` (`above`). `◌+◌` is how you import the operator `+`. The line that matters is `loop-x`:

- `loop-x` is the loop's name, taken from its variable `x`.
- `λ now. …` is a function, like `\now -> …` or `|now| …`. `now` holds the variables at the start of a turn.
- `now.x-iterator` is the list of readings that are left.
- `now.readings.now` is the whole list. The first `now` is the state, and the second reads through the borrow.

## One goal left

```console,output=loops/half-invariant
$ cargo-rattle prove
...
    goal overflow_add-count, line 8 : (loop-x.count + 1) < (address_space target)
...
error: the theorem of `spikes` failed, so nothing is proved
```

The `returns` goal is gone, so the checker now agrees that the answer is right. It still can't see that `count + 1` fits.

You know why it fits: `count` can't be more than the number of readings. But the invariant never says so, and the checker uses only what's written there. Add a second fact, joined with `×`, which means "and":

```antt,lesson=loops/spikes/proofs/Invariants.antt
  loop-x = λ now. (now.count + above now.limit now.x-iterator ≡ above now.limit now.readings.now) × (now.count + length now.x-iterator ≤ length now.readings.now);
```

It has the same shape as the first: what I've counted, plus how many are left, is at most the whole length.

```console,output=loops/spikes
$ cargo-rattle prove
...
      Proved `spikes` (5 steps, ...
        Made the proved program target/prove/bin/spikes
...
```

The function is now proved for every slice and every limit, including the empty slice.

## Break it on purpose

A proof is only useful if it refuses wrong programs. Break this one in two ways and see what the checker says.

**Start from the wrong place.** Change `let mut count = 0` to `let mut count = 1`:

```console,output=loops/bad-start
    goal loop-x-init, line 6 : ...
```

The invariant isn't true when the loop starts.

**Take a wrong step.** Put the `0` back, and change `x > limit` to `x >= limit`:

```console,output=loops/off-by-one
    goal loop-x-preserved, line 6 : ...
```

The invariant is true at the start of a turn, but not at the end of it. Now run this broken version with `cargo-rattle run`. It still prints `3 readings are above 5.`, because none of our readings is exactly 5. The test passes and the proof doesn't.

So a loop's goals ask up to three questions about its invariant, and the goal's name tells you where to look:

| Goal | Question | If it fails, look at |
|---|---|---|
| `loop-x-init` | Is it true before the first turn? | The starting values |
| `loop-x-preserved` | Does each turn keep it true? | The loop's body, or a missing fact |
| Anything else, such as `returns` or `overflow_…` | Does it say enough to be useful? | The invariant: it may be true but too weak |

A failed goal doesn't always mean that the code is wrong. Our first invariant was true and the code was right. The checker just needed one more fact.

> **If you know Haskell:** the first two questions are the base case and the step of an induction. The invariant is the induction hypothesis.

## Recap

- The specification says what the answer is. The loop says how to compute it.
- The checker knows nothing about a loop except its invariant.
- For a loop that builds up a result, try *done so far + still to do = the whole answer*.
- Add the bounds you rely on, even when they seem obvious.
- `init`, `preserved` and the other goals tell you which part to fix.

## Exercises

Start each one from the finished `spikes` package.

**1. Count the others.** Write `count_at_most`, which counts the readings that are *not* above the limit. Change the specification first, then the loop, then the invariant.

**2. Add them up.** Write `total`, which returns the sum of the readings as a `u32`. A sum can be too big for a `u32`, so the function needs a `requires`. What should it say, and do you still need a second fact in the invariant?

**3. Review a contract.** An AI agent offers you this contract for `count_above`, and says that it's proved:

```rust,excerpt
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≤ length readings.now }
```

Write the shortest wrong function that meets it.

**4. Review a specification.** The agent tries again. The contract is now the one from this lesson, `ensures { result ≡ specs.above limit readings.now }`, and the proof passes. But the program prints `2 readings are above 5.` The loop's test is `x < limit`. Where is the mistake, and why didn't the proof catch it?

## Solutions

<details>
<summary><strong>1. Count the others</strong></summary>

Swap the 1 and the 0 in the specification:

```antt,lesson=loops/cases/at-most/specs/Lib.antt
abbrev pub at_most : ℕ → List ℕ → ℕ
at_most _ [] = 0
at_most limit (x ∷ rest) = cond (ltb limit x) 0 1 + at_most limit rest
```

In the loop, test `x <= limit`. The invariant keeps its shape, with `at_most` for `above`:

```antt,lesson=loops/cases/at-most/proofs/Invariants.antt
from RattleGenerated.Prelude use ThisTarget
mod invariants ⦃this_target : ThisTarget⦄ where

from Rattle.spikes.crate.given use count_at_most-given
from Rattle.spikes.specs use at_most
from Prim.Native.Nat use ℕ, ◌+◌, ◌≤◌
from native.List use length
from std.Path use ◌≡◌

abbrev pub count_at_most {𝓁} : count_at_most-given {𝓁, _}
count_at_most = record {
  loop-x = λ now. (now.count + at_most now.limit now.x-iterator ≡ at_most now.limit now.readings.now) × (now.count + length now.x-iterator ≤ length now.readings.now);
}
```

</details>

<details>
<summary><strong>2. Add them up</strong></summary>

```antt,lesson=loops/cases/total/specs/Lib.antt
abbrev pub sum : List ℕ → ℕ
sum [] = 0
sum (x ∷ rest) = x + sum rest
```

```rust,lesson=loops/cases/total/src/main.rt
#[total]
fn total(readings: &[u32]) -> u32
    requires { specs.sum readings.now < 2 ^ 32 }
    ensures { result ≡ specs.sum readings.now }
{
    let mut so_far = 0;
    for &x in readings {
        so_far += x;
    }
    so_far
}
```

```antt,lesson=loops/cases/total/proofs/Invariants.antt
  loop-x = λ now. now.so_far + sum now.x-iterator ≡ sum now.readings.now;
```

One fact is enough this time. The invariant says that `so_far` plus the rest is the whole sum, and the `requires` says that the whole sum fits. So every step along the way fits too.

</details>

<details>
<summary><strong>3. Review a contract</strong></summary>

```rust,lesson=loops/cases/weak-contract/src/main.rt
#[total]
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≤ length readings.now }
{
    0
}
```

Rattle proves it. (Delete `proofs/Invariants.antt` first, since there's no loop left to describe.) Zero is never more than the length, and that's all the contract asks. "Proved" tells you that the code meets its contract, not that the contract says what you want.

</details>

<details>
<summary><strong>4. Review a specification</strong></summary>

The mistake is in `specs/Lib.antt`, which has the comparison backward:

```antt,lesson=loops/cases/wrong-spec/specs/Lib.antt
above limit (x ∷ rest) = cond (ltb x limit) 1 0 + above limit rest
```

The code and the specification are wrong in the same way, so they agree, and agreement is all a proof checks. Reading the contract wasn't enough here. You also have to read the definitions that it uses.

</details>

## Where to go next

- [Chapter 8](ch08.md) explains where goals come from and what the rest of that long output says.
- [Chapter 10](ch10.md) explains why this `for` loop needed nothing more to be `#[total]`, and what a `while` loop needs.
- [Appendix B](appB.md) lists the notation.

<footer class="license">

This lesson adapts the `spikes` example from [Your first proof in Rattle](https://github.com/rattle-foundation/rattle/blob/main/rattle/docs/FIRST-PROOF.md), section 5, under the Apache License 2.0. The explanation, broken programs and exercises are new.

</footer>
