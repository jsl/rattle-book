# Lesson 8. A project from start to finish

<p class="pin">Uses Rattle 0.1.0-preview.2 from <a href="https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2">rattle-foundation/rattle</a>. Every program here is proved, or refused, by that release.</p>

In this lesson you'll build something real: a program that checks whether the brackets in a text match. `(a[b]c)` is fine. `(a[b)c]` isn't, because the brackets cross. Editors and compilers do this all day.

It uses everything so far: a specification, a type with an invariant and a model, borrows, a loop and a short proof. It also shows something new, and it's the best reason to prove whole programs and not just pieces. **A large proof finds mistakes in small contracts.**

> **Follow along.** Make a package with `cargo-rattle new brackets` and add a `specs` folder alongside the generated `proofs` folder. The [complete program](https://github.com/jsl/rattle-book/tree/main/lessons/brackets) is in the book's repository. Keep the package's name, because its proofs use it.

## 1. Say what the answer is

How would you check brackets by hand? Go through the text, and remember which closing brackets you're still waiting for. When you see `(`, you're waiting for `)`. When a closing bracket comes, it has to be the one that you started waiting for *last*. At the end, you shouldn't be waiting for any.

That's a function over the text and a list of what we're waiting for:

```antt,lesson=brackets/brackets/specs/Lib.antt
-- What to do with a closing bracket: it must be the one on top.
abbrev pub close : ℕ → List ℕ → (List ℕ → Bool) → Bool
close c [] next = false
close c (wanted ∷ below) next = cond (eqb c wanted) (next below) false

-- The stack holds the closing brackets that we're waiting for, the next one first.
abbrev pub run : List ℕ → List ℕ → Bool
run [] [] = true
run [] (_ ∷ _) = false
run (c ∷ rest) stack =
  cond (eqb c 40) (run rest (41 ∷ stack))
    (cond (eqb c 91) (run rest (93 ∷ stack))
      (cond (eqb c 41 || eqb c 93) (close c stack (λ below. run rest below))
        (run rest stack)))

abbrev pub balanced : List ℕ → Bool
balanced text = run text []
```

A text is a list of bytes, and 40, 41, 91 and 93 are `(`, `)`, `[` and `]`. Read `run` from the top:

- No text left, and waiting for nothing: the brackets match.
- No text left, but still waiting: they don't.
- Otherwise, look at the next character `c`. An opening bracket adds to the stack. A closing one goes to `close`. Anything else is skipped. (`eqb` asks whether two numbers are equal, and `||` is "or".)

`close` compares the bracket with the one on top of the stack. Its last argument, `next`, says how to carry on if they match: `λ below. run rest below` means "run the rest of the text with what's left of the stack". If they don't match, or if the stack is empty, the answer is `false`.

Follow it for the text `()`:

```text
run [ 40, 41 ] []        an opening bracket, so wait for 41
run [ 41 ] [ 41 ]        a closing bracket, and 41 is on top
run [] []                nothing left, and waiting for nothing
true
```

This is the longest definition in the course, and everything rests on it. So check it with examples, a good one and a bad one:

```antt,lesson=brackets/brackets/specs/Lib.antt
both : balanced [ 40, 91, 93, 41 ] ≡ true
both = refl

crossed : balanced [ 40, 91, 41, 93 ] ≡ false
crossed = refl
```

## 2. Promise it

```rust,lesson=brackets/brackets/src/main.rt
#[total]
fn check(text: &[u8]) -> Option<bool>
    ensures answer { (yes : Bool) → result ≡ Some yes → yes ≡ specs.balanced text.now }
    ensures short { length text.now ≤ 64 → result ≢ None }
```

Why an `Option`? We'll use a stack with room for 64 brackets, so a text that's nested deeper gets `None`, for "too deep to tell".

The first promise says that every answer is right. Now run the rival test. Someone who always returns `None` never gives a wrong answer:

```rust,lesson=brackets/cases/gives-up/src/main.rt
fn check(text: &[u8]) -> Option<bool>
    ensures answer { (yes : Bool) → result ≡ Some yes → yes ≡ specs.balanced text.now }
{
    None
}
```

That's proved, and useless. So the second promise says that a text of up to 64 characters always gets an answer. (`≢` means "isn't".) A longer text might not, even if it isn't deep. That's a real limit of this contract, and it's better to know it than to be surprised by it.

## 3. Build the stack

A stack is a pile. You put things on top (`push`) and take them off the top (`pop`). Its invariant is that there are never more than 64, and its model is the list of its items:

```rust,lesson=brackets/brackets/src/main.rt
#[derive(Drop)]
struct Stack {
    items: Vec<u8>,
    ghost bounded: { length items ≤ 64 },
}

impl Model for Stack {
    ghost Value = { List ℕ };
    ghost Stack = { λ items. items };
}
```

Here are its two main functions:

```rust,lesson=brackets/brackets/src/main.rt
    #[total]
    fn push(&mut self, item: u8) -> bool
        ensures pushed { result ≡ true → self.new ≡ self.old ++ [ item ] }
        ensures full { result ≡ false → self.new ≡ self.old × length self.old ≡ 64 }
    {
        if self.items.len() < 64 {
            self.items.push(item);
            true
        } else {
            false
        }
    }

    #[total]
    fn pop(&mut self) -> Option<u8>
        ensures popped { (item : ℕ) → result ≡ Some item → self.old ≡ self.new ++ [ item ] }
        ensures empty { result ≡ None → self.old ≡ [] × self.new ≡ [] }
    {
        self.items.pop()
    }
```

The top of the pile is the *end* of the list. The rest, `new` and `is_empty`, are in the complete program.

## 4. Write the loop

```rust,lesson=brackets/brackets/src/main.rt
    let mut stack = Stack::new();
    for &c in text {
        if c == b'(' {
            if !stack.push(b')') {
                return None;
            }
        } else if c == b'[' {
            if !stack.push(b']') {
                return None;
            }
        } else if c == b')' || c == b']' {
            match stack.pop() {
                Some(wanted) => {
                    if c != wanted {
                        return Some(false);
                    }
                }
                None => return Some(false),
            }
        }
    }
    Some(stack.is_empty())
```

`b'('` is the byte for `(`. The code follows the specification closely, but it isn't the same: it changes a stack in place, it stops early, and it can run out of room.

Now the invariant. As in [Lesson 4](lesson04.md), what's done so far and what's left to do have to give the whole answer:

```antt,lesson=brackets/brackets/proofs/Invariants.antt
check = record {
  loop-c = λ now.
    (run now.c-iterator (reverse now.stack) ≡ balanced now.text.now)
    × (length now.stack + length now.c-iterator ≤ length now.text.now);
}
```

- **First line:** if you carry on from here, with the characters that are left and the current stack, you get the answer for the whole text. The specification has the top of the stack first, and ours is last, so we `reverse` it.
- **Second line:** the stack never holds more brackets than the characters we've read. That's what proves the `short` promise, because a text of 64 characters can't fill the stack before it ends.

## 5. Finish the proof

Two facts about lists are missing, and the default tactic can't find them by itself.

The first is that pushing at the end is the same as adding to the front of the reversed list. Before proving it, search the library, as in [Lesson 7](lesson07.md#use-the-fact). There's a fact about reversing two joined lists, `reverse-append`, and ours is one case of it:

```antt,lesson=brackets/brackets/proofs/Lib.antt
pub reverse-push : (xs : List ℕ) (x : ℕ) → reverse (xs ++ [ x ]) ≡ x ∷ reverse xs
reverse-push xs x = reverse-append xs [ x ]
```

The second is about `pop`. The library's contract for it says that you get the last item, and that all the others stay. We need to know that putting them back together gives the original list.

`get_elem? xs i` is the item at position `i`, if there is one, and `take n xs` is the first `n` items. So this says that if the last item of `xs` is `item`, then `xs` is everything before it, followed by `item`. The proof is an induction. A list of one item gets a case to itself, because there the last item is also the first:

```antt,lesson=brackets/brackets/proofs/Lib.antt
pub pop-last : (xs : List ℕ) (item : ℕ)
  → get_elem? xs (length xs - 1) ≡ Some item
  → xs ≡ take (length xs - 1) xs ++ [ item ]
pop-last [] item found = grind
pop-last (x ∷ []) item found = grind
pop-last (x ∷ y ∷ xs) item found = grind (pop-last (y ∷ xs) item)

pub ruleset default_tactic = (auto, reverse-push, pop-last)
```

```console,output=brackets/brackets
$ cargo-rattle prove
...
      Proved `brackets` (5 steps, ...
...
$ target/prove/bin/brackets
Some(true)
Some(false)
Some(false)
```

Those are the answers for `(a[b]c)`, `(a[b)c]` and `((`. It's now proved for every text there is.

## The mistake that a small proof missed

Go back to the stack, and suppose that its author had written a weaker promise for `push`:

```rust,lesson=brackets/cases/stack-weak/src/main.rt
        ensures pushed { result ≡ true → length self.new ≡ length self.old + 1 }
```

"After a push, there's one more item." It's true, it's proved, and you might well approve it in a review. The stack by itself passes:

```console,output=brackets/stack-weak
      Proved `brackets` (5 steps, ...
```

Now a rival writes the stack. This one pushes a 0 whatever you give it, and it's still proved:

```rust,lesson=brackets/cases/stack-wrong-item/src/main.rt
        if self.items.len() < 64 {
            self.items.push(0);
            true
        } else {
            false
        }
```

What happens when the bracket checker uses the stack with the weak promise?

```console,output=brackets/weak-push
error: `check` has goals that its tactic doesn't prove
...
    goal loop-c-preserved, line 58 : ...
```

It's refused, although the code of both is right. `check` needs to know *what* was pushed, and the contract of `push` doesn't say. **The larger proof found a gap in the smaller contract**, and nobody had to spot it.

This changes how you review a program with many parts:

- The contracts *inside* the program check each other. If one says too little, something that relies on it won't prove.
- The contracts *at the edge*, the ones that people and other systems use, have nothing above them to check them. Those need you.

So start your review at the top. For this program, that's `check` and `balanced`. Adam Chlipala [makes this point](https://stng.substack.com/p/automatic-programming-should-be-more) about specifications in general: most of them belong to parts inside a larger system, and proving the whole system catches the mistakes in them very reliably.

A gap that nothing relies on can survive, though. If nobody ever needed to know what `push` pushed, nobody would find out.

## Recap

- Write the specification first, and test it with examples.
- Run the rival test on the top-level contract. It's the one that nothing else checks.
- Build parts with an invariant and a model, and say exactly what each function does.
- For the loop: carry on from here, and you get the whole answer.
- Search the library before proving a fact.
- When a large proof fails, the cause may be a small contract that says too little.

## Exercises

**1. Curly brackets.** Add `{` and `}`, which are 123 and 125. What has to change in the specification, in the code and in the proof?

**2. A weaker pop.** Suppose `pop` promised only that the stack gets one shorter. Would the stack still be proved? Would `check`?

**3. Review the specification.** Someone suggests that `balanced` should also be false when the text has no brackets at all. What would change for the user, and what in the program would tell you that something was wrong?

**4. Make it your own.** Choose a small program that you know well: a tax bracket, a booking rule, a password policy. Write only its specification and three examples. Then give the specification to a colleague, and ask them to play the rival.

## Solutions

<details>
<summary><strong>1. Curly brackets</strong></summary>

In `run`, add a case that pushes 125 when it sees 123, and add 125 to the closing brackets. The code gets the same two changes. The invariant and the two facts are about stacks and lists, not about which brackets there are, so they don't change at all. Add an example with all three kinds, too. The [finished version](https://github.com/jsl/rattle-book/tree/main/lessons/brackets/cases/curly) is with the other programs.

</details>

<details>
<summary><strong>2. A weaker pop</strong></summary>

The stack would still be proved, since the weaker promise is true. `check` wouldn't. It compares the closing bracket with what `pop` returned, and it would no longer know that this was the bracket on top.

</details>

<details>
<summary><strong>3. Review the specification</strong></summary>

An ordinary sentence would be reported as an error. If you change the specification, the code and the invariant together, it can all be proved again, because they agree. Nothing in the program can tell you that it's a bad idea. Only an example such as `balanced [ 97 ] ≡ true`, or a person who knows what the program is for, would stop it.

</details>

<details>
<summary><strong>4. Make it your own</strong></summary>

There's no single answer. Notice how many questions you had to ask before you could write the specification down. Each one is a question that the program would otherwise have answered without telling you.

</details>

## Where to go next

- [Lesson 9](lesson09.md) covers doing this with an AI agent.
- [Chapter 8](ch08.md) explains what Rattle did with this program between your code and its goals.
- [Chapter 12](ch12.md) explains how a proof about this source code reaches the machine code that runs.
