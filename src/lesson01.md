# Lesson 1. Can you trust this proof?

<p class="pin">Uses Rattle 0.1.0-preview.2 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

You asked an AI agent for a function that takes money out of an account. It comes back with the code, a contract and good news: "It's proved." Should you ship it?

By the end of this lesson, you'll be able to:

- prove a function, and see a wrong one refused;
- find what a contract forgot to say;
- say what a proof tells you, and what it doesn't.

## Get Rattle

You'll need x86-64 Linux with AVX2, Python 3.11 or newer and about 4 GB of free disk space. Ubuntu 24.04 has a recent enough Python. Choose one of these two ways to install the version tested here.

**With the [Foundation installer](https://rattle-foundation.github.io/install/)**

```console
$ curl -fsSL https://rattle-foundation.github.io/install.sh | sh -s -- --version v0.1.0-preview.2
$ . ~/.rattle/env
```

**By hand**

Download `rattle-x86_64-linux.tar.xz` (311 MB) and `SHA256SUMS` from [preview 2](https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2) into an empty directory. In that directory, check the download before unpacking it.

```console
$ sha256sum --check --ignore-missing SHA256SUMS
rattle-x86_64-linux.tar.xz: OK
$ tar -xJf rattle-x86_64-linux.tar.xz
$ export PATH="$PWD/rattle-x86_64-linux:$PATH"
```

This preview hasn't been audited. Use it only on code you trust. The [threat model](https://github.com/rattle-foundation/rattle/blob/v0.1.0-preview.2/rattle/docs/THREAT_MODEL.md) explains what the checker assumes.

Make a package for the agent's code:

```console
$ cargo-rattle new account
$ cd account
```

Open the `proofs/Lib.antt` file that `cargo-rattle new` created. It already contains this line. It asks Rattle to try to prove everything by itself, and you won't need to touch the file again in this lesson:

```antt,lesson=trust/account/proofs/Lib.antt
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

## The agent's version

Replace `src/main.rt` with what the agent wrote:

```rust,lesson=trust/account/src/main.rt
#[total]
fn withdraw(balance: u64, amount: u64) -> u64
    requires { amount ≤ balance }
    ensures { result ≤ balance }
{
    balance - amount
}

#[unconfined]
fn main() {
    println!("Balance after withdrawing 30 from 100: {}", withdraw(100, 30));
}
```

It looks like Rust, with two new lines between the signature and the body. Together they're the function's **contract**:

- **`requires`** is what must be true before the call. You can't take out more than you have.
- **`ensures`** is what the function promises afterward. `result` is the value that it returns, so this says that the new balance is never more than the old one.

`#[total]` adds that the function always finishes and never panics. `#[unconfined]` lets `main` print.

The symbols in contracts aren't on your keyboard. For now, copy them from here. Many editors also have an extension that lets you type them by name.

| Symbol | Read it as | In code, you'd write |
|---|---|---|
| `≡` | is equal to | `==` |
| `≢` | is not equal to | `!=` |
| `≤` | is at most | `<=` |
| `→` | implies, or "gives" in a function's type | |
| `×` | and | `&&` |
| `⊎` | or | `\|\|` |
| `ℕ` | the natural numbers: 0, 1, 2, … | |
| `∷` | a first item, then the rest of a list | |
| `λ` | a function without a name | |

Contracts use the first column, and code uses the last. There's no other way to spell them: write `<=` in a contract, and Rattle suggests `≤`. Leave a space on both sides of each symbol.

Now check the agent's claim:

```console,output=trust/account
$ cargo-rattle prove
...
      Proved `account` (5 steps, ...
        Made the proved program target/prove/bin/account
...
$ target/prove/bin/account
Balance after withdrawing 30 from 100: 70
```

The agent was telling the truth. The code is right, the contract is sensible, and Rattle has shown that the code keeps the contract's promise for every balance and every amount it allows. That's far more than a test could tell you.

So is it safe to ship?

## Let a rival write the code

Here's a way to find out. Imagine that you hand your contract to your biggest competitor, who may write *any* code that meets it. The competitor would love to see you fail, and will follow the contract to the letter and no further.

Change the body of `withdraw` to this:

```rust,lesson=trust/cases/rival/src/main.rt
fn withdraw(balance: u64, amount: u64) -> u64
    requires { amount ≤ balance }
    ensures { result ≤ balance }
{
    0
}
```

```console,output=trust/rival
$ cargo-rattle prove
...
      Proved `account` (5 steps, ...
...
$ target/prove/bin/account
Balance after withdrawing 30 from 100: 0
```

Take out 30, and lose the other 70 too. **It's still proved.** Zero is never more than the old balance, and that's all the contract promised.

Nothing went wrong with the proof. It answers one question: does this code meet this contract? It can't tell you that the contract left out what you care about. Only someone who knows what the function is *for* can do that, and that's you.

> The rival comes from Adam Chlipala, who [suggests](https://stng.substack.com/p/automatic-programming-should-be-more) writing a specification so precise that you'd accept any program that meets it, even your biggest competitor's.

## Say what you meant

What did we want? The money that's left, plus the money taken out, should be the money we started with. Say exactly that:

```rust,lesson=trust/cases/rival-refused/src/main.rt
    ensures { result + amount ≡ balance }
```

`≡` means "equals". Leave the rival's `0` in place, and try again:

```console,output=trust/rival-refused
$ cargo-rattle prove
...
error: `withdraw` has goals that its tactic doesn't prove
...
    goal returns, line 6 : ⟦result + amount ≡ balance⟧ where balance = args.balance, amount = args.amount, result = 0
...
      -- at `known.args.balance` = `1`, `known.args.amount` = `0`
...
error: the theorem of `account` failed, so nothing is proved
```

There's a lot of output, and [Lesson 3](lesson03.md) is about reading it. For now, look for two things:

- **The goal** is the promise that Rattle couldn't show: `result + amount ≡ balance`, when `result` is 0.
- **The numbers** are a case that breaks it. With a balance of 1 and nothing withdrawn, the rival returns 0, and 1 has gone missing.

Put `balance - amount` back, and it's proved again. This time there's nothing left for a rival to exploit. Only one number added to `amount` gives `balance`, so every program that meets this contract returns the same answer.

Notice what the contract doesn't say. It doesn't tell anyone to subtract. It says what must be true at the end, and leaves *how* to whoever writes the code.

## Four questions to ask

That was a review. You didn't check the agent's proof, because the machine did. You checked what was promised. These four questions will take you a long way, and we'll use them in every lesson.

**1. What could a rival get away with?** Try the laziest programs first: return zero, return an empty list, return the input unchanged, always say no.

**2. What does it assume?** A `requires` isn't a check that runs. It's a job handed to the caller. Take the `requires` out of `withdraw`, and Rattle asks for the missing fact:

```console,output=trust/no-requires
    goal overflow_sub-result, line 5 : args.amount ≤ args.balance
...
```

So the assumption is needed. But is it one that every caller can meet, and has it ruled out cases that you need to handle?

**3. What doesn't it mention?** A contract is silent about everything that it leaves out. `main` is a good example here. It's marked `#[unconfined]`, so nothing has been proved about what it prints. If the message said "Balance after withdrawing 30 from 100: a million", the proof would still pass.

**4. What do its words mean?** This contract uses only `+` and `≡`. Bigger ones use definitions from a `specs/` folder, and a mistake there is a mistake in the promise. [Lesson 4](lesson04.md#exercises) has an example.

You usually don't have to read the proof itself. If it's wrong, the checker refuses it.

## What a yes doesn't tell you

Even with a good contract, "proved" has limits:

- **It isn't advice.** A proof can't tell you that the feature is a good idea, or that people will understand it.
- **It covers what the contract covers.** This one doesn't mention speed, for example, or who is allowed to make the withdrawal.
- **The program can still stop.** Every contract allows a program to run out of stack, for example. [Chapter 1](ch01.md) explains why.
- **It rests on the checker.** You don't have to take the agent's word for it, but you do trust the tools that check its work. The note that `prove` prints says so, and [Lesson 9](lesson09.md#4-know-what-youre-trusting) lists what you're trusting.

## Recap

- A proof shows that code meets its contract, for every input that the contract allows.
- A contract that promises too little can be met by a program that you'd never accept.
- Imagine that a rival writes the code. If you'd reject something the contract allows, the contract isn't finished.
- Say what must be true, not how to make it true.

## Exercises

In the first three, the agent says "it's proved", and it is. The complete programs, with their solutions, are in [`lessons/trust`](https://github.com/jsl/rattle-book/tree/main/lessons/trust) in the book's repository.

**1. The locked door.** This function decides who may open a door. The rules are that a suspended person can't get in, and neither can a stranger:

```rust,lesson=trust/cases/door-rival/src/main.rt
#[total]
fn may_open(is_owner: bool, is_suspended: bool) -> bool
    ensures suspended { is_suspended ≡ true → result ≡ false }
    ensures stranger { is_owner ≡ false → result ≡ false }
```

`→` means "implies", and `suspended` and `stranger` are names for the two promises. What would a rival write, and what's missing from the contract?

**2. The honest bank.** This function moves money between two accounts, and returns both new balances. The contract says that no money is created or lost:

```rust,lesson=trust/cases/transfer-rival/src/main.rt
fn transfer(from: u64, to: u64, amount: u64) -> Accounts
    requires { amount ≤ from }
    requires { from + to < 2 ^ 64 }
    ensures { result.from + result.to ≡ from + to }
```

`Accounts` is a struct with two fields:

```rust,lesson=trust/cases/transfer-rival/src/main.rt
struct Accounts {
    from: u64,
    to: u64,
}
```

Take its parts out with `let Accounts { from, to } = transfer(100, 20, 30);`. (Level-up B explains why.) Find two different wrong programs that meet the contract. Then fix the contract.

**3. The small print.** The agent improves `withdraw`. The `ensures` is the good one from this lesson, and the code is right. Which of the four questions finds the problem?

```rust,lesson=trust/cases/narrow/src/main.rt
fn withdraw(balance: u64, amount: u64) -> u64
    requires { amount ≤ balance }
    requires { balance ≤ 1000 }
    ensures { result + amount ≡ balance }
```

**4. Your own code.** Pick a small function that you wrote or reviewed recently. In plain English, write down what it promises. Then play the rival: what's the worst program that keeps that promise?

## Solutions

<details>
<summary><strong>1. The locked door</strong></summary>

The rival writes `false`, and nobody ever gets in. Both rules say when to refuse, and neither says when to agree. Add the missing half:

```rust,lesson=trust/cases/door-fixed/src/main.rt
    ensures owner { is_owner ≡ true → is_suspended ≡ false → result ≡ true }
```

Read it as "if the person is the owner, and isn't suspended, the answer is yes." Now `false` is refused, and `is_owner && !is_suspended` is proved.

Security rules often have this gap. "Nobody gets in who shouldn't" is easy to remember, and "everybody gets in who should" is easy to forget.

</details>

<details>
<summary><strong>2. The honest bank</strong></summary>

A rival could move nothing and return both balances unchanged. Or it could move everything into one account. The total stays the same either way. Say what happens to each account:

```rust,lesson=trust/cases/transfer-fixed/src/main.rt
    ensures sent { result.from + amount ≡ from }
    ensures received { result.to ≡ to + amount }
```

You don't need the old promise any more, since it follows from these two.

</details>

<details>
<summary><strong>3. The small print</strong></summary>

Question 2, what does it assume? The new `requires` leaves out everyone with a balance above 1000. The promise is still perfect, but it's now made to fewer people. When a proof is hard, adding an assumption is an easy way out, so look for a `requires` that you didn't ask for.

</details>

<details>
<summary><strong>4. Your own code</strong></summary>

There's no single answer. If you found a bad program quickly, that's normal. Most of us are used to leaving the obvious parts unsaid, because a person would have filled them in.

</details>

## Where to go next

[Lesson 2](lesson02.md) teaches contracts properly. Before that come two level-ups, and you may need only one. Ask yourself:

- **Could you write a function that counts the items in a list without using a loop?** If not, read [Level-up A, *Thinking in functions*](levelupa.md).
- **Do you know what it means for a function to borrow a value instead of owning it?** If not, read [Level-up B, *Thinking in ownership*](levelupb.md).

If you said yes to the first, still look through Level-up A for how AnTT is written, because later lessons use it. It won't take long. Then go to Lesson 2.
