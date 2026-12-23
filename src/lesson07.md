# Lesson 7. A proof by hand

<p class="pin">Uses Rattle 0.1.0-preview.2 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

Until now, one line has done all the proving: `use auto as default_tactic`. Sooner or later it gets stuck on something true. Then somebody has to write a proof, and today that will often be an agent.

You won't need this skill every day. But writing a few small proofs takes away the mystery, and it lets you tell a real proof from a strange one. When you're done, you'll be able to:

- prove a fact about every number or every list, by induction;
- use that fact to answer a goal that Rattle couldn't;
- recognize a separation-logic script, and say what it's for.

## Why "obvious" isn't enough

In [Level-up A](levelupa.md) we defined `plus` by cases on its first number. So `plus 0 n` is `n`, straight from the definition. What about `plus n 0`?

It's true, but the definition doesn't say so. To work out `plus n 0`, you'd need to know whether `n` is `zero` or `suc` of something, and we don't. Try to prove it with `same`, and it's refused. That's the open question here:

```antt,lesson=byhand/cases/zero-hole/specs/Lib.antt,try=open
plus-zero : (n : Nat) → Same (plus n 0) n
plus-zero zero = same
plus-zero (suc n) = ?goal
```

Read the first line as "for every number `n`, `plus n 0` is the same as `n`". The arrow is the one from function types, and that's no accident. "For every", "implies" and "function" are the same thing in AnTT. So this is a function. Give it a number, and it gives you a proof about that number.

We prove it as we'd write any function, by cases:

- For `zero`, both sides work out to `zero`, so `same` is enough.
- For `suc n`, press **Check proof** and look at the goal: `Same (plus (suc n) 0) (suc n)`. By the definition of `plus`, the left side is `suc (plus n 0)`. So we need to know that `plus n 0` is `n`, and then add 1 to both sides.

But `plus n 0` being `n` is what we're proving! We may use it, because this `n` is smaller. The function calls itself:

```antt,lesson=byhand/cases/zero/specs/Lib.antt,try=accepted
-- If two numbers are the same, so are the numbers after them.
next : {a b : Nat} → Same a b → Same (suc a) (suc b)
next same = same

plus-zero : (n : Nat) → Same (plus n 0) n
plus-zero zero = same
plus-zero (suc n) = next (plus-zero n)
```

`plus-zero n` proves it for the smaller number, and `next` adds 1 to both sides. That's a complete proof for every number there is.

This is **induction**, and you already know how it works, because it's recursion. The rule from Level-up A, that a call has to be on something smaller, is what makes it honest. Without it, you could prove anything by calling yourself forever.

> **If you know Haskell:** `Same` is `:~:`, and `same` is `Refl`. In Haskell, a proof like this could be `undefined`. Here it can't be, because every function is total.

## A fact about lists

Changing each item of a list doesn't change how many there are. The proof has the same shape, with a case for the empty list and a case for a first item and the rest:

```antt,lesson=byhand/cases/each/specs/Lib.antt,try=accepted
-- Changing each item doesn't change how many there are.
each-count : (f : Nat → Nat) (xs : List) → Same (count (each f xs)) (count xs)
each-count f empty = same
each-count f (add first rest) = next (each-count f rest)
```

So here's the recipe. **To prove a fact about a recursive function, follow the function.** Use the same cases, and where the function calls itself, let the proof call itself.

## Back in Rattle

For the rest of this lesson, make a package with `cargo-rattle new totals` and add a `specs` folder alongside the generated `proofs` folder. The [complete files](https://github.com/jsl/rattle-book/tree/main/lessons/byhand) are in the book's repository. The package has to be called `totals`, because its proofs use that name.

Two sales reports each come with a total that's already been checked. We want the total for both together:

```rust,lesson=byhand/totals/src/main.rt
#[total]
fn join_totals(a: &[u32], b: &[u32], sum_a: u32, sum_b: u32) -> u32
    requires first { sum_a ≡ specs.sum a.now }
    requires second { sum_b ≡ specs.sum b.now }
    requires fits { sum_a + sum_b < 2 ^ 32 }
    ensures { result ≡ specs.sum (a.now ++ b.now) }
{
    sum_a + sum_b
}
```

`specs.sum` is the function from Level-up A. Of course the answer is `sum_a + sum_b`. But:

```console,output=byhand/open
error: `join_totals` has goals that its tactic doesn't prove
...
    goal returns, line 8 : ⟦result ≡ specs.sum (a.now ++ b.now)⟧ where ...
```

Is it true? Yes. Is a fact missing? Also yes: that the sum of two joined lists is the sum of the first plus the sum of the second. Nobody has told Rattle that, and its tactics don't do induction by themselves.

So we prove it, following `sum`. This goes in `proofs/Lib.antt`:

```antt,lesson=byhand/cases/rule/proofs/Lib.antt
pub sum-append : (xs ys : List ℕ) → sum (xs ++ ys) ≡ sum xs + sum ys
sum-append [] ys = omega
sum-append (x ∷ xs) ys = grind (sum-append xs ys)
```

There are two new words, and both are tactics, which are programs that look for a proof:

- `omega` knows arithmetic with `+`, `-`, `<` and `≤`.
- `grind` tries many things: arithmetic, definitions, and any facts that you hand it. Here we hand it the smaller case, `sum-append xs ys`.

You choose the cases and the smaller call, and the tactic does the routine part.

If you aren't sure what a case needs, put a hole there, just as in the playground:

```console,output=byhand/hole
error: this hole needs `x + sum (xs ++ ys) ≡ x + sum xs + sum ys`
```

## Use the fact

There are two ways to use it. The first is to add it to the default tactic, so that it's tried on every goal. This takes the place of the line that you've used until now:

```antt,lesson=byhand/cases/rule/proofs/Lib.antt
from Rattle.core.specs.Lemmas.Auto use auto
```

```antt,lesson=byhand/cases/rule/proofs/Lib.antt
pub ruleset default_tactic = (auto, sum-append)
```

```console,output=byhand/rule
      Proved `totals` (5 steps, ...
```

The second is to keep the old line and answer that one goal, by name. The error message shows both the name and the import that it needs. `known` holds the facts that the error message listed above the goal:

```antt,lesson=byhand/totals/proofs/Lib.antt
from Rattle.totals.crate.needs use join_totals-returns-goal
```

```antt,lesson=byhand/totals/proofs/Lib.antt
pub join_totals-returns {𝓁} : join_totals-returns-goal {𝓁}
join_totals-returns known = grind (sum-append known.args.a.now known.args.b.now)
```

It says: use the fact, for exactly these two lists. The first way is shorter. The second is faster to check in a large program, and easier to follow when something goes wrong.

Before you prove a fact about lists or numbers, search the library for it. It's often there already. The library comes with the release, in `prove/source`, and most facts about lists are in one file. This finds the ones about `reverse`:

```console
$ cd rattle-x86_64-linux/prove/source/antt/lib/src
$ grep -n 'pub reverse' List.antt
```

The file's path is its import: `antt/lib/src/List.antt` is `std.List`.

## Can a wrong proof get through?

Suppose somebody writes the fact wrongly, and forgets the second list:

```antt,lesson=byhand/cases/false-lemma/proofs/Lib.antt
pub sum-append : (xs ys : List ℕ) → sum (xs ++ ys) ≡ sum xs
sum-append [] ys = omega
```

```console,output=byhand/false-lemma
error: `omega`: the goal does not follow from what it read. ...
```

It isn't true, so it can't be proved. This is why you can usually skip `proofs/` when you review. A mistake there makes the build fail. It can't make a false contract pass, as long as the checker itself is right. [Lesson 9](lesson09.md) says more about that condition.

What you can't skip is `specs/`. Those are definitions, and they say what your contracts mean.

## Separation logic, in one page

Everything so far has been about safe code. Some code in the standard library works with memory directly, through raw pointers, and the default tactic doesn't handle it. It's proved in **separation logic**, whose statements say what you *own*.

This small program is from Rattle's own tests. It writes a 7 into memory through one pointer and reads it back through another:

```rust,quoted=rattle/tests/programs/operations/src/main.rt
fn main() -> u8
    ensures { result ≡ 7 }
{
    let mut byte: u8 = 0;
    let start = &raw mut byte;
    unsafe {
        let address = addr(start);
        store(with_addr(start, address), 7);
        load(start)
    }
}
```

These are some of the steps of its proof:

```antt,quoted=rattle/tests/programs/operations/proofs/Lib.antt
          _ ← reserving "byte" "storage" refl
          is_place ← learn [ "byte" ] (room_place _ _)
          storing "byte" refl itself
...
          storing "byte" refl (points_room _ _ _)
          past_copies refl
          loading _ _ "byte" refl itself
          releasing "byte" "storage" refl (mono (points_room _ _ _) itself)
          returning refl
```

You don't have to be able to write this. Read it as a story that follows the program, line by line:

| Step | What happens |
|---|---|
| `reserving "byte"` | We're given a place in memory, and call our right to use it `"byte"` |
| `storing "byte"` | We put a value there. We may, because we own `"byte"` |
| `loading … "byte"` | We read it. We know what's there, because nobody else could have changed it |
| `releasing "byte"` | We give the place back, and can't use it anymore |

The names in quotes are permissions. If the program read the byte after giving it back, there'd be no `"byte"` to load from, and the proof would stop there. That's how a bug like use-after-free is ruled out.

In Rattle, ordinary code is checked with the same logic, and the compiler writes the script. [Chapter 9](ch09.md) explains how it works.

## Recap

- To prove something for every number or list, handle each case, and call the proof on the smaller part.
- Follow the cases of the function that the fact is about.
- You pick the cases, and `omega` or `grind` does the routine part.
- A false fact can't be proved, so proofs need less review than specifications.
- A separation-logic script follows the program and keeps track of permissions.

## Exercises

**1. Fill the holes.** Do this one without looking back:

```antt,lesson=byhand/cases/each-hole/specs/Lib.antt,try=open
each-count : (f : Nat → Nat) (xs : List) → Same (count (each f xs)) (count xs)
each-count f empty = ?start
each-count f (add first rest) = ?step
```

**2. What's the fact?** A function doubles every item of a list, and its contract says that the sum doubles too. The goal is `sum (each double xs) ≡ double (sum xs)`. Which cases does the proof need, and what's the smaller call?

**3. Review a proof.** An agent's change adds 200 lines to `proofs/`, and two lines to `specs/`. Where do you spend your time?

## Solutions

<details>
<summary><strong>1. Fill the holes</strong></summary>

`?start` is `same`, and `?step` is `next (each-count f rest)`. For the empty list, both counts are 0. Otherwise, both are one more than the count of the rest.

</details>

<details>
<summary><strong>2. What's the fact?</strong></summary>

Follow `each` and `sum`, which both go through the list. The cases are `[]` and `x ∷ xs`, and the smaller call is on `xs`. In the second case, the arithmetic is that `double x + double (sum xs)` equals `double (x + sum xs)`, which `omega` can do.

</details>

<details>
<summary><strong>3. Review a proof</strong></summary>

On the two lines in `specs/`, and on any contract that changed. If the 200 lines are wrong, the build fails. If the two lines are wrong, everything may still pass, and mean something else.

</details>

## Where to go next

- [Lesson 8](lesson08.md) puts all of this together.
- [Chapter 13](ch13.md) explains how a program can be a proof.
- [Chapter 9](ch09.md) covers separation logic, and [Chapter 2](ch02.md) what a program means in the first place.

<footer class="license">

The separation-logic program and its proof are quoted from [Rattle's tests](https://github.com/anthropics/rattle/tree/main/rattle/tests/programs/operations), copyright 2026 Anthropic PBC, under the Apache License 2.0.

</footer>
