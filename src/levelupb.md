# Level-up B. Thinking in ownership

<p class="pin">Uses Rattle 0.1.0-preview.2 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

In most languages, any part of a program can hold on to a value and change it at any time. That makes programs hard to reason about, for people and for proofs. Rattle uses Rust's answer: every value has one owner, and the compiler keeps track.

This level-up is for you if you're used to a garbage collector. When you're done, you'll be able to:

- predict when a value moves, and when it's only lent;
- use a value that must not be forgotten;
- spot where a number can overflow.

> **If you know Rust:** you can skip to [Values that you can't ignore](#values-that-you-cant-ignore).

> **Follow along.** Make a package with `cargo-rattle new tickets` and keep the generated `proofs/Lib.antt` from [Lesson 1](lesson01.md#get-rattle). The lesson shows only the parts that matter. The complete programs, with every `main`, are in [`lessons/ownership`](https://github.com/jsl/rattle-book/tree/main/lessons/ownership): `tickets/` is a whole package, and each folder in `cases/` has the files that change.

## One owner

This program makes a list of tickets, hands it to a function and then uses it again:

```rust,lesson=ownership/cases/moved/src/main.rt
#[unconfined]
fn announce(names: Vec<u32>) {
    println!("{} tickets", names.len());
}

#[unconfined]
fn main() {
    let tickets = vec![7, 8, 9];
    announce(tickets);
    println!("{}", tickets.len());
}
```

In Python or Java this is fine. Here it's refused:

```console,output=ownership/moved
error[moved-value]: this value may have been moved
...
10 |     println!("{}", tickets.len());
...
note: the move is at src/main.rt:9:5
```

`Vec<u32>` is a growable list. Passing it to `announce` **moves** it: `announce` is now the owner, and `main` no longer has it. When `announce` ends, its list is gone and the memory is freed. That's how Rattle does without a garbage collector.

Numbers and booleans are different. They're so cheap to copy that they're copied, and you can keep using the original.

> **If you know Haskell:** you're used to sharing values freely, since nothing can change them. Here values can change, so the compiler has to know who's holding each one.

## Lend it instead

`announce` only wants to look. So lend it the list with `&`, which is called a **borrow**:

```rust,lesson=ownership/tickets/src/main.rt
#[unconfined]
fn announce(tickets: &Vec<u32>) {
    println!("{} tickets", tickets.len());
}

#[total]
fn add_one(tickets: &mut Vec<u32>) {
    tickets.push(10);
}

#[unconfined]
fn main() {
    let mut tickets = vec![7, 8, 9];
    announce(&tickets);
    add_one(&mut tickets);
    println!("{}", tickets.len());
}
```

```console,output=ownership/tickets
$ target/prove/bin/tickets
3 tickets
4
```

There are three ways to pass a value, and the function's type tells you which:

| You write | It means | Afterward |
|---|---|---|
| `Vec<u32>` | Take it. It's yours now | The caller no longer has it |
| `&Vec<u32>` | Look, but don't change it | The caller still has it, unchanged |
| `&mut Vec<u32>` | You may change it, then give it back | The caller has it, perhaps changed |

`let mut` is similar: a variable can change only if you say so.

This is already useful when you review code. A function that takes `&Vec<u32>` can't change your list. You don't have to read its body to know. (A few special types, such as `Cell` and `Mutex`, can change through `&`. Lesson 5 comes back to them.)

## Many readers, or one writer

Any number of `&` borrows can exist at once. A `&mut` borrow has to be the only one. This program breaks that rule:

```rust,lesson=ownership/cases/conflict/src/main.rt
    let mut tickets = vec![7, 8, 9];
    let first = &tickets[0];
    tickets.push(10);
    println!("{}", first);
```

```console,output=ownership/conflict
error[borrow-conflict]: this is mutably borrowed while it is already borrowed
```

The danger is real. To make room for the 10, `push` may move the whole list somewhere else in memory, and `first` would point at nothing.

The rule also makes proofs simpler. If you hold a `&mut`, nobody else can see the value or change it behind your back. So a contract can describe what your function does to it, and that's the whole story. Lesson 5 builds on this.

## Values that you can't ignore

Here Rattle goes further than Rust. A type of your own has to be used up, unless you say that it may be dropped.

Suppose a customer is owed a refund:

```rust,lesson=ownership/cases/lost/src/main.rt
struct Refund {
    amount: u32,
}

#[total]
fn pay(refund: Refund) -> u32 {
    let Refund { amount } = refund;
    amount
}

#[total]
fn cancel(refund: Refund, shop_open: bool) -> u32 {
    if shop_open {
        pay(refund)
    } else {
        0
    }
}
```

`pay` takes the refund apart, which uses it up. But when the shop is closed, `cancel` just forgets about it:

```console,output=ownership/lost
error[lost-value]: a value that can't be dropped is lost here; pass it on, or give its type `Drop` by a derive or a bound; in ported Rust code, `#![dialect(Rust)]` drops values as Rust does
```

The refund can't be forgotten by accident, because every path has to do something with it. The fix is to say what happens in the other case:

```rust,lesson=ownership/cases/refund/src/main.rt
enum Outcome {
    Paid(u32),
    Later(Refund),
}
```

```rust,lesson=ownership/cases/refund/src/main.rt
#[total]
fn cancel(refund: Refund, shop_open: bool) -> Outcome {
    if shop_open {
        Outcome::Paid(pay(refund))
    } else {
        Outcome::Later(refund)
    }
}
```

Now whoever calls `cancel` may get a `Refund` back, and has to deal with it. That stops accidents, not bad intentions. A rival can still take the refund apart, as `pay` does, and throw the amount away:

```rust,lesson=ownership/cases/thrown-away/src/main.rt
        let Refund { amount } = refund;
        Outcome::Paid(0)
```

That's accepted. The type says that a refund must be used up, and a contract has to say what happens to the money.

Types like this are called **linear**. They're good for anything that must be finished: a payment, a transaction, an open connection.

Many types don't need this. Put `#[derive(Drop)]` above a type, and its values can be forgotten, as in Rust. You'll see it on most types in this book.

> **If you know Rust:** Rust's types are *affine*. You may use a value at most once, but you can always drop it. Rattle's default is exactly once. It isn't a promise that nothing ever leaks, because safe code can still store a value where nobody will find it, as in a cycle of `Rc`s.

## Numbers run out

In Python an integer can be as big as you like. In Rattle, as in Rust, each number type has a size:

| Type | Holds |
|---|---|
| `u8` | 0 to 255 |
| `u32` | 0 to 4,294,967,295 |
| `u64` | 0 to about 18 billion billion |
| `usize` | A length or a position in memory |

The `u` means unsigned, so there are no negative numbers. (`i32` and others have them.) What happens at the end of the range? Rattle asks before you find out:

```rust,lesson=ownership/cases/overflow/src/main.rt
#[total]
fn next_seat(seat: u8) -> u8 {
    seat + 1
}
```

```console,output=ownership/overflow
    goal overflow_add-result, line 3 : (args.seat + 1) < (2 ^ 8)
...
```

You didn't write a contract, and there's still something to prove. Every `+`, `-` and `*` has to fit its type, and `2 ^ 8` is 256. When `seat` is 255, it doesn't.

In a specification it's different. There, `ℕ` has no upper limit, so `seat + 1` is always the true answer. That's why a contract can say `result + amount ≡ balance` without worrying about overflow, while the code has to.

> **If you know Java or Kotlin:** `int` wraps around silently, so 2,147,483,647 + 1 is negative. Rattle doesn't let you find that out in production.

## Reading the rest of the syntax

You'll meet these in the next lessons. You only need to recognize them:

| Code | Meaning |
|---|---|
| `struct Account { balance: u64 }` | A type with named fields |
| `Account { balance: 5 }` | A value of that type. If a variable has the field's name, `Account { balance }` is enough |
| `impl Account { … }` | The functions that belong to the type |
| `fn left(&self)` | A function called as `account.left()`. It borrows the account to read it. `&mut self` borrows it to change it |
| `Account::new()` | A function of the type that isn't called on a value |
| `&[u32]` | A borrowed list of numbers, wherever it's stored. It's called a slice |
| `for &x in items { … }` | Do this for each item `x` of a slice |
| `match value { … }` | Choose by case, and take out what's inside |

`match` is the one that you'll use most, together with `Option`:

```rust,excerpt
match find(name) {
    Some(user) => greet(user),
    None => println!("Nobody has that name."),
}
```

If you leave out a case, it's refused.

There's one difference from most languages: the last line of a function, if it has no semicolon, is its result. So `balance - amount` at the end means `return balance - amount;`.

## Recap

- Every value has one owner. Passing it moves it, unless it's a simple value such as a number.
- `&` lends it for reading, and `&mut` lends it for changing.
- Many readers or one writer, never both.
- A type without `Drop` has to be used up.
- Arithmetic in code has to fit. In specifications, numbers have no limit.

## Exercises

**1. Predict.** For each signature, can the caller still use its list afterward? Could the list have changed?

- `fn a(list: &Vec<u32>) -> u32`
- `fn b(list: Vec<u32>) -> u32`
- `fn c(list: &mut Vec<u32>)`

**2. Paid twice.** `Refund` and `pay` are the ones from above. What does Rattle say about this `main`, and what real-life bug has it caught?

```rust,lesson=ownership/cases/twice/src/main.rt
    let refund = Refund { amount: 30 };
    println!("{}", pay(refund));
    println!("{}", pay(refund));
```

**3. Fix the seat.** Give `next_seat` a `requires` so that it's proved.

## Solutions

<details>
<summary><strong>1. Predict</strong></summary>

- `a`: yes, and it hasn't changed.
- `b`: no. The list was moved.
- `c`: yes, and it may have changed.

</details>

<details>
<summary><strong>2. Paid twice</strong></summary>

```console,output=ownership/twice
error[moved-value]: this value may have been moved
```

The first `pay` used the refund up, so the second is refused. It's a double payment, caught when you build. With "used at most once" and "can't be forgotten" together, a refund is used up exactly once.

</details>

<details>
<summary><strong>3. Fix the seat</strong></summary>

Add `requires { seat < 255 }` below the signature. The proof passes, and every caller now has to know that its seat isn't the last one.

</details>

## Where to go next

- [Lesson 2](lesson02.md) teaches contracts.
- [Chapter 5](ch05.md) covers linear types: where the idea comes from, and how Rattle uses it.
- [Chapter 3](ch03.md) explains what a pointer is, and why borrowing has rules.
