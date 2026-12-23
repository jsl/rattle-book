# Lesson 2. Contracts

<p class="pin">Uses Rattle 0.1.0-preview.1 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.1">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

"Customers can take money out, if they have enough." That sounds clear. It's clear enough for a person, who fills in the rest without noticing. But a rival, or an AI agent in a hurry, can do a lot of damage with what it leaves out.

In this lesson you'll turn sentences like that into contracts. When you're done, you'll be able to:

- turn a vague request into promises that can be checked;
- say what must be true, not how to do it;
- find the promises that a contract forgot, including the ones about not finishing.

> **Follow along.** Make a package with `cargo-rattle new shop`, and give it the one-line `proofs/Lib.antt` from [Lesson 1](lesson01.md#get-rattle). The lesson shows only the parts that matter. The complete programs, with every `main`, are in [`lessons/contracts`](https://github.com/jsl/rattle-book/tree/main/lessons/contracts): `shop/` is a whole package, and each folder in `cases/` has the files that change.

## From a sentence to a contract

Start by asking questions, as you would of a colleague:

- What happens if they *don't* have enough?
- If they do, how much is left?
- Can we refuse for any other reason?

Suppose the answers are: say no, the balance minus the amount, and never. "Say no" needs a result that can be missing. In Rattle that's `Option<u64>`, which is either `Some` number or `None`:

```rust,lesson=contracts/shop/src/main.rt
#[total]
fn withdraw(balance: u64, amount: u64) -> Option<u64>
    ensures enough { (left : ℕ) → result ≡ Some left → left + amount ≡ balance }
    ensures refused { result ≡ None → balance < amount }
{
    if amount <= balance {
        Some(balance - amount)
    } else {
        None
    }
}
```

`main` looks at both cases with a `match`:

```rust,lesson=contracts/shop/src/main.rt
    match withdraw(100, 130) {
        Some(left) => println!("Left: {}", left),
        None => println!("Not enough money."),
    }
```

There are two promises, and each has a name, `enough` and `refused`. Read them aloud:

- **`enough`**: for any number `left`, if the result is `Some left`, then `left` plus the amount is the balance.
- **`refused`**: if the result is `None`, then the balance was less than the amount.

`ℕ` is the natural numbers. `(left : ℕ) → …` means "for any natural number `left`", and `→` after that means "implies".

> **If you know Haskell:** `Option` is `Maybe`. **If you know Java:** it's `Optional`, and there's no `null` to go with it.

## Use the rival test on it

Take away the second promise, and see what a rival can do:

```rust,lesson=contracts/cases/always-no/src/main.rt
fn withdraw(balance: u64, amount: u64) -> Option<u64>
    ensures enough { (left : ℕ) → result ≡ Some left → left + amount ≡ balance }
{
    None
}
```

```console,output=contracts/always-no
$ cargo-rattle prove
...
      Proved `shop` (5 steps, ...
...
Not enough money.
```

It says no to everyone, however rich they are. The promise was about `Some`, and this function never returns one.

This is the most common gap in a contract, so look for it every time a function can say yes or no. **Say what a yes means, and say what a no means.**

## Say what, not how

Look at what `withdraw`'s contract doesn't mention: `if`, `-`, or the order in which things are checked. It would be possible to write a contract that repeats the code line by line. That would be worse, for two reasons:

- **It would have the same mistakes.** If the contract is a copy of the code, they agree even when both are wrong.
- **It would last less long.** You may rewrite the code next month, to make it faster or because a better AI model came along. What withdrawing money *means* won't have changed.

Adam Chlipala makes the second point in [a post about rewriting code all the time](https://stng.substack.com/p/rewrite-all-the-code-all-the-time): the specification is the part worth keeping. So write contracts that the next version will also have to meet.

A good check is to try to explain the contract to someone who doesn't program. If you can't do it without describing the code, there's too much *how* in it.

## Requires is a job for the caller

In Lesson 1, `withdraw` had a `requires` instead of an `Option`. Both are good designs. The difference is who deals with the problem:

| Design | Who makes sure there's enough money |
|---|---|
| `requires { amount ≤ balance }` | The caller, before calling |
| `-> Option<u64>` | This function, and the caller handles `None` |

Rattle holds the caller to it. Here `pay_rent` calls the version with a `requires`, and doesn't check first:

```rust,lesson=contracts/cases/caller/src/main.rt
#[total]
fn pay_rent(balance: u64) -> u64
{
    withdraw(balance, 900)
}
```

```console,output=contracts/caller
error: `pay_rent` has goals that its tactic doesn't prove
...
    goal withdraw-requires, line 12 : ⟦amount ≤ balance⟧ where balance = args.balance, amount = 900
```

`withdraw` is fine. `pay_rent` hasn't done its job, and the error is in the right place. Checking the balance first fixes it:

```rust,lesson=contracts/cases/caller-fixed/src/main.rt
    if balance < 900 {
        return balance;
    }
    withdraw(balance, 900)
```

So in code that's proved, you don't need to check a `requires` again inside the function. But at the edge of your program, where data comes from a user or a network, there's no caller to hold to anything. **Use an `Option` or a `Result` for input that you don't control.**

### When a requires can never be true

What does this promise?

```rust,lesson=contracts/cases/impossible/src/main.rt
fn half(n: u32) -> u32
    requires { n < 0 }
    ensures { result ≡ 7 }
{
    n
}
```

No `u32` is less than 0, so nobody can ever call it. It's proved, because every promise is kept when there are no calls to break it. If a proof seems too easy, check that its `requires` can be true.

### When minus isn't minus

You might have written the promise as `result ≡ balance - amount`. That looks the same, but numbers in a contract can't go below zero, so there **`-` stops at 0**. This is proved, with no `requires` at all:

```rust,lesson=contracts/cases/minus/src/main.rt
fn withdraw(balance: u64, amount: u64) -> u64
    ensures { result ≡ balance - amount }
{
    if amount <= balance { balance - amount } else { 0 }
}
```

```console,output=contracts/minus
Balance: 0
```

Take 130 from a balance of 100, and the contract is happy that 0 is left. Somebody got 30 for free. That's why we write `result + amount ≡ balance`: nothing gets cut off when you add. Dividing by zero is similar, and gives 0 in a contract.

## Finishing is a promise too

Remove `#[total]`, and there's something new for a rival to try:

```rust,lesson=contracts/cases/loops/src/main.rt
fn split(total: u32, people: u32) -> u32
    requires { 0 < people }
    ensures { result * people ≤ total }
{
    loop {}
}
```

This runs forever, and **it's proved**. So is a body of `panic!()`, which stops the program. An `ensures` says what's true *if* the function returns, and these never do.

Three marks go above a function:

| Mark | What it adds |
|---|---|
| `#[total]` | It always returns, and never panics |
| `#[never_panics]` | It never panics, but might run forever |
| `#[unconfined]` | It may do anything outside the program: print, read files, use the network |

Without the first two, a wrong program can hide behind never answering. So **look for `#[total]` as carefully as you look at the `ensures`.** Leave it off only when there's a reason, such as a server that's meant to run forever.

The last mark is one to be careful with. An ordinary function that tries to print is refused:

```console,output=contracts/prints
error: the function around this uses `std::fmt::printing::output::impl-Arguments::begin`, which may do any IO
...
    mark the function `#[unconfined]`
```

That's useful when you review, because a pricing function that quietly sends your data somewhere has to show it. There are three places to look:

- **`#[unconfined]`** above the function.
- **A clause with `io`** in its contract, such as `always io { … }`. It says what input and output the function may do, and `{ ⊤ }` allows all of it.
- **`#![dialect(Rust)]`** at the top of the file. It makes Rattle behave more like Rust, and there functions may print without any mark.

If you find none of these, the function does no input or output of its own. It could still act through something that it's handed, such as another function.

When `#[unconfined]` is there, the contract doesn't tell you what the function does to the outside world, so read the code. A good design keeps `#[unconfined]` functions small, and has them call functions that promise more.

## Where to look hardest

You can't give every function the same attention. These are the places where a missing promise costs the most:

| Area | Ask | A promise that's often forgotten |
|---|---|---|
| Permissions | Who may do this? | The right people *can* get in |
| Money | Does it add up? | Each account changes by the right amount, not just the total |
| Input you don't control | What's accepted? | What's rejected, and that nothing else is |
| Data that changes | What's different afterward? | Everything else stayed the same |
| The outside world | What can it touch? | It does no input or output, or it's small enough to read |

## Recap

- Ask what a yes means and what a no means, and promise both.
- Say what's true at the end, not how to get there.
- A `requires` is the caller's job. For input that you don't control, return an `Option` or a `Result`.
- Without `#[total]`, never answering counts as keeping a promise.
- If a function is `#[unconfined]`, its contract doesn't cover what it does outside.

## Exercises

**1. The larger of two.** An agent writes this contract:

```rust,lesson=contracts/cases/larger-rival/src/main.rt
fn larger(a: u32, b: u32) -> u32
    ensures first { a ≤ result }
    ensures second { b ≤ result }
```

Find a wrong function that meets it, and add the missing promise. (`(p) ⊎ (q)` means "p or q".)

**2. A small slip.** This is almost the contract from the start of the lesson, and it's proved:

```rust,lesson=contracts/cases/odd-clause/src/main.rt
    ensures enough { amount ≤ balance → (left : ℕ) → result ≡ Some left → left + amount ≡ balance }
    ensures refused { result ≡ None → balance < amount }
```

What can go wrong when somebody asks for more than they have?

**3. Untrusted input.** A form asks for a person's age, and this function checks it. The promise is that an accepted age is sensible:

```rust,lesson=contracts/cases/age-weak/src/main.rt
fn read_age(input: u32) -> Option<u32>
    ensures sensible { (age : ℕ) → result ≡ Some age → age ≤ 130 }
```

What two things is it missing?

**4. From a sentence.** Take this request, and write down the questions that you'd ask before writing a contract: "Give loyal customers a discount."

## Solutions

<details>
<summary><strong>1. The larger of two</strong></summary>

Always return `u32::MAX`. It's at least as large as anything. The result also has to be one of the two numbers:

```rust,lesson=contracts/cases/larger/src/main.rt
    ensures one_of_them { (result ≡ a) ⊎ (result ≡ b) }
```

</details>

<details>
<summary><strong>2. A small slip</strong></summary>

`enough` now says something only when there *is* enough money. When there isn't, `refused` doesn't help either, because it's about `None`. So this body is proved too:

```rust,lesson=contracts/cases/odd-clause/src/main.rt
    if amount <= balance {
        Some(balance - amount)
    } else {
        Some(7)
    }
```

Ask for 130 from a balance of 100, and you have 7 left. An extra condition before a `→` never makes a promise stronger, and it usually makes it weaker. It's easy to miss, because it makes the contract longer and it looks more careful.

</details>

<details>
<summary><strong>3. Untrusted input</strong></summary>

It doesn't say that the accepted age is the one that was typed in, so a rival could return `Some(30)` for everybody. And it doesn't say when an age is rejected, so a rival could always return `None`. This says both:

```rust,lesson=contracts/cases/age/src/main.rt
    ensures accepted { (age : ℕ) → result ≡ Some age → age ≡ input × age ≤ 130 }
    ensures rejected { result ≡ None → 130 < input }
```

`×` means "and".

</details>

<details>
<summary><strong>4. From a sentence</strong></summary>

Some good ones: Who counts as loyal? How much is the discount? Which way does it round? Can it be combined with others? Can the price ever reach zero, or go up? Is there a customer who should never get it?

None of these is about code, and an agent can't answer them for you. It will pick an answer, though, and may not mention that it did.

</details>

## Where to go next

- [Lesson 3](lesson03.md) is about what to do when Rattle says no.
- [Chapter 1](ch01.md) says precisely what a contract does and doesn't promise about a running program.
- [Chapter 8](ch08.md) explains how a contract turns into questions for the checker.
