# Afterword. Where the turtles stop

<p class="pin">Describes Rattle at commit <code>3237c1496</code> (17 December 2026).</p>

This book's title is a joke with a serious edge. "Turtles all the way down" is the old story of a world resting on a turtle, resting on another turtle, without end. Rattle's ambition is to put proofs where the turtles are: from a contract in AnTT, through MIR's semantics, through a backend that proves each rewrite, down to the bytes of an x86 executable running on a model of the processor and of Linux.

The proofs do go a long way down. But every chapter also found a place where they stop, and Rattle's documents name each one. It's worth collecting them, because a reader who knows where the edges are can use the middle with confidence.

**At the top, the statement.** Chapter 15's subject. A theorem is about what its contract says, read the way the compiler reads it. People have to want the right thing and check that the text says it.

**At the sides, the trusted base.** AnTT's kernel, elaborator and cache. The front end that turns source into MIR, which the threat model says "silently miscompiles some programs."[^a1] The driver, the build, and the bootstrap (Chapters 7, 11 and 14). Rattle's response isn't to claim these are perfect. It makes them small where it can, makes clever components untrusted by checking their output, and keeps a public record of what has gone wrong.

**At the bottom, the machine.** The proofs end at a model of x86 and Linux "whose match with the real ones is tested, not proved" (Chapter 12).[^a2]

**And running through all of it, resources.** This is where the book began. A reader asked how a program can run out of memory while its theorem still holds. Chapter 1's answer is that running out is part of the program's *meaning*, by two routes. MIR's semantics names the few operations that may run out of room, in its definition `runs_out`: reserving a stack frame, scope or table, allocating stack, and finding a thread local.[^a3] At each of these a run may stop with a stack or table overflow, at a point the source can't predict. The heap is different. Running out of heap is an explicit `abort heap_overflow` in library code (`alloc`'s `out_of_memory`), which the allocator executes when, for example, Linux refuses memory or by its own choice.[^a4] That run is allowed because Linux may refuse. A theorem covers every behavior the semantics allows, so it covers both routes, the way a partial-correctness triple covers a loop that never ends. What the proof rules out is the other kind of failure: the wrong answer, the corrupted byte, the undefined behavior. A contract can also rule out the heap abort with a limit, and then the proof must show it is unreachable, as in the test program whose verdict "says that it never aborts for lack of heap."[^a5] No contract can yet rule out running out of stack. A verified Rattle program is right whenever it speaks and stops when it can't go on. Whether it has enough stack to get far enough to speak is a question for running it.

Seen from the end of the book, these limits share a shape. Each marks the boundary between what can be *checked* and what has to be *chosen* or *observed*. The kernel checks proofs. People choose specifications. Running the program observes whether the machine and its resources behaved. Rattle's real contribution is to draw those boundaries sharply, write them down, and push the checked region as far as it currently goes. As machines take over more of the proving, the checked region will keep growing. The other two, choosing and observing, are what remains of the engineer's job, and in my view it's the more interesting part.

## Notes

[^a1]: rattle/docs/THREAT_MODEL.md:63.
[^a2]: README.md:74.
[^a3]: rattle/logic/semantics/machine/src/Machine.antt:57–64, which begins "Only these operations can run out of room."
[^a4]: rattle/library/alloc/src/alloc.rt:52, `pub fn out_of_memory() -> !`.
[^a5]: rattle/tests/programs/allowing/frugal/src/main.rt:4.
