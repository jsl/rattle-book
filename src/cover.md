<div class="cover">
<section class="opening">
<div class="opening-words">
<h1 class="title">Proofs All the&nbsp;Way Down</h1>
<p class="promise">Learn to prove what your programs do, then follow those proofs through the compiler, down to the bytes that run.</p>
<p class="what">A free book about <strong>Rattle</strong>, a language like Rust in which a program can carry a proof that it keeps its contract, and a machine checks the proof. You don’t need to have proved anything before.</p>
<p class="actions"><a class="start" href="lesson01.md">Start with Lesson 1</a> <a class="play" href="https://rattleshed.dev/playground/">Try a proof in the playground</a> <a href="download.md">EPUB and PDF</a></p>
<p class="credit">Written by AI agents. Directed by Justin Leitgeb. <a href="about.md">Who made this book</a></p>
</div>
<figure class="descent">
<svg viewBox="0 0 568 380" role="img" aria-label="Triangles nested inside each other, pointing down. From the outside in: your contract, the compiler’s intermediate code, the bytes of the program, a model of the processor. At the center, what you still trust.">
<g class="lines"><path d="M4 4h560L284 373z"/><path d="M54 48h460L284 351z"/><path d="M104 92h360L284 329z"/><path d="M154 136h260L284 307z"/></g>
<path class="core" d="M239 194h90L284 253z"/>
<g class="words"><text x="284" y="33">your contract</text><text x="284" y="77">intermediate code</text><text x="284" y="121">the program’s bytes</text><text x="284" y="165">a model processor</text></g>
</svg>
<figcaption>Rattle’s proofs run from the contract you write to the bytes of the program, on a model of the processor. The last pages ask <a href="afterword.md">what’s left at the bottom</a>.</figcaption>
</figure>
</section>
<section class="half">
<header>
<h2>Learn Rattle</h2>
<p>Nine lessons and two level-ups, from judging a proof to working with an AI agent. Every program in them is checked by a real release.</p>
</header>
<ol class="lessons">
<li><a href="lesson01.md"><b>1</b> Can you trust this proof?</a></li>
<li class="level"><a href="levelupa.md"><b>A</b> Level-up: Thinking in functions</a></li>
<li class="level"><a href="levelupb.md"><b>B</b> Level-up: Thinking in ownership</a></li>
<li><a href="lesson02.md"><b>2</b> Contracts</a></li>
<li><a href="lesson03.md"><b>3</b> Reading a refused proof</a></li>
<li><a href="lesson04.md"><b>4</b> Loops and invariants</a></li>
<li><a href="lesson05.md"><b>5</b> Borrows in contracts</a></li>
<li><a href="lesson06.md"><b>6</b> Types with invariants and models</a></li>
<li><a href="lesson07.md"><b>7</b> A proof by hand</a></li>
<li><a href="lesson08.md"><b>8</b> A project from start to finish</a></li>
<li><a href="lesson09.md"><b>9</b> Working with an AI agent</a></li>
</ol>
</section>
<section class="half">
<header>
<h2>How Rattle works</h2>
<p>Fifteen chapters on the ideas inside the compiler: where each came from, how other languages handle it, and what Rattle does. If you know some type theory or verification, you can <a href="ch01.md">start here</a>.</p>
</header>
<div class="parts">
<div><h3>What a proof is about</h3><ol>
<li><a href="ch01.md"><b>1</b> What a verified program promises</a></li>
<li><a href="ch02.md"><b>2</b> Meaning as a tree</a></li>
<li><a href="ch03.md"><b>3</b> Memory is bytes, pointers have pasts</a></li>
<li><a href="ch04.md"><b>4</b> Threads and what each one has seen</a></li>
</ol></div>
<div><h3>The front end</h3><ol>
<li><a href="ch05.md"><b>5</b> Use it exactly once: linear types</a></li>
<li><a href="ch06.md"><b>6</b> Generics without copies</a></li>
<li><a href="ch07.md"><b>7</b> The untrusted borrow checker</a></li>
<li><a href="ch08.md"><b>8</b> From code to goals</a></li>
</ol></div>
<div><h3>The logic</h3><ol>
<li><a href="ch09.md"><b>9</b> Separation logic and ownership</a></li>
<li><a href="ch10.md"><b>10</b> Proving that things finish</a></li>
</ol></div>
<div><h3>The backend</h3><ol>
<li><a href="ch11.md"><b>11</b> Proving a compiler versus checking its output</a></li>
<li><a href="ch12.md"><b>12</b> Down to a model of the machine</a></li>
</ol></div>
<div><h3>The proof language</h3><ol>
<li><a href="ch13.md"><b>13</b> Dependent types and the cubical turn</a></li>
<li><a href="ch14.md"><b>14</b> Who checks the checker</a></li>
<li><a href="ch15.md"><b>15</b> When machines write the proofs</a></li>
</ol></div>
<div><h3>At the back</h3><ol>
<li><a href="afterword.md">Where the turtles stop</a></li>
<li><a href="appA.md"><b>A</b> The trust ledger</a></li>
<li><a href="appB.md"><b>B</b> Reading a Rattle contract</a></li>
<li><a href="review.md"><b>C</b> How this book was checked</a></li>
</ol></div>
</div>
</section>
<section class="before">
<p><strong>New here?</strong> <a href="introduction.md">Why Rattle, and why now</a> makes the case in one page. <a href="preface.md">How to use this book</a> helps you choose what to read.</p>
</section>
</div>
