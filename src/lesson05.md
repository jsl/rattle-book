# Lesson 5. Borrows in contracts

<p class="pin">Uses Rattle 0.1.0-preview.1 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.1">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

So far, functions have taken numbers and returned numbers. Many real functions return nothing. They change something: an account, a list, a record. What should their contracts say?

When you're done, you'll be able to:

- describe a change, with `old` and `new`;
- describe something that's only read, with `now`;
- notice when a contract is silent about something that changed.

> **Follow along.** Make a package with `cargo-rattle new bank`, and give it the one-line `proofs/Lib.antt` from [Lesson 1](lesson01.md#get-rattle). The lesson shows only the parts that matter. The complete programs, with every `main`, are in [`lessons/borrows`](https://github.com/jsl/rattle-book/tree/main/lessons/borrows): `bank/` is a whole package, and each folder in `cases/` has the files that change.

## Before and after

`deposit` borrows a balance with `&mut`, so it can change it:

```rust,lesson=borrows/bank/src/main.rt
#[total]
fn deposit(balance: &mut u64, amount: u64)
    requires { balance.old + amount < 2 ^ 64 }
    ensures { balance.new ≡ balance.old + amount }
{
    *balance += amount;
}
```

There's no `result` to talk about. Instead, a `&mut` borrow has two values:

- `balance.old` is the value when the function was called;
- `balance.new` is the value when the borrow ends, which here is when the function returns.

`*balance` in the code means the number that the borrow points to. The caller sees the change:

```rust,lesson=borrows/bank/src/main.rt
    let mut savings = 100;
    deposit(&mut savings, 30);
    println!("Savings: {}", savings);
```

```console,output=borrows/bank
$ target/prove/bin/bank
Savings: 130
```

> **If you know Haskell:** read the contract as if the function were `deposit :: Word64 -> Word64 -> Word64`, from the old balance to the new one. A `&mut` is an argument and a result in one.

It's easy to write `old` twice by mistake. Then the contract says that a number equals itself plus the amount, which is refused:

```console,output=borrows/old-old
    goal returns, line 6 : ⟦balance.old ≡ balance.old + amount⟧ where balance = args.balance, amount = args.amount
```

A plain `&` borrow is for reading, so there's only one value. It's called `now`.

## What else changed?

An account usually has more than a balance:

```rust,lesson=borrows/cases/limit-lost/src/main.rt
#[derive(Drop)]
struct Account {
    balance: u64,
    limit: u64,
}
```

Here's an agent's version of `deposit` for it. It's proved. Is there anything wrong?

```rust,lesson=borrows/cases/limit-lost/src/main.rt
#[total]
fn deposit(account: &mut Account, amount: u64)
    requires { account.old.balance + amount < 2 ^ 64 }
    ensures { account.new.balance ≡ account.old.balance + amount }
{
    account.balance += amount;
    account.limit = 0;
}
```

```console,output=borrows/limit-lost
Balance: 130, limit: 0
```

The balance is right, and the customer's spending limit is gone. The contract said what happens to `balance`, and **said nothing about `limit`**. Saying nothing doesn't mean "unchanged". It means "anything could happen".

You probably assumed that the limit stays the same. Nearly everyone does, which is why this gap is so common. So say it:

```rust,lesson=borrows/cases/limit/src/main.rt
    ensures balance { account.new.balance ≡ account.old.balance + amount }
    ensures limit { account.new.limit ≡ account.old.limit }
```

Now the version that loses the limit is refused, and the clause's name tells you which promise it broke:

```console,output=borrows/limit-refused
    goal returns-clause-limit, line 14 : ⟦account.new.limit ≡ account.old.limit⟧ where account = args.account
```

**For every `&mut` in a signature, go through each part of the value and ask what the contract says about it.** This is question 3 from [Lesson 1](lesson01.md#four-questions-to-ask), and with `&mut` it's the question that finds the most.

The good news is that the type limits where you have to look. `deposit` can change only what it was lent. If a function takes `&Account`, there's nothing to ask, because it can't change this account at all.

The exception is a type with a `Cell`, a `Mutex` or an atomic number inside. Those are made to change through a plain `&`, and a contract can't see what's in them. If a `struct` has one, read the code that uses it.

## Lists

A `Vec` in a contract is the list of its items, so you can use `length`, `++` (join two lists) and `[ item ]` (a list of one):

```rust,lesson=borrows/cases/list/src/main.rt
#[total]
fn add_item(list: &mut Vec<u32>, item: u32)
    ensures { list.new ≡ list.old ++ [ item ] }
{
    list.push(item);
}
```

This says everything at once: the old items are all there, in the same order, and the new one is at the end. There's nothing left over for a rival.

Compare that with a contract that only counts:

```rust,lesson=borrows/cases/list-weak/src/main.rt
#[total]
fn add_item(list: &mut Vec<u32>, item: u32)
    ensures { length list.new ≡ length list.old + 1 }
{
    list.push(0);
}
```

It's proved, and it adds a zero in place of your item. When you can say what the whole new value *is*, do that. It's usually shorter than a list of its properties, and it leaves no gaps.

## Recap

- `old` and `new` are a `&mut` borrow's values before and after. `now` is a `&` borrow's only value.
- If a contract doesn't mention something that a function can change, it may have changed.
- Go through each part of every `&mut`.
- Say what the whole new value is, when you can.

## Exercises

**1. Swap.** Write a contract for `fn swap(a: &mut u32, b: &mut u32)`, and then the code. What does a rival do if you promise only that `a.new ≡ b.old`?

**2. Transfer, again.** In [Lesson 1](lesson01.md#exercises), `transfer` returned both balances. Write it with two `&mut u64` arguments and no result. What does it need, and what does it promise?

**3. Review a signature.** You asked for a function that calculates a customer's total. An agent gives you this. What do you ask before you read any further?

```rust,excerpt
fn total(orders: &mut Vec<Order>) -> u64
```

## Solutions

<details>
<summary><strong>1. Swap</strong></summary>

```rust,lesson=borrows/cases/swap/src/main.rt
#[total]
fn swap(a: &mut u32, b: &mut u32)
    ensures first { a.new ≡ b.old }
    ensures second { b.new ≡ a.old }
{
    let kept = *a;
    *a = *b;
    *b = kept;
}
```

With only the first promise, a rival copies `b` into `a` and leaves `b` alone, so the old value of `a` is lost.

</details>

<details>
<summary><strong>2. Transfer, again</strong></summary>

```rust,lesson=borrows/cases/transfer/src/main.rt
fn transfer(from: &mut u64, to: &mut u64, amount: u64)
    requires { amount ≤ from.old }
    requires { to.old + amount < 2 ^ 64 }
    ensures sent { from.new + amount ≡ from.old }
    ensures received { to.new ≡ to.old + amount }
```

Could `from` and `to` be the same account? No. Each `&mut` has to be the only borrow of its value, so the compiler refuses that call. In many languages it's a real bug, and here you don't even need to write it in the contract.

</details>

<details>
<summary><strong>3. Review a signature</strong></summary>

Why does it need `&mut`? Adding up a total only reads the orders, so `&Vec<Order>` or `&[Order]` should do. With `&mut`, the function may change or remove orders, and then the contract has to promise that it doesn't. Asking for the smaller permission is easier than checking the larger one.

</details>

## Where to go next

- [Lesson 6](lesson06.md) puts promises on a type, so that you don't have to repeat them on each function.
- [Chapter 9](ch09.md) explains the logic behind ownership, and why silence about *other* values does mean that they're unchanged.
- [Chapter 7](ch07.md) explains why you don't have to trust the borrow checker.
