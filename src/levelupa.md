# Level-up A. Thinking in functions

<p class="pin">Uses Rattle 0.1.0-preview.2 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

In [Lesson 1](lesson01.md) you said what a function should do with one line, `result + amount ≡ balance`. Most programs need more than a line. You'll want to say things like "the total of all the items", and for that you write a small function in **AnTT**, the language of Rattle's specifications and proofs.

This level-up is for you if you mostly write loops and change variables. When you're done, you'll be able to:

- write a function by cases, with no loops and no changing variables;
- describe your own types, and handle every case of them;
- use one of these functions in a contract.

> **If you know Haskell:** you know these ideas already. Skim the code for the syntax, and stop at [Total, or refused](#total-or-refused), which is different.

## No installation needed

Under some of the examples you'll see a link, **Try this proof**. It opens the example in the AnTT playground, which runs the checker in your browser. The first check downloads about 10 MB.

The playground has no libraries, so we'll build everything from nothing. That's a good way to learn it, and later you'll get the same things ready-made.

## Values that don't change

Here's a complete AnTT file:

```antt,lesson=functions/cases/numbers/specs/Lib.antt,try=accepted
data Nat : Type 0 where
  zero : Nat
  suc : Nat → Nat

abbrev plus : Nat → Nat → Nat
plus zero m = m
plus (suc n) m = suc (plus n m)

abbrev double : Nat → Nat
double n = plus n n

data Same {A : Type 0} (x : A) : A → Type 0 where
  same : Same x x

check-double : Same (double 4) 8
check-double = same
```

Start with the shortest function, `double`:

- `double : Nat → Nat` is its type. It takes a natural number (0, 1, 2 and so on) and gives one back.
- `double n = plus n n` says what it is. We write `plus n n` where many languages write `plus(n, n)`.
- `abbrev` says that the checker may look inside the definition. We'll put it on every function here.

`plus : Nat → Nat → Nat` takes two numbers and gives one. The last type is the result, and the ones before it are the arguments.

There's no `return`, and nothing happens in steps. `double n` **is** `plus n n`, the way that a formula in a spreadsheet is its value. You can always replace one with the other.

That's why specifications are written this way. To understand a function that changes variables, you have to follow it in time. To understand this one, you only have to read it.

## Your own types

`data Nat` describes the natural numbers by listing every way to make one:

- `zero` is a number;
- if `n` is a number, `suc n` is the next one. (`suc` is short for "successor".)

So 2 is `suc (suc zero)`, and AnTT lets you write it as `2`.

`plus` then handles each case, one per line. Follow it for `plus 2 3`:

```text
plus (suc (suc zero)) 3
suc (plus (suc zero) 3)
suc (suc (plus zero 3))
suc (suc 3)
```

That's 5. Each step moves one `suc` outside, until the first number runs out. Calling yourself on something smaller is called **recursion**, and it does the work of a loop.

> **If you know Python, Java or Kotlin:** `data` is like an enum whose cases can hold values, or a sealed class. Each line of `plus` is a branch of a `match` or a `when`.
>
> **If you know Rust:** `data` is `enum`, and each line of `plus` is a `match` arm.

## A test that the compiler runs

The `data Same` line has some syntax that you won't need to write. `Type 0` is the type of ordinary types, and an argument in `{ }` is one that AnTT works out for you. What matters is how to use it.

`Same a b` is the statement that `a` and `b` are the same. There's just one way to show it, `same`, and it works only if both sides come out equal.

So `check-double` states that `double 4` is 8, and `same` proves it. Change the 8 to a 9, and it's refused:

```console,output=functions/wrong-check
...
      computed as far as they go, the two indices are `8` (the constructor's) and `9` (the expected type's)
```

It's a unit test that runs whenever the file is checked. Write a few for every specification, because they catch the mistakes that a proof can't: a definition that isn't what you meant.

## Lists

A list is either empty, or an item added to the front of another list. So there are two cases again:

```antt,lesson=functions/cases/lists/specs/Lib.antt,try=accepted
data List : Type 0 where
  empty : List
  add : Nat → List → List
```

Every function on lists can follow the same plan: say what to do with an empty list, then say what to do with a first item and the rest.

```antt,lesson=functions/cases/lists/specs/Lib.antt
abbrev count : List → Nat
count empty = 0
count (add first rest) = suc (count rest)

abbrev sum : List → Nat
sum empty = 0
sum (add first rest) = plus first (sum rest)
```

Read the last line aloud: "the sum of a list with a first item is that item, plus the sum of the rest." It's a definition of what a sum *is*. When you write one of these, trust that the call on the rest is right, and think only about the first item.

## Functions that take functions

What if you want to change every item? You could write one function that adds 1 to each, another that doubles each, and so on. Instead, pass in the change that you want:

```antt,lesson=functions/cases/lists/specs/Lib.antt
abbrev each : (Nat → Nat) → List → List
each f empty = empty
each f (add first rest) = add (f first) (each f rest)
```

The first argument, `f`, is itself a function from numbers to numbers. If `three` is a list of three numbers, `each suc three` adds 1 to every item, and `each double three` doubles them.

The list isn't changed. `each` gives you a new one, and the old one is still there. That's what lets a contract talk about both, as in "every price in the new list is double the one in the old list".

> **If you know Python, Java or Kotlin:** `each` is `map`.

## Total, or refused

AnTT has two rules that most languages don't. They're what make its functions safe to use in a proof.

**Cover every case.** Leave out `count empty = 0`, and the file is refused:

```console,output=functions/missing-case
error: no clause covers the case `count empty`, and its index equations do not rule it out; write the clause `count empty = …`
```

**Always finish.** A recursive call has to be on a smaller part of what you were given. If `count` calls itself on the whole list again, it would never end, so it's refused too:

```console,output=functions/endless
...
      the call `count (add first rest)` is not structural: ...
```

A function that follows both rules is called **total**. It gives an answer for every input. If it didn't, "the sum of this list" might not mean anything, and neither would a contract that mentions it.

> **If you know Haskell:** there's no `undefined`, no incomplete match and no infinite loop. `head []` can't be written, so you return an `Option`, which is `Maybe`.

## The same thing in Rattle

In a Rattle package, numbers and lists are ready-made, with shorter names:

| In the playground | In a Rattle specification |
|---|---|
| `Nat` | `ℕ` |
| `plus a b` | `a + b` |
| `List` | `List ℕ` |
| `empty` | `[]` |
| `add first rest` | `first ∷ rest` |
| `Same a b`, `same` | `a ≡ b`, `refl` |

Specifications live in `specs/Lib.antt`. This one has a shop's shipping rule, and some of the functions from above:

```antt,lesson=functions/warmup/specs/Lib.antt
abbrev pub shipping : ℕ → ℕ
shipping total = cond (ltb total 50) 5 0

abbrev pub sum : List ℕ → ℕ
sum [] = 0
sum (x ∷ rest) = x + sum rest

abbrev pub each : (ℕ → ℕ) → List ℕ → List ℕ
each f [] = []
each f (x ∷ rest) = f x ∷ each f rest

abbrev pub keep : (ℕ → Bool) → List ℕ → List ℕ
keep test [] = []
keep test (x ∷ rest) = cond (test x) (x ∷ keep test rest) (keep test rest)
```

`pub` lets your program use them. `cond` is an `if` that gives back a value, and `ltb total 50` asks whether `total` is less than 50. So shipping costs 5 for an order under 50, and is free otherwise.

`λ x. …` is a function with no name, like `lambda x: …` or `x -> …`. This check keeps the numbers that are above 5:

```antt,lesson=functions/warmup/specs/Lib.antt
keep-check : keep (λ x. ltb 5 x) [ 3, 9, 4, 12 ] ≡ [ 9, 12 ]
keep-check = refl
```

Now a contract can use the rule by name:

```rust,lesson=functions/warmup/src/main.rt
#[total]
fn shipping(total: u32) -> u32
    ensures { result ≡ specs.shipping total }
{
    if total < 50 { 5 } else { 0 }
}
```

The two look almost alike, and for a rule this small that's normal. The specification earns its keep when the code gets complicated and the rule doesn't. In [Lesson 4](lesson04.md), a loop with a counter is proved against a three-line function like `sum`.

A specification file needs `from … use …` lines at the top for the names that it uses. The full file is in [`lessons/functions`](https://github.com/jsl/rattle-book/tree/main/lessons/functions) in the book's repository.

## Recap

- A specification says what the answer is. It doesn't change anything, so there's nothing to follow in time.
- `data` lists every way to make a value, and a function handles each one.
- For a list, say what to do with the empty list, then with a first item and the rest.
- Every function covers all cases and always finishes.
- Check a definition with a few examples before you rely on it.

## Exercises

**1. Join two lists.** Replace the two holes, `?done` and `?step`. Press **Check proof** first to see what each one needs.

```antt,lesson=functions/cases/join-start/specs/Lib.antt,try=open
-- All of xs, then all of ys.
abbrev join : List → List → List
join empty ys = ?done
join (add first rest) ys = ?step
```

**2. Price a plan.** Your own types work the same way. Fill in the price of each plan. The file also defines `times a b`, which multiplies.

```antt,lesson=functions/cases/plans-start/specs/Lib.antt,try=open
data Plan : Type 0 where
  Free : Plan
  Team : Nat → Plan

-- A free plan costs nothing. A team pays 8 for each seat.
abbrev price : Plan → Nat
price Free = ?free
price (Team seats) = ?team
```

**3. Play the rival.** A colleague specifies sorting with one rule: "the result has the same `count` as the input". Name a wrong function that meets it. What else should the specification say?

## Solutions

<details>
<summary><strong>1. Join two lists</strong></summary>

```antt,lesson=functions/cases/join/specs/Lib.antt,try=accepted
abbrev join : List → List → List
join empty ys = ys
join (add first rest) ys = add first (join rest ys)
```

If the first list is empty, the answer is the second list. Otherwise, the answer starts with the first item, and the rest is a smaller join. In Rattle, `join xs ys` is written `xs ++ ys`.

</details>

<details>
<summary><strong>2. Price a plan</strong></summary>

```antt,lesson=functions/cases/plans/specs/Lib.antt,try=accepted
abbrev price : Plan → Nat
price Free = 0
price (Team seats) = times seats 8
```

If you add a third plan later and forget to price it, the file is refused until you do.

</details>

<details>
<summary><strong>3. Play the rival</strong></summary>

Return the input unchanged, or a list with that many zeros. A sorting function has to promise two things: the result is in order, and it has exactly the same items as the input. People often forget the second.

</details>

## Where to go next

- If you haven't used a language with ownership, read [Level-up B](levelupb.md). If you know Rust, look at [its section on values that can't be dropped](levelupb.md#values-that-you-cant-ignore).
- Otherwise, go on to [Lesson 2](lesson02.md).
- [Chapter 13](ch13.md) explains what AnTT is underneath.
