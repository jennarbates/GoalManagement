# Saying maths and code out loud in the lesson videos

The video scripts are heard, not read. The on-screen text stays exact; this guide is about the words the
narrator SAYS. Follow it in every script, and teach speech.py's cleaner the same readings.

## The learner's own rules
- Letters are just their names: "a", "b", "n", "m", "x". Never "little a", "big N", "capital", "lowercase".
- Don't repeat a letter to point at it ("a... a is a node"). Say it once.
- Single letters must sound like the letter. The engine may respell for the voice (a lone "a" is spoken as
  "eigh" so it isn't read as "uh"; "I" as a name, not the pronoun), but the script text just says "a".

- Define every term and abbreviation out loud the first time it comes up, before using it: say the full name
  and what it means in plain words ("BFS stands for breadth-first search: we search wide first"), with the full
  name on screen as it's said. Repeat the full name once in recaps.

## Principles (from spoken-maths practice: MathSpeak, ClearSpeak, Chang's Handbook for Spoken Mathematics)
1. Grouping is the real danger, not word choice. "x plus y squared" can mean two different things. Make the
   grouping audible: "x plus y, all squared", "a over the quantity b plus c", or just reword it.
2. Say what it means when that's clearer than reading symbols: "the length of v", not "double bar v double
   bar". The picture shows the symbols; the voice explains them.
3. One reading per symbol, every time, across all videos (consistency is what the research finds missing in
   classrooms). Use the table below.
4. Keep expressions short when spoken. Break a long formula into steps ("First multiply the tops. Then the
   bottoms. Then add.") rather than reading it in one breath.
5. Never read punctuation or brackets ("open paren", "comma", "slash").

## Readings to use
| Written | Say |
|---|---|
| 5 - 3 | five minus three (subtraction is "minus") |
| -3 | negative three (a sign is "negative") |
| -(-2) | the negative of negative two |
| x², x³, xⁿ, 10⁶ | x squared, x cubed, x to the n, ten to the sixth |
| √25 | the square root of twenty-five |
| a/b, 1/2, 3/4 | a over b, one half, three quarters ("divided by" when it's an action) |
| (x + y)² | x plus y, all squared |
| a/(b + c) | a over the quantity b plus c |
| f(x), h(x), J(θ) | f of x, h of x, J of theta |
| a_i, x₁ | a sub i, x one |
| u · v | u dot v |
| ‖v‖, |v| for a vector | the length of v (absolute value only for plain numbers: "the absolute value of x") |
| (3, 2) as a vector | the vector three, two |
| θ, Σ, π, μ | theta, the sum of ..., pi, mu |
| ≤, ≥, ≠, ≈ | is at most / less than or equal to, is at least, is not equal to, is about |
| → | goes to |
| ∈ | is in |
| O(n), O(m + n), O(n log n) | big O of n, big O of m plus n, big O of n log n |
| 0.5, 0.25, 127.5 | zero point five, zero point two five, a hundred and twenty-seven point five |
| 2,073,600 | two million, seventy-three thousand, six hundred |
| 90°, 20 s, 6 GB | ninety degrees, twenty seconds, six gigabytes |
| 2 x 5 (times sign) | two times five |
| 1-3 as a range | one to three |
| edge a-b | the edge a b (or "a to b") |
| path a-b-c | a, then b, then c |

## Code
- Say what it does, then the shape: `out[i] = a[i] + b[i]` → "out at i is a at i plus b at i".
- `x[i]` → "x at i"; `=` (assignment) → "is" or "gets"; `==` → "equals"; `+=` → "goes up by".
- `range(4)` → "range four" (0 to 3); `kernel[1, 4](a, b, out)` → explain: "launch the kernel with one block
  of four threads, on a, b and out".
- `cuda.threadIdx.x` → "cuda thread index x". `@cuda.jit` → "the cuda jit decorator".
- Names with underscores: say the words ("thread index").

## Common mistakes to avoid
- Ambiguous grouping (see principle 1). If you can't make it clear in one breath, split it into steps.
- "x two" for x², "e x" for eˣ: use squared / to the.
- Switching between "minus" and "negative" for the same thing.
- Reading ‖v‖ or |v| on a vector as "absolute value".
- A range "1-3" or edge "a-b" read as "one minus three" / "a minus b".
- "point" vs "dot": decimals are "point", the dot product is "dot".
- "x" the letter vs "×" times: never use "x" as a spoken times sign.
- Big numbers read digit by digit or with "comma".
- Roman numerals, "e.g.", "i.e.", "etc.": write the words instead.
- TTS traps: a lone "a" (reads "uh"), "I", "US", "IT", "lead", "read", all-caps words (spelled out),
  units glued to numbers ("6GB"). Check how the voice says single letters and abbreviations.
