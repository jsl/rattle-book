# Lesson 3. Reading a refused proof

<p class="pin">Uses Rattle 0.1.0-preview.1 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.1">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

When a proof is refused, Rattle prints a lot. Most of it is there for the hard cases, and usually you need only two or three lines. This lesson shows you which.

When you're done, you'll be able to:

- find the question that Rattle couldn't answer;
- use the numbers that it gives you;
- tell whether the code is wrong, the contract is wrong, or a fact is missing.

That last skill matters most when an agent wrote the code. "Make the proof pass" is a dangerous instruction, because there's often an easy way to do it that makes the program worse.

> **Follow along.** Make a package with `cargo-rattle new pages`, and give it the one-line `proofs/Lib.antt` from [Lesson 1](lesson01.md#get-rattle). The lesson shows only the parts that matter. The complete programs, with every `main`, are in [`lessons/refused`](https://github.com/jsl/rattle-book/tree/main/lessons/refused): `pages/` is a whole package, and each folder in `cases/` has the files that change.

## One refusal, from top to bottom

This function finds the point halfway between two numbers:

```rust,lesson=refused/cases/midpoint/src/main.rt
#[total]
fn midpoint(a: u32, b: u32) -> u32
    requires { a ≤ b }
    ensures lower { a ≤ result }
    ensures upper { result ≤ b }
{
    (a + b) / 2
}
```

```console,output=refused/midpoint
$ cargo-rattle prove
...
error: `midpoint` has goals that its tactic doesn't prove
...
      args : { a : ℕ; b : ℕ; }
      requires : ⟦a ≤ b⟧ where a = args.a, b = args.b
...
    goal overflow_add-result, line 7 : (args.a + args.b) < (2 ^ 32)
...
      -- The hypotheses hold, and the goal fails, ...
      -- = `2147483648`, `known.args.b` = `2147483648`
...
error: the theorem of `pages` failed, so nothing is proved
```

Read it in this order:

1. **The goal.** Find the lines that start with `goal`. This one asks whether `a + b` is less than 2³², on line 7.
2. **The numbers.** When Rattle finds a case that breaks the goal, it prints it. Here both numbers are about two billion, and their sum doesn't fit in a `u32`.
3. **What's known.** The lines above the goal, such as `args` and `requires`, are the facts that it had to work with. You need these only if the first two don't explain it.

> **If you've used a debugger:** a goal is like a breakpoint at the line that might go wrong. The facts above it are the variables, except that they describe every possible run at once.

This bug is a famous one. [Java's binary search had it for about nine years](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/), since the numbers have to be huge before it shows. The fix is to never add the two:

```rust,lesson=refused/cases/midpoint-fixed/src/main.rt
    a + (b - a) / 2
```

Now it's proved. (The contract is loose: a rival could return `a` every time. We're after the overflow here.) Rattle also checked that `b - a` can't go below zero. It knows that from the `requires`.

## What the goal's name tells you

A goal's name tells you what kind of question it is. These are the common ones:

| Goal | The question |
|---|---|
| `overflow_add-…`, `overflow_sub-…` | Does this arithmetic fit its type? |
| `cast-…` | Does this number still fit after changing its type? |
| `nonzero_div-…` | Could this divide by zero? |
| `in_bounds-…` | Is this position inside the list? |
| `NAME-requires` | Is the `requires` of the function `NAME` met here? |
| `returns`, `returns-clause-NAME` | Is the `ensures` true when we return? |
| `loop-…-init`, `loop-…-preserved` | Does a loop keep its invariant? ([Lesson 4](lesson04.md)) |
| `loop-…-smaller` | Does a `while` loop get closer to its end? |
| `invariant_of-…` | Does a value still meet its type's invariant? ([Lesson 6](lesson06.md)) |

The first four are about code that you wrote no contract for. Rattle asks them anyway.

## Three reasons for a refusal

Once you've found the goal, ask one question: **is it true?** Take the numbers that Rattle gives you and work the case out by hand. There are three possible answers.

### The code is wrong

How many pages do you need to show some items?

```rust,lesson=refused/cases/round-down/src/main.rt
fn last_page(items: u32, per_page: u32) -> u32
    requires { 0 < per_page }
    ensures { items ≤ result * per_page }
{
    items / per_page
}
```

```console,output=refused/round-down
    goal returns, line 6 : ⟦items ≤ result * per_page⟧ where ...
...
      -- `known.args.items` = `1`, `known.args.per_page` = `2`, ...
```

Try it: 1 item, with 2 to a page. `1 / 2` is 0 in whole numbers, so this says that we need no pages, and the item is never shown. The promise is one that we want, and the code breaks it. It has to round up.

The program's own example, 20 items with 10 to a page, works perfectly.

### The contract is wrong, or asks too little

```rust,lesson=refused/cases/share/src/main.rt
fn share(total: u32, people: u32) -> u32
    ensures { result * people ≤ total }
{
    total / people
}
```

```console,output=refused/share
    goal nonzero_div-result, line 5 : 0 < args.people
```

The code is what we want, but it can't work when there are no people. So either the function needs `requires { 0 < people }`, or it should return an `Option`. That's a decision about your program, as in [Lesson 2](lesson02.md#requires-is-a-job-for-the-caller), and not something to pick because it makes the error go away.

### Everything's right, but a fact is missing

This is the confusing one. An order of 100 or more has no fee:

```rust,lesson=refused/cases/fee/src/main.rt
#[total]
fn fee(amount: u32) -> u32
    ensures { result ≤ 5 }
{
    if amount < 100 { 5 } else { 0 }
}

#[total]
fn cost(amount: u32) -> u32
    requires { amount ≤ 1000 }
    ensures { result ≡ amount }
{
    if amount < 100 { amount } else { amount + fee(amount) }
}
```

`cost` calls `fee` only for 100 or more, when the fee is 0. So it always returns `amount`, just as it says. Still:

```console,output=refused/fee
error: `cost` has goals that its tactic doesn't prove
...
        fee : { result : ℕ; ensures : { value : ⟦result ≤ 5⟧ ...
...
    goal returns, line 13 : ⟦result ≡ amount⟧ where ...
```

The goal is true, and there are no numbers this time to say otherwise. Look at what's known about `fee`: its result is at most 5. **That's all.** Rattle doesn't look inside a function when it checks a caller. It reads only the contract, as you would.

So `fee` has to promise more:

```rust,lesson=refused/cases/fee-fixed/src/main.rt
fn fee(amount: u32) -> u32
    ensures small { amount < 100 → result ≡ 5 }
    ensures large { 100 ≤ amount → result ≡ 0 }
```

This feels strict at first, but it's what makes large programs possible. You can change the body of `fee` in any way that keeps its contract, and nothing that calls it needs to be checked again by you.

Loops are the other big source of missing facts, and they're the subject of Lesson 4.

## When the numbers don't help

Sometimes Rattle prints numbers that couldn't really happen, or none at all. Two things to know:

- **Numbers that look impossible** mean that a fact is missing. Rattle doesn't know that they're impossible, so ask what would tell it.
- **No numbers** means only that it couldn't decide. The goal may be true or false.

In both cases, go to the facts above the goal and ask: "Could I explain why this is true, using only what's written here?" If you can't, the fact you want to add is the missing one. If you can, the tactic needs help, and that's [Lesson 7](lesson07.md).

## The dangerous fixes

When you or an agent want a red proof to turn green, one of these will often work. Any of them can hide a bug:

| The change | What it really does |
|---|---|
| Weaken an `ensures` | Promise less |
| Add a `requires` | Serve fewer callers |
| Remove `#[total]` | Allow it to panic or run forever |
| Change a definition in `specs/` | Change what the promise means |

Sometimes one of them is the right fix, as with `share` above. But it's a decision for whoever owns the program. When an agent says "I fixed the proof", look first at whether it changed any of these four.

## Recap

- Find the `goal`, then the numbers, then the facts.
- Ask whether the goal is true.
- If it's false, the code or the contract is wrong. If it's true, a fact is missing.
- A caller sees only the contract of the function it calls.
- Weakening a contract can often make the error go away, so watch for it.

## Exercises

**1. First item.** Predict the goal's name before you run this. Then fix it. `&[u32]` is a borrowed list of numbers. In a contract, `items.now` is that list, and `length` counts its items.

```rust,lesson=refused/cases/first/src/main.rt
#[total]
fn first(items: &[u32]) -> u32
{
    items[0]
}
```

**2. Round up.** Fix `last_page`. Then try the easy answer, `items / per_page + 1`. Is it proved, and would you be happy with it?

**3. Review the fix.** You ask an agent to fix the proof of `last_page`. It comes back with this change, and the proof passes. What do you say?

```text
-    requires { 0 < per_page }
+    requires { 0 < per_page × items % per_page ≡ 0 }
```

## Solutions

<details>
<summary><strong>1. First item</strong></summary>

```console,output=refused/first
    goal in_bounds-items, line 4 : 0 < (length args.items.now)
```

The list might be empty. One fix is a `requires`:

```rust,lesson=refused/cases/first-fixed/src/main.rt
    requires { 0 < length items.now }
```

The other is to return an `Option<u32>`.

</details>

<details>
<summary><strong>2. Round up</strong></summary>

```rust,lesson=refused/pages/src/main.rt
    if items % per_page == 0 { items / per_page } else { items / per_page + 1 }
```

Adding 1 every time is refused, but not for the reason you might hope:

```console,output=refused/one-more
    goal overflow_add-result, line 6 : ((args.items / args.per_page) + 1) < (2 ^ 32)
```

Add a bound such as `requires { items ≤ 1000000 }`, and it's proved. But 20 items with 10 to a page then need 3 pages, and the last one is empty. So our contract was true, and it was also too weak. It has to say that there's no page to spare:

```rust,lesson=refused/cases/tight/src/main.rt
    ensures enough { items ≤ result * per_page }
    ensures no_spare { result * per_page < items + per_page }
```

</details>

<details>
<summary><strong>3. Review the fix</strong></summary>

No. It now works only when the items fill the last page exactly, which is the case that was never broken. The bug is still there, and it has become every caller's problem. The code was wrong, so the code should change.

</details>

## Where to go next

- [Lesson 4](lesson04.md) covers loops, where most missing facts come from.
- [Chapter 8](ch08.md) explains how Rattle turns code into goals.
- [Chapter 9](ch09.md) explains why a caller sees only the contract.
