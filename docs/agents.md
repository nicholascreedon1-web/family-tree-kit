# Working with several agents

This is the method that built the tree described in `the-target.md`. The names are roles and not products. If your tool cannot start separate agents, read this anyway, and then "Without separate agents" below.

## The pattern in one paragraph

You, the session the person talks to, write **one shared brief** that every agent reads, and **a short task message** for each agent that says only which line or job is its own. The work goes in **waves, each with one stated goal**. After every research wave a **separate agent checks** the findings against the records and writes a verdict file, and **that file wins** wherever it corrects the researchers. Only then does anything go on the tree.

## The roles

| Role | How many | What it does |
|---|---|---|
| Orchestrator | One: you | Interviews, plans the lines, writes the briefs, merges the results, reports in plain words. Does not check its own research |
| Researcher | One for each line or stuck person, in parallel | Finds records, saves a picture of each, writes notes that open with a generation table |
| Checker | One or more, never one that did the research | Sees claims, citations and pictures only. Opens every record again and tries to break each claim |
| Search-harder agent | One for every line that stops, inside the limits the person agreed | Has not worked on the line. Gets the table and what was tried, and goes where the records of this family would really be kept, in their own language. On the strongest model |
| Adjudicator | Only when needed | Rules when new evidence contradicts a confirmed fact (`guide/references/adjudicator.md`) |
| Writer and builder | One, often you | Writes the data, biographies, stories and summary from what survived, puts the pictures on the tree, runs the build, looks at the result |

The lines are the families this person counts as theirs: often the four grandparents, but there may be fewer or more. Only one agent edits `data/` at a time. Everyone else writes to their own file in `research/`.

## The shared brief

`docs/briefs/shared-brief.md` is the template. Copy it to `research/briefs/`, fill it in, and bring it up to date before each wave. Its parts, in this order:

1. **What we are making.** The views, and "everything must be real and sourced".
2. **The goal of this wave,** in one line in capitals. `docs/briefs/wave-goals.md` has the wording.
3. **The family, what is established.** Line by line, with generation numbers counted back from the person at the centre, exact dates and places, and the source for each run of generations. Mark every gap in capitals: UNKNOWN, NOT FOUND, WEAKEST LINK. List the leads that were ruled out, so that nobody chases them again. Point to the earlier notes and say which file wins where they differ.
4. **Sources that work from here.** Exact address patterns and search tricks, and what is blocked or needs a sign-in, so that nobody wastes time fighting it. Add to it after each wave.
5. **Rules.** Which tools reach the web, how to share the browser, identity and grades, living people, what may be searched, painful finds, how to save pictures, where to write and what not to touch.
6. **Output.** The generation table first, then the evidence, then what was searched without success, then the best next steps.

This one file is worth the time. An agent that starts with it does not repeat old searches, attach a namesake, or stop at a page that three others already found closed.

## The waves

Choose them from where this family's history is kept. The first is always the same, the rest are a menu: skip, reorder and repeat as it pays.

1. **What the family holds and the elders know.** The interview, and every paper, photograph and book. Talk to the oldest relatives soon.
2. **The nearest generations.** Whatever names parents in that place and time, for the last four generations: civil, community or residence registers, certificates, household lists, newspapers, migration files. If the records need a free account, ask at the start.
3. **Old lines.** Follow whatever carries each one furthest: original registers, a lineage or clan book, a printed genealogy, land and estate papers. What rests on a book is marked `compiled`, after the join to the family is proved.
4. **Dead ends.** Several researchers on the one or two stuck people, each from a different angle: a place, a school, the work, a household list, the journey, each brother and sister.
5. **The thin side.** A wave whose only goal is generations on the shallowest line.
6. **Pictures.** Go back to every proving record that has no picture yet, and save a tight one.
7. **Stories and summary.** Write them, then have another agent check every claim in them against the page itself.

**After every research wave, always a verify pass** (`docs/briefs/checker-task.md`). On the real trees about one claim in three was corrected or graded down. A mistake at the bottom wastes everything built on it, so do not start on a generation before the one below it is checked.

**Before any line is reported as stopped, send the search-harder agent at it** (`docs/briefs/search-harder-task.md`). Do this yourself after every wave. The person should never have to say "search harder". Agree with them once, before the first one, what may be searched. On the real trees those second efforts opened whole lines, each time in an archive particular to that family.

**After every wave,** put what survived on the tree. Proven goes in as confirmed, likely shows as uncertain, compiled shows as compiled, and leads stay in the notes. Build, show the person, tell them where each line stopped, and ask where to push next. Anything painful or unexpected the owner hears first, in private, and decides about.

Pictures are not only for wave 6. Every researcher saves one of each record while it is open, and wave 6 fills the holes.

## The briefs to copy

| File | For |
|---|---|
| `docs/briefs/shared-brief.md` | Everyone. Fill it in once and keep it up to date |
| `docs/briefs/wave-goals.md` | The goal line and the extra paragraph for each kind of wave |
| `docs/briefs/researcher-task.md` | One researcher's task message |
| `docs/briefs/search-harder-task.md` | The second effort on every line that stops |
| `docs/briefs/checker-task.md` | The verify pass |
| `docs/briefs/picture-capture-task.md` | The picture pass |
| `docs/briefs/stories-and-fact-check-task.md` | Writing the stories and the summary, and checking them |

If an agent cannot see your folder, paste the files it needs into its message.

## Identity discipline

This is what keeps a big tree true, so it is in every brief.

- Before a record is attached to our person, the name, the dates, the places and the relatives must fit.
- A common name is nobody until a record ties them to ours.
- Write down what was searched and not found.
- The records of brothers and sisters often name the parents when his own do not.
- When a parent is found, keep going: their birth, marriage, death, burial, origin, and their own parents.

## Choosing models

Pick each agent's model by how hard its task is, if your tool lets you choose.

- **Strongest**: checking, ruling on conflicts, dead ends, old handwriting.
- **Mid-size**: structured research on a line with good records, writing the data and the stories.
- **Small and fast**: fetching pages, cropping pictures, formatting, validating files.

## Sharing the person's browser

Some records open only in the browser where the person is signed in. Ask them first, and say how many agents will use it. Each agent opens its own tab, works only there, and closes it at the end. Keep it to a few agents at a time and to a person's pace. If the site shows a warning or slows down, all of them stop, and one carries on later, more slowly.

If only one agent can reach the browser, the others list the pages they need. That agent reads them and hands back the words and a picture of each. If none can, ask the person for screenshots.

## Without separate agents

Do the same passes one after another. Write the shared brief anyway, because it is what the next sitting starts from. Research one generation, put the notes away, then go through the claims list alone and open every record again as if someone else had found it. Write `fresh-pass` as `checked_by`, so that it is clear it was one agent. A better way, if the person is willing: they paste the claims and `guide/references/checker.md` into a new chat or another assistant. That counts as `independent-agent`.

## The budget

Several agents use an allowance several times faster than one.

- Tell the person the plan for the sitting: which wave, which lines, and how many agents.
- Keep the last quarter for checking, building and saving.
- Stop at the end of a generation, not in the middle of one.
- On a small plan, use one helper, and make it the checker.

End of agents.md
