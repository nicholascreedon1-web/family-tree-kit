# Family tree kit

**Point your AI assistant at this page and it builds your family tree.** It researches your ancestors, saves pictures of the records it finds, checks every link, and hands you the whole tree as one file you can open and share.

![The tree view: a fan chart of ancestors, coloured by family line](docs/img/tree.png)

*The pictures on this page show the invented family that comes with the kit.*

## Start with one line

Give this to your assistant:

> Read https://github.com/nicholascreedon1-web/family-tree-kit and follow START-HERE.md to build my family tree.

That is all. There is nothing to install and no account to create. It works with Claude, ChatGPT, Codex, Cursor, Gemini and any other assistant that can search the web and run programs.

## What happens next

1. **It asks what you know.** Your name, your parents' and grandparents' names, where they were from, and anything you already have, such as an old tree, papers or photos. A couple of names is enough. It takes it from there.
2. **It does the research.** It looks through public archives, old newspapers, registers and books, one family line at a time, and saves a picture of each record it finds. When a line runs dry it looks harder before it tells you so.
3. **It checks its own work.** A second assistant, which did not do the research, opens every record again and tries to prove the first one wrong. (Where your tool cannot start a second one, the same assistant does a separate pass with its notes put away.) Only what survives goes on the tree.
4. **It hands you the tree.** One file, plus a save file so that you can carry on another day with any assistant.

Expect several sittings. A family tree is a lot of looking.

## What you get

**`family-tree.html`**, a single file that opens with a double click and can be sent to your family like a photo. Inside:

| View | What it shows |
|---|---|
| **Tree** | A fan chart of ancestors around any person you choose |
| **Highlights** | The best stories first |
| **Family** | Brothers, sisters and descendants, branch by branch |
| **Artifacts** | Pictures of the records behind the tree, and your own old photographs, each with notes on what to look at |
| **Timeline** and **Places** | The stories by year, and a map of where things happened |
| **Summary** | The family history in plain words, with footnotes |

![The artifacts view: pictures of the records behind the tree](docs/img/artifacts.png)

You also get **`family-tree-save.zip`** to carry on later, and **a plain report** of what is proven, what is likely and what was not found.

## Why you can trust it

Family trees on the internet are full of confident guesses. This one is built the other way round.

- **Every ancestor is backed by a record**, and you can see a picture of it.
- **Every link is checked twice**, the second time from the record alone, without the research notes.
- **Every fact says how sure it is.** Proven, likely and uncertain are shown differently, and a lead with nothing behind it stays off the tree.
- **The assistant never invents.** "Not found" is a good answer, and the report tells you which record would settle it.
- **Living people are protected.** They appear by name only, living children are left off, and the build stops if it finds more.

## It is built for any family

The opening questions assume nothing about your family. Names can be in any script and a person can have several. A child can have two mothers, two fathers, or both birth and adoptive parents. The guide to sources starts from kinds of record that exist everywhere and how to find who holds them, with entry points for particular countries and communities kept in a separate list. The buttons are in English, and the names, stories and texts can be in any language.

## How it works, for the technically curious

There is no server, no database and no service to sign up for. The kit is a folder of plain files that an assistant works in.

```mermaid
flowchart LR
    A[You: names, places,<br/>old papers] --> B[Researchers<br/>one per family line]
    B --> C[Independent checker<br/>reopens every record]
    C --> D[(Plain data files<br/>people, sources, checks)]
    D --> E{Gates<br/>automated checks}
    E -->|pass| F[Browser test]
    F --> G[family-tree.html<br/>one self-contained file]
    E -->|fail| D
```

- **Instructions an agent can follow.** [START-HERE.md](START-HERE.md) gives the goal, the output, the process and the first message to send. [docs/agents.md](docs/agents.md) describes the team: an orchestrator, one researcher for each line, a search-harder agent for every dead end, and a separate checker, with fill-in briefs in [docs/briefs/](docs/briefs/).
- **Data as plain JSON.** People, sources, places, pictures, stories and one check row for every parent link. Every fact carries its source and its grade. [docs/data-format.md](docs/data-format.md) has the format.
- **Gates.** The build refuses to produce a tree with an unchecked link, a person with no record behind them, or a living person's details. A failed build leaves the last good tree untouched.
- **A real browser test.** The finished site is opened in a headless browser at desktop and phone sizes, in light and dark, and every view is exercised before the file is written.
- **One file out.** The styles, the chart library, the data and every picture are packed into a single HTML file that works offline.
- **Small and dependable.** Python 3 with Pillow. The browser test uses Playwright when it is there and is skipped with a plain notice when it is not.

| Command | What it does |
|---|---|
| `python3 tools/build.py --publish` | Check everything and write `family-tree.html` |
| `python3 tools/add_picture.py` | Put a picture of a record on the tree |
| `python3 tools/scorecard.py` | Show how far the tree has come and what would help most |
| `python3 tools/save.py` | Write the save file, or restore one with `--restore` |

## Where it came from

The kit was cut from a real project: one family's tree, built over about ten days of sittings, that reached 391 people across 16 generations with 127 pictures of records and 93 stories. The method that got there is what the kit teaches. Your tree will be as big as your own family's records and memory allow, and a short true one is a good one. [docs/the-target.md](docs/the-target.md) shows what each piece looks like.

## What it costs

The kit is free to use, change and share under the MIT licence ([LICENSE](LICENSE)). You pay for your own assistant's usage, and research uses a good deal of it. Many sources are free, some want a free account that you make yourself, and your assistant asks before anything costs money. It never needs your password.

## Good to know

- **Adding to a tree a relative already has?** Ask that relative: they can give you their file, or take in what your assistant finds. [docs/family-contributions.md](docs/family-contributions.md)
- **Want it on a website?** Optional, and it comes last. [docs/publishing.md](docs/publishing.md)
- **For assistants:** start with [START-HERE.md](START-HERE.md). The kinds of record to look for are in [guide/references/source-recipes.md](guide/references/source-recipes.md), and credits are in [CREDITS.md](CREDITS.md).
