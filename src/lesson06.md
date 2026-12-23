# Lesson 6. Types with invariants and models

<p class="pin">Uses Rattle 0.1.0-preview.1 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.1">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

A theater has 200 seats. However the program works, it should never sell 201 tickets. You could promise that in the contract of every function that sells, cancels, or moves a ticket, and hope that nobody forgets one. Or you could make it true of the type.

When you're done, you'll be able to:

- write a rule that every value of a type has to follow;
- see which code has to keep the rule, and which can rely on it;
- hide a type's insides, so that contracts say only what matters.

> **Follow along.** Make a package with `cargo-rattle new seats`, and give it the one-line `proofs/Lib.antt` from [Lesson 1](lesson01.md#get-rattle). The lesson shows only the parts that matter. The complete programs, with every `main`, are in [`lessons/types`](https://github.com/jsl/rattle-book/tree/main/lessons/types): `seats/` is a whole package, and each folder in `cases/` has the files that change.

## A rule on the type

```rust,lesson=types/seats/src/main.rt
#[derive(Drop)]
struct Seats {
    sold: u32,
    total: u32,
    ghost not_oversold: { sold ≤ total },
}
```

The last line is the rule. It's called an **invariant**, like the fact about a loop in [Lesson 4](lesson04.md), because it's true of every finished value. A function may break it for a moment while it changes the fields, but has to restore it before anyone else uses the value. `ghost` means that it's there only for the proof. It takes up no memory and doesn't exist when the program runs.

The rule works in two directions:

- Code that **makes or changes** a `Seats` has to prove it.
- Code that **has** a `Seats` can rely on it.

Here's what relying on it looks like. This function goes inside a block, `impl Seats { … }`, which holds the functions that belong to a type:

```rust,lesson=types/seats/src/main.rt
    #[total]
    fn left(&self) -> u32
        ensures { result + self.now.sold ≡ self.now.total }
    {
        self.total - self.sold
    }
```

`self` is the value that the method is called on, as in Python. The subtraction could go below zero if `sold` were larger than `total`. But it can't be, and Rattle knows that from the type, with no `requires`. Without the invariant, the same function is refused:

```console,output=types/no-invariant
    goal overflow_sub-result, line 12 : args.self.now.sold ≤ args.self.now.total
```

> **If you know Java or Kotlin:** it's like checking `sold <= total` in the constructor and every setter, except that it's checked once, when you build, for all of them. **If you know Haskell:** it's what you'd hope for from a smart constructor, and here the compiler makes sure of it.

## The rule catches mistakes

Selling a ticket changes `sold`, so it has to keep the rule. Suppose `sell` forgets to check whether there's a seat left:

```rust,lesson=types/cases/oversell/src/main.rt
        self.sold += 1;
```

```console,output=types/oversell
    goal invariant_of-self, line 21 : Seats-invariant-as-written { sold = args.self.old.sold + 1; total = args.self.old.total; }
      -- the invariant of `Seats` is ⟦not_oversold : sold ≤ total⟧
```

The goal's name starts with `invariant_of`, and the line below it repeats the rule. Notice that no contract mentions overselling. The type does it for every function at once, including the ones that an agent adds next year.

This version checks first:

```rust,lesson=types/seats/src/main.rt
    #[total]
    fn sell(&mut self) -> bool
        ensures sold { result ≡ true → self.new.sold ≡ self.old.sold + 1 }
        ensures full { result ≡ false → self.new.sold ≡ self.old.sold × self.old.sold ≡ self.old.total }
        ensures total { self.new.total ≡ self.old.total }
    {
        if self.sold < self.total {
            self.sold += 1;
            true
        } else {
            false
        }
    }
```

An invariant doesn't replace a contract. The invariant says that every `Seats` makes sense by itself. The contract says how one becomes the next.

## A model: what the type means

Those contracts mention `sold` and `total`. Do callers care? What they want to know is how many seats are left.

A **model** says what a type looks like from outside. Here, it's a single number. (The file starts with `use std::marker::Model;` to bring in the name.)

```rust,lesson=types/cases/model/src/main.rt
impl Model for Seats {
    ghost Value = { ℕ };
    ghost Seats = { λ sold total. total - sold };
}
```

The first line says that a `Seats` is seen as a natural number, and the second says which one, from the two fields. The contracts then talk about that number:

```rust,lesson=types/cases/model/src/main.rt
    #[total]
    fn new(total: u32) -> Seats
        ensures { result ≡ total }
    {
        Seats { sold: 0, total }
    }

    #[total]
    fn sell(&mut self) -> bool
        ensures sold { result ≡ true → self.new + 1 ≡ self.old }
        ensures full { result ≡ false → self.new ≡ 0 × self.old ≡ 0 }
```

It's shorter, and it's closer to what we mean: selling a ticket leaves one seat fewer, and it fails only when there are none.

You can also change the inside now. This version stores only the seats that are left:

```rust,lesson=types/cases/model-left/src/main.rt
struct Seats {
    left: u32,
}

impl Model for Seats {
    ghost Value = { ℕ };
    ghost Seats = { λ left. left };
}
```

Its functions have **exactly the same contracts**. Code that uses `Seats` doesn't change, and neither does its proof.

You've been using models all along. A `Vec` is really a pointer, a length and some spare room, and contracts see just a list.

## Review a model like a contract

A model is a definition, and it decides what every contract of the type means. So it needs the same care, and [the fourth question](lesson01.md#four-questions-to-ask) applies: what do its words mean?

Our model hides `sold` and `total`. That's fine if nobody needs them, but it also means that no contract can mention them. If `sell` quietly changed the size of the theater, a caller couldn't tell from the contract. **What a model leaves out, no contract can promise.** Ask whether the hidden parts matter to anyone.

## Recap

- An invariant is a rule that every value of a type follows.
- Code that changes the value proves it, and code that has the value relies on it.
- A model says what a type looks like in contracts, and hides the rest.
- Behind the same model, you can change the inside freely.
- Check what a model hides.

## Exercises

**1. A percentage.** Make a type `Percent` that holds a `u8` from 0 to 100, and a function `new` that returns an `Option<Percent>`. Where does the check happen, and where is it no longer needed?

**2. The shrinking theater.** Remove the clause named `total` from the first version of `sell`. Find a wrong body that's still proved, and that keeps the invariant.

**3. Choose the invariant.** What rule would you put on each of these?

- A date range with a `start` and an `end`.
- A shopping basket that stores its items and also their total price.
- A user account with `is_admin` and `is_suspended`.

## Solutions

<details>
<summary><strong>1. A percentage</strong></summary>

```rust,lesson=types/cases/percent/src/main.rt
#[derive(Drop)]
struct Percent {
    value: u8,
    ghost in_range: { value ≤ 100 },
}

impl Percent {
    #[total]
    fn new(value: u8) -> Option<Percent>
        ensures made { (p : _) → result ≡ Some p → p.value ≡ value }
        ensures refused { result ≡ None → 100 < value }
    {
        if value <= 100 { Some(Percent { value }) } else { None }
    }
```

The check happens once, in `new`, at the edge of the program. After that, any function that's given a `Percent` knows that it's in range. The `_` lets Rattle work out the type of `p`.

</details>

<details>
<summary><strong>2. The shrinking theater</strong></summary>

```rust,lesson=types/cases/closes-early/src/main.rt
        if self.sold < self.total {
            self.sold += 1;
            self.total = self.sold;
            true
        } else {
            false
        }
```

It sells one ticket and shrinks the theater to fit. The invariant holds, since `sold ≤ total`, and the show is sold out after one sale. An invariant says that each state makes sense, not that you got there in a sensible way.

</details>

<details>
<summary><strong>3. Choose the invariant</strong></summary>

- `start ≤ end`. Decide whether an empty range is allowed.
- The stored total equals the sum of the items' prices. Whenever a type stores something that it could work out, there's an invariant like this.
- Perhaps none. "A suspended user can't be an admin" sounds sensible, but then suspending an admin has to remove their admin rights, and lifting the suspension doesn't bring them back. That's a decision for people. An invariant makes you take it on purpose.

</details>

## Where to go next

- [Lesson 7](lesson07.md) is about what to do when the default tactic can't finish.
- [Lesson 8](lesson08.md) uses an invariant and a model in a larger program.
- [Chapter 5](ch05.md) covers types that have to be used up, which protect a program in a different way.
