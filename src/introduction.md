# Why Rattle, and why now

For seventy years, programming languages have been getting easier for people to write. This book is about one that, in some ways, isn't. It asks you to say exactly what your program should do, in a notation closer to mathematics than to English, and it won't accept the program until there's a proof.

That sounds like a step backward. To see why it might be a step forward, it helps to look at how we got here.

## Languages for people

In the early 1950s, programming meant writing instructions for one particular machine. John Backus, who led the team behind Fortran, called it ["hand-to-hand combat with the machine."](https://www.ibm.com/history/fortran) Fortran shipped in 1957 and let scientists write something close to the formulas they already knew. IBM's history gives an example of a problem that took as many as a thousand machine instructions and only 47 Fortran statements. Around the same time, Grace Hopper's [FLOW-MATIC](https://en.wikipedia.org/wiki/FLOW-MATIC) used English words for business programs, and it helped shape COBOL.

Each generation after that moved further from the machine and closer to the person. Ruby may be the clearest example:

```ruby
5.times { print "We *love* Ruby -- it's outrageous!" }
```

That line is from [Ruby's own introduction](https://www.ruby-lang.org/en/about/), and you can read it aloud. It's no accident. Ruby's creator, Yukihiro Matsumoto, known as Matz, has often said that he is "trying to make Ruby natural, not simple." In a [2003 interview](https://www.artima.com/articles/the-philosophy-of-ruby), Matz explained who the language is for:

> The computers don't care. We humans care about the effort we pay.

Many of us learned to love programming in languages built on that idea. It was right for a world where people wrote all the code.

## Languages that catch mistakes

A second current ran alongside the first. Its question wasn't only "is this pleasant to write?" but also "how do I know it's right?"

Static types were the most successful answer. In languages like ML and Haskell, a type is a small promise that the compiler checks every time:

```haskell
lookup :: Eq k => k -> [(k, v)] -> Maybe v
```

This says that the search may find nothing, and the compiler makes every caller face that possibility. Haskell also works out most types by itself, so you get the checking without writing much extra. It showed that a language could be a pleasure to use *and* give you more confidence.

The idea was useful enough that dynamic languages wanted it too. In 2006, Jeremy Siek and Walid Taha described [gradual typing](https://en.wikipedia.org/wiki/Gradual_typing), where typed and untyped code live in one program and you add types where they help. TypeScript brought optional types to JavaScript, and [Python's type hints](https://peps.python.org/pep-0484/) took the idea from gradual typing directly:

```python
def count_above(readings: list[int], limit: int) -> int: ...
```

Rust took types in another direction. C is fast, but it leaves memory safety to the programmer, and that has been expensive: the Chromium project found that [around 70% of its serious security bugs](https://www.chromium.org/Home/chromium-security/memory-safety/) were memory safety problems. Rust's ownership rules prevent most of those in ordinary code, while the program still runs about as fast as C. The usual complaint is the wait for the compiler. In a [2025 survey](https://blog.rust-lang.org/2025/09/10/rust-compiler-performance-survey-2025-results/) by the Rust project, about 45% of the people who had stopped using Rust gave long compile times as one of their reasons.

The trend is clear. We keep asking types to tell us more. But look at that Python signature again. It says that you'll get a number back. It doesn't say it will be the *right* number.

## Languages that prove

A third current went after the right number. In [Rocq](https://rocq-prover.org/about) (called Coq until recently), Agda and Lean, a type can state a full mathematical claim, and a program of that type is a proof of it. If it checks, the claim holds for every input, not just the ones you tested.

These tools have done remarkable things, but they had two problems for everyday programming.

**The work was enormous.** seL4 is an operating system kernel with a proof that its C code does what its specification says. The kernel is about 8,700 lines of C. The proof is [about 200,000 lines](https://trustworthy.systems/projects/OLD/l4.verified/numbers), and the whole project took around 25 person-years. Few teams could spend that, however much they cared about correctness.

**The proof often lived apart from the program.** seL4's code is in C and its proof is in Isabelle, another system entirely. Rocq programs are often translated into a language such as OCaml to run. Lean narrows this gap, since it is a programming language as well as a prover, but it isn't meant for the low-level work that C and Rust do.

[Verus](https://verus-lang.github.io/verus/guide/) brought the two together for Rust. You write the specification, the proof and the code in one place, in a syntax that Rust programmers already know, and the proofs cost nothing when the program runs.

## Where Rattle goes further

[Rattle](https://github.com/anthropics/rattle) starts from the same idea: Rust-like code, with its specification beside it. Here's a function from Lesson 4:

```rust,lesson=loops/spikes/src/main.rt
fn count_above(readings: &[u32], limit: u32) -> usize
    ensures { result ≡ specs.above limit readings.now }
```

The first line is what Rust or Python could tell you. The second is new. It says *which* number comes back, and Rattle won't call the program proved until that's shown for every list and every limit.

Three things set it apart:

- **You can say more.** Specifications are written in AnTT, a full proof language in the family of Agda and Lean. If you can state a property mathematically, you can usually put it in a contract.
- **The proof reaches further down.** Many verifiers stop at the source code and trust the compiler after that. Rattle's proofs start just below the source, at the compiler's intermediate code, and continue to the bytes of the executable, running on a model of the processor.
- **It aims to be fast in both senses.** It has no garbage collector, and its verified zlib unpacks whole files about 1.5 times as fast as the fastest unverified library in its authors' preliminary benchmark. The project also *aims* for debug builds ten times faster than Rust's. That's a goal, not yet a result: the only independent timing we know of is for [a tiny program](https://github.com/rattle-foundation/rattle/blob/main/rattle/docs/hello-world-timing.md), where building without proofs was several times faster.

Whole kinds of failure can then be ruled out before the program runs: no reads past the end of a list, no silent overflow, no wrong answer where the contract says what's right. That isn't the same as "nothing can go wrong." A proved program can still run out of stack, and a proof is only as good as the contract. We'll come back to both.

## Written by agents, decided by people

So why hasn't everyone worked this way? Because proofs are hard for people to write. Rattle doesn't change that. Its error messages are long, its proofs are full of symbols, and next to Ruby it isn't pretty.

What has changed is who does the writing. AI agents don't mind long error messages. They can try a proof, read what went wrong, and try again, dozens of times. AnTT's authors say it's designed for projects "consisting primarily of agent-authored code," and Rattle's say why that matters:

> We believe formal verification of programs is a critical technology for enabling the correct and secure development of software when LLMs write most code.

This turns Matz's point around without contradicting it. Computers still don't care about effort, and now they can make the effort for us. The part that needs a human is the part that was always human: deciding what the program should do.

It also answers a new problem. An agent can write code faster than anyone can review it. With a proof, you don't have to read every line. The agent writes the code and the proof, a checker decides whether the proof holds, and you read the contract. You're still trusting something: the checker, and the tools around it. But that's one set of tools to examine carefully, instead of every program that an agent writes. Rattle's tools are young, and they aren't built to stop someone who writes code to deceive them. ([Chapter 14](ch14.md) asks how far to trust them.)

That makes the contract the part to get right. Adam Chlipala works on machine-checked proofs at MIT and writes the blog [Structure and Guarantees](https://stng.substack.com/). One post there [suggests a test](https://stng.substack.com/p/automatic-programming-should-be-more): imagine that your biggest competitor may write any program that meets your specification. If you wouldn't accept the result, the specification isn't finished. Learning to read a contract that way is the main skill that this book teaches, and [Lesson 1](lesson01.md) starts with it.

## Why now

The same tools are working for attackers. On December 20, 2026, the *Wall Street Journal* reported on Artex, an AI hacking tool that was built to help companies test their own networks and became a favorite of criminals. The security company CrowdStrike handled five AI-assisted attacks in July, when Artex came out. In November it handled 457, nearly half of all the intrusions it dealt with ([summary by PYMNTS](https://www.pymnts.com/cybersecurity/2026/ai-powered-cyberattacks-surge-due-to-artex-security-tool/)). The FBI warned that some attackers went from picking a target to privileged access [in under three hours](https://ransomnews.com/artex-ai-hacking-tool-fbi-warning-2026/).

No programming language stops all of that. Proofs won't protect a stolen password or a server that nobody patched. But attackers can now search for mistakes at a speed that people can't match by reviewing code or adding tests. A test shows that one input is safe. A proof covers every input that the contract allows, including the ones an attacker hasn't tried yet.

We think that makes the case for languages like Rattle and AnTT stronger than it has ever been, and that much of the industry will move this way: agents that write, checkers that verify, and people who decide what's worth proving.

Rattle itself is early. It's a research preview with known gaps, its authors say not to use it in production, and its syntax will change. The way of thinking will last longer: say what you mean precisely, and let the machine hold everyone to it, including itself.

We hope you enjoy the book, and that you find it useful in your work.
