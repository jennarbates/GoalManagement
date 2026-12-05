# Animating the little guys, and drawing ideas the standard way

Companion to SPEAKING_MATH.md. Every video script and the engine follow it.

## Idle motion: alive, never mechanical
The learner found the old idle (a steady sine bob plus lip flap) "weird and unnatural". Rules:
- Nothing perfectly periodic. Drive idle motion from seeded smooth noise (or several slow sines at
  unrelated periods), with a different seed per character, so no two guys move in step and nothing loops.
- Breathing, not bouncing: a slow cycle of about 3-5 s that varies a little each breath; the in-breath is
  slower than the out-breath. Show it as a tiny rise of the body (1-2 px) and a very small stretch; the head
  follows a few frames later (overlapping action). No constant up-and-down hop.
- Blinks at random intervals of about 2-6 s, sometimes a double blink. Close fast (1-2 frames), open a little
  slower (2-3 frames).
- Occasional weight shift or small lean every several seconds, eased in and out, then settle.
- Listeners look at whoever is speaking and react to the line: a small nod on agreement, a lean in on a
  question, excited face on "!", head tilt when confused. Reactions start a few frames after the cue.
- Speakers: a small lean or gesture as a line starts, then settle. Mouth follows the voice: open on loud
  syllables, closed in the gaps between words and at pauses, not a fixed open/shut alternation.
- Keep resting movement small. Big moves (walking, hopping onto a node) are purposeful and eased.
- Easing everywhere: anything that moves accelerates and decelerates; no linear starts or stops.

## Queues and stacks: draw them the way textbooks and courses do
Queue (BFS):
- A horizontal row of boxes. Label the left end "front" and the right end "back" (back is also called rear).
- New items enqueue at the back: an arrow into the back end, labelled "enqueue". Items dequeue from the front:
  an arrow out of the front, labelled "dequeue". The others shuffle forward.
- Say it: "first in, first out". Everyday picture: a line at a shop or ticket counter, front at the counter.
Stack (DFS):
- A vertical column of boxes (or plates) standing on a fixed bottom, growing upward. A "top" pointer/arrow
  marks the top item.
- push puts a new item on top (arrow down onto the pile, labelled "push"); pop takes the top item off (arrow up,
  labelled "pop"). Only the top is ever touched.
- Say it: "last in, first out". Everyday picture: a pile of plates (a spring-loaded plate dispenser).
Both:
- Show the state after every single operation (empty, then each push/enqueue, then each pop/dequeue), with the
  front/back or top labels redrawn each time. Use the words enqueue/dequeue, push/pop, front, back, top on screen
  and out loud.

## Graph searches
- Node colours, the same in every video: not yet seen (white), waiting in the queue/stack (one colour), the
  current node (strong highlight), finished (another colour). Show a small key the first time.
- BFS walkthrough: the queue row next to the graph, plus a small trace table (step | queue, front to back |
  visited or layer). Dequeue one node, check its neighbours one at a time, enqueue the new ones.
- DFS walkthrough: the stack column next to the graph. Push a node when you go into it, pop when you back up.
  Analogies (a rope in a cave) must map onto the drawn stack, not replace it.
