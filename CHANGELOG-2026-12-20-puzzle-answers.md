# 20 Dec 2026: puzzle answers page, /answers/ (live)

Eric, 20 Dec: "Add a section on the mazes and Diveland seek for spoilers, the answers to the puzzles" (read as Dive & Seek).

- **/answers/**: 20 Dive & Seek towels and 10 mazes, each closed until opened. Dive & Seek: tap one find for a close-up and its
  spot on the towel, or "Show all 40 at once". Mazes: tap a size to see the route (each blanket size is its own maze).
  No answer image is requested before a tap. `/answers/#oi32`, `#ds-maze-02`, `#hyper-maze`, `#sea-turtle-maze` open one puzzle.
- Links: Our story menu > Puzzle answers; the Dive & Seek intro on /towels/; the Maze blankets intro on /blankets-pillows/; sitemap.
- Built by `tools/answers_page.py` from `tools/puzzle_answers.json` (finds, from each print package's Source/*_finds.json),
  `seek_towels.json` and `woven_mazes.json`. Images `img/answers/`.
- The /towels/ and /blankets-pillows/ lines were patched in the HTML and in their generators. Do not simply re-run
  `towels_page.py`: it drops the `data-buy` attributes other tools add to the page.

Checks: the 24 blanket solutions match their print files and cross no wall; 160 of 800 finds checked by eye against their labels,
all right; Hyper Maze (4,877 squares) and Sea Turtle Maze (1,151) had no answer on file and were solved from the print files, one
possible route each.

Hyper Maze: the print has a one-square gap in the wall at the bottom right, beside the DS seal (Eric, 20 Dec: fine as is). It leads out of the maze, not
to a second route inside it.

## Shop links (Eric, 20 Dec: "Yes")
A line "Stuck? The answers are here, hidden until you tap." on the 30 puzzle products' Shopify descriptions (20 Dive & Seek, 8 maze
blankets, Hyper Maze, Sea Turtle Maze), each linking to its own puzzle. Applied with `tools/desc/plan.json` + the Description apply job.

## Description fixes (Eric 18:17: "Yes for the 12 however on the blankets use my no same description design and add a dry joke")
- 12 Dive & Seek towels (OI31 to OI42): "word list at the bottom" corrected to "across the top", as printed.
- 8 maze blankets: the supplier's stock paragraph is gone. Each now has its own dry joke (the unique-description rule of 8 Dec),
  then a short fact list (woven, 100% cotton, fringed edges, three sizes each its own maze, throw / picnic / wall), then the answers link.
