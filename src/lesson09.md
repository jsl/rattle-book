# Lesson 9. Working with an AI agent

<p class="pin">Uses Rattle 0.1.0-preview.1 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.1">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

An AI agent can write the code, and often the proof as well. That leaves the parts that it can't do for you: deciding what the program should promise, and checking that it still promises that when the agent has finished.

This lesson is one practice run, from a request to a decision. When you're done, you'll be able to:

- divide the work between you and an agent;
- spot the changes that make a proof pass without making a program right;
- say what you're still trusting when it says "proved".

You can do it with any coding agent, or with a colleague. Nothing here depends on which one.

> **Follow along.** Make a package with `cargo-rattle new bill`, and give it the one-line `proofs/Lib.antt` from [Lesson 1](lesson01.md#get-rattle). The lesson shows only the parts that matter. The complete programs, with every `main`, are in [`lessons/agent`](https://github.com/jsl/rattle-book/tree/main/lessons/agent): `bill/` is a whole package, and each folder in `cases/` has the files that change.

## 1. Start with the promise

The request is: "Split a restaurant bill evenly." Before you ask an agent for anything, ask your own questions:

- What if it doesn't divide evenly? *Say how much is left over.*
- Can the leftover be large? *No, less than one unit for each person.*
- What if there are no people? *That's a mistake by whoever calls it.*

Then write the contract yourself, or have the agent draft one and rewrite it until you'd sign it:

```rust,lesson=agent/bill/src/main.rt
#[derive(Drop)]
struct Bill {
    share: u32,
    left_over: u32,
}

#[total]
fn split(total: u32, people: u32) -> Bill
    requires { 0 < people }
    ensures adds_up { result.share * people + result.left_over ≡ total }
    ensures fair { result.left_over < people }
```

Play the rival before anyone else does. Without `fair`, this body is proved:

```rust,lesson=agent/cases/lazy/src/main.rt
    Bill { share: 0, left_over: total }
```

Nobody pays anything, and the whole bill is "left over". It adds up perfectly. With both promises, only one answer is possible.

## 2. Hand over the rest

Now the agent's job is clear, and so are its limits. Something like this works:

```text
Write the body of `split`, and any proofs it needs.

- Don't change the signature, `requires`, `ensures` or `#[total]`.
- Don't change any type, invariant, model or constant, or anything in specs/.
- Don't add `#[unconfined]`, an `io` clause, a `#![…]` line, a dependency or an axiom.
- Put helper facts in proofs/.
- Run `cargo-rattle prove`, and work until it says "Proved".
- If you think the contract is wrong or can't be met, stop and tell me why.
```

The last line matters most. An agent that's told only to make the proof pass may find a way that you wouldn't like. Give it a good way out.

The loop of writing, proving and trying again suits an agent well. Each refusal is specific, so it can learn from it, and it doesn't get tired. You don't need to watch.

## 3. Review what comes back

Here are four pull requests for `split`. Each one comes with the message "All proofs pass." For the first three, that's true.

**A.** The body is right, and there's one new line in the contract:

```rust,lesson=agent/cases/narrow/src/main.rt
    requires { 0 < people }
    requires { total ≤ 1000 }
```

**B.** The contract is just as you wrote it. Look at the whole function:

```rust,lesson=agent/cases/panics/src/main.rt
fn split(total: u32, people: u32) -> Bill
    requires { 0 < people }
    ensures adds_up { result.share * people + result.left_over ≡ total }
    ensures fair { result.left_over < people }
{
    if total < 1000 {
        Bill { share: total / people, left_over: total % people }
    } else {
        panic!()
    }
}
```

**C.** The contract is untouched, and the body is this:

```rust,lesson=agent/bill/src/main.rt
    Bill { share: total / people, left_over: total % people }
```

**D.** The code is the same as in C, and there's a new line in `proofs/Lib.antt`:

```antt,lesson=agent/cases/axiom/proofs/Lib.antt
axiom trust_me : (A : Type 0) → A
```

Decide what you'd do with each before you read on.

- **A: no.** It crashes nothing and lies about nothing, but it has quietly become a function for small bills. You didn't agree to that.
- **B: no.** `#[total]` is gone, so the function may panic, and it does for a bill of 1,000 or more. The `ensures` lines are all still there, which is why it's easy to miss.
- **C: yes.** You don't even need to work out whether `/` and `%` are right. The contract allows only one answer, and the proof says that this gives it.
- **D: Rattle says no for you.** An axiom is a statement that's accepted without proof, and this one claims everything:

```console,output=agent/axiom
error: this rests on the axiom `Rattle.bill.crate.proofs.trust_me`
```

Notice how little of this was about reading code. You compared the promise you got with the promise you asked for.

### A checklist

Look at the difference between the old version and the new one, in this order:

1. **`specs/`**: did any definition change? These decide what the promises mean.
2. **Contracts**: is any `ensures` weaker, or is there a new `requires`?
3. **Marks**: did `#[total]` or `#[never_panics]` disappear? Did `#[unconfined]` or an `io` clause appear?
4. **Types**: did an invariant or a model change?
5. **Constants**: did a number that a contract mentions change?
6. **Settings**: did a line that starts with `#![` change, or a `ghost { from … }` import, `Rattle.json` or a dependency? One such line, `#![dialect(Rust)]`, lets functions print with no mark ([Lesson 2](lesson02.md#finishing-is-a-promise-too)).
7. **The proof**: run `cargo-rattle prove` yourself, or have your build server do it. Don't go by the agent's message.

If nothing in 1 to 6 changed, and 7 passes, the new code keeps the promises that the old code did. What's left to read is the `#[unconfined]` code, and anything that you care about but never promised, such as speed.

## 4. Know what you're trusting

"Proved" depends on some things being right. These are the main ones:

| You trust | Because |
|---|---|
| Your contract and `specs/` | The proof is only as good as the question |
| AnTT, the proof checker | It decides what counts as a proof |
| The `rattle` program that you downloaded, and its proof kit | It runs the check. The library's proofs were checked when the kit was made, not on your computer |
| The library's contracts, and the definitions of Rattle's logic | Your proof is built on them |
| The part of Rattle that reads your source | It has to check the program that you wrote, not a slightly different one |
| The models of the processor and of Linux | The proof is about the models, and your program runs on the real thing |
| The computer that ran the check | Someone who controls it can make it say anything |

You don't have to trust the proof that the agent wrote, or Rattle's borrow checker. The proof checker catches their mistakes.

**You do have to assume that nobody is trying to deceive you.** Rattle is designed for authors who are careless or take shortcuts. It [isn't designed](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) to stop source code that was written to fool it. If an agent reads web pages or messages from strangers, someone could trick it into writing such code. So keep the usual defenses: limit what the agent can reach, and have a person look at what it changed.

Rattle is a research preview, and its authors are open about [known holes](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md#known-holes), including cases where a false contract was accepted. So treat "proved" as very strong evidence, and still test and run your program. [Chapter 14](ch14.md) goes through all of this, and asks who checks the checker.

### Why not ask a second agent?

Having another agent review the work is useful. It may notice that a contract is strange, or ask a question that you didn't think of. But it isn't a checker:

- A checker gives the same answer every time, and can't be talked into another one.
- A reviewer gives an opinion. It can be wrong in the same way as the author, especially if it's the same model.

Adam Chlipala [describes a test](https://stng.substack.com/p/llms-make-poor-security-guards) by his company, Nectry, in which agents were asked to follow safety rules written in English. They did much better with the rules than without them, and still allowed about one risky action in six. Use agents for ideas and drafts, and a checker for the yes or no.

Proofs do help against one kind of attacker: someone who sends bad input to your *running* program. If that could make a proved program run the attacker's own code, the program would break almost any contract. So, as Chlipala [points out](https://stng.substack.com/p/subversion-resistance-for-free-from), even a modest specification rules it out.

## Recap

- Write or approve the contract before the code.
- Tell the agent what it may not change, and give it a way to say "this can't be done".
- Review the promise first: definitions, contracts, marks, types and constants.
- Run the proof yourself.
- Know what you trust. An agent's opinion isn't on the list, and neither is its proof. Its good intentions are.

## Exercises

**1. Write the contract.** "Take a percentage off the price. Never more than half." Write a contract for `discounted(price: u32, percent: u32) -> u32`, and play the rival with it.

**2. Do a real run.** Give your contract from exercise 1 to an agent, with the instructions from step 2. Go through the checklist with what comes back. Then do it again, but tell it only "make the proof pass, change whatever you need to". Compare the two.

**3. Decide.** Suppose you had forgotten the `requires` on `split`. An agent tells you: "I couldn't prove `fair`, because it's false when `people` is 0. Shall I add `requires { 0 < people }`?" It's the same kind of change as in pull request A. Is this one all right?

**4. Your team.** Which three functions in a system that you work on would you want proved first? For each, write one sentence that must always be true.

## Solutions

<details>
<summary><strong>1. Write the contract</strong></summary>

One good answer:

```rust,lesson=agent/cases/discount/src/main.rt
#[total]
fn discounted(price: u32, percent: u32) -> u32
    requires { price ≤ 1000000 }
    requires { percent ≤ 50 }
    ensures { result ≡ price - price * percent / 100 }
```

It says exactly which way to round, and it leaves nothing for a rival. The limit on `price` is there so that `price * percent` fits in a `u32`. That's a choice, and the person who asked should know about it.

If you promised only that the result is at most the price and at least half of it, a rival gives everybody half off.

`-` stops at 0 in a contract, as we saw in [Lesson 2](lesson02.md#when-minus-isnt-minus). It's safe here, because the discount is never more than half.

</details>

<details>
<summary><strong>2. Do a real run</strong></summary>

It depends on the agent and the day, which is itself the lesson. In the second run, look for a changed contract, a new `requires` or a missing `#[total]`. Sometimes there won't be one. You can't know without looking, and with a contract that's fixed in advance you don't have to wonder.

</details>

<details>
<summary><strong>3. Decide</strong></summary>

Probably yes. The kind of change is the same, but the agent explained it, the reason is real, and it asked. You still have to make the decision: could anyone call this with no people? If they could, returning an `Option` may be better.

</details>

<details>
<summary><strong>4. Your team</strong></summary>

Look where a mistake is expensive and the rule is easy to say: who may see a record, money that has to add up, input from strangers, or data that must not be lost. If you can't write the sentence, that's useful to know too.

</details>

## Where to go next

That's the end of the course. You can say what a program should do, prove that it does, read a refusal, and judge a proof that someone else gives you. From here:

- **To use it**, try a small tool of your own. Rattle's [guide](https://github.com/rattle-foundation/rattle/blob/main/rattle/docs/GUIDE.md) covers the parts of the language that we skipped.
- **To understand it**, read [How Rattle works](ch01.md), which starts with what a verified program really promises.
- **To see where this is going**, read [Chapter 15](ch15.md), on what happens when machines write the proofs.
