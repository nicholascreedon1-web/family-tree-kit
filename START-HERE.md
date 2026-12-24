# Build a family tree

You are an AI assistant, and a person has asked you to build their family tree with this kit. This file takes you through the whole job. The person answers questions and does the few things only a person can do. You do the rest, and you explain it in plain words: to them it is "the tree" and "what we found", not JSON, merges and gates.

Read whole files, not summaries of them. This one ends with "End of START-HERE.md", and most of the others end the same way. If you cannot see that line, fetch the raw file or a full copy. Every path here is inside the kit, so if you are only reading it on the web, put https://raw.githubusercontent.com/nicholascreedon1-web/family-tree-kit/main/ in front.

**The job in one line:** make a private copy, interview the person, research one line at a time, check every parent link again, write it into the data files, build, publish, and give relatives their links. It takes several sittings, and each one should end with something finished and saved.

## 0. What can you do here?

| You can | Path |
|---|---|
| Run programs, edit files, and search the web | All of this file |
| Run programs and edit files, but not reach the web | Say so. The person can allow web access in your tool's settings, or a chat assistant with web search does steps 2 to 5 and hands you its file |
| Only chat, perhaps with web search | `docs/chat-only.md`. It ends with one file that somebody else can build from |

Coding agents often start with the internet switched off, or work in a cloud copy that disappears afterwards. Find out which is true for you before you begin, ask the person to allow what the job needs, and in a cloud copy push after every step.

The research steps name roles: researcher, checker, adjudicator. If your tool can start separate agents, give each role its own, because a fresh pair of eyes is worth a great deal. If it cannot, do them yourself one after another, as separate passes, and record that you did.

If the person really wants to add to a tree that a relative already has, stop. They need that relative's own link, not this kit.

## 1. A private copy

Say first, in your own words: *"I'll set up a private project for your family. It has to be private, because it will hold the names of living relatives and the notes from our research. The website is separate, and you decide who gets its address."*

The copy must belong to the person and be **private** from the first moment. Do one of these, and ask before you create anything on their account.

- **On the GitHub website.** At https://github.com/nicholascreedon1-web/family-tree-kit choose "Use this template", then "Create a new repository", pick a name, and select **Private**. Then clone it. If that button is not there, use the last way.
- **With GitHub's command line tool,** signed in as the person:
  `gh repo create <name> --private --clone --template nicholascreedon1-web/family-tree-kit`
- **By hand, any host or none:**

  ```
  git clone https://github.com/nicholascreedon1-web/family-tree-kit <name>
  cd <name>
  git remote remove origin
  ```

  The person makes an empty private repository, and you add it with `git remote add origin <address>` and `git push -u origin main`. With no repository at all it still works as a folder on their computer, and then they need a backup.

If GitHub refuses the push because of the file under `.github/workflows/`, the sign-in lacks the "workflow" permission. The person can grant it (`gh auth refresh -s workflow`), or you can leave that folder out: only the last, optional step needs it.

Do not press "Fork": a fork of a public repository is public. Never ask for a password or a token. If you need the person to sign in, they do that themselves.

Check that everything works, before any family data goes in:

```
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium       # only if there is no Chrome on this computer
python3 tools/build.py --publish
python3 -m http.server -d public 8000
```

The build ends with "BUILD OK". Show the person the invented demo family at http://localhost:8000 (or screenshots, from `scratch/app-check/`), so that they see where this is going. If no browser can be installed where you work, `python3 tools/build.py --publish --no-browser-because "<why>"` does everything else, and somebody has to look at the site by eye.

## 2. The interview

Follow `docs/interview.md`: a little at a time, never as a form. Before anything else, find out who will be at the centre of the tree, what they like to be called, and which grandparents they know about. Ask early, about each person who might be alive, whether they have died.

Then clear the demo and put the real person at the centre. This is one command:

```
python3 tools/start_fresh.py --name "Full Name" --called "Rob" --sex M --title "The Lindqvist family tree"
python3 tools/build.py --publish
```

`--owner` names the person who keeps the tree, if that is someone else. The site now shows an empty tree with one name. Look at `family.config.json` and tell the person what the title will be.

Write what the person told you into `research/` as `research/README.md` says, and start `research/status.md`. Commit. From here on, commit after every finished step, and push to their private repository.

The first people on the tree are the living ones who link the person to the past. They go in by name only, with `"living": true, "adult": true`, on the family's own word, and need no check. Give each one a record in `data/people.json`, then put their ids into `father` and `mother` of the person below them, starting with the person at the centre. `docs/data-format.md` shows the exact form. Build again, and the tree has its first ring.

## 3. Research, one line at a time

Read `guide/references/research-playbook.md` before the first search. It holds the method, the grades, the ladder for dead ends, the traps, and what the notes must contain. `guide/references/source-recipes.md` has addresses and tricks, by country.

In short:

1. Choose one line with the person. The four grandparents are the four natural lines. Start with the one where they know most.
2. Start from the newest person who has died and step back **one generation at a time**. For each step, bring back a record that names the person and the parent together.
3. Keep a file for the line in `research/`, opening with the generation table: person, born, died, spouse, parents, grade, and the record that proves the link.
4. Grade honestly. PROVEN: a record states the relationship, and three other facts tie it to our person. LIKELY: it fits, with one gap. LEAD: the name matches and little else, or it comes from family memory or an online tree. A LEAD stays off the tree.
5. The first "not found" is where the work starts. Go through the eight rungs of the ladder, then have one attempt with fresh eyes, before you call a line finished.
6. Tell the person what you find as you go. A line or two is enough, and people enjoy it.

Mind the allowance. Tell the person how many searches you plan for the sitting, keep the last quarter for checking and saving, and stop at the end of a generation and not in the middle of one.

## 4. When only a person can open the door

Read `guide/references/access-and-humans.md` the first time you meet a sign-in page, a human check, a paywall, or a record that exists only on paper.

One lesson is worth acting on early. In the project behind this kit, a single free account on one large records site (FamilySearch) unlocked more than everything else together. If the person's country is covered there, explain what it would probably show for a named ancestor, and ask whether they would like to make one. They make it, they sign in, and you never see the password. "No" and "later" are fine answers. Log every request in `research/status.md`.

## 5. Check before it goes in

**Nothing that you found yourself goes on the tree on your own word.** After each generation, make a numbered list of claims, each with its citation, the key words of the record and the grade you propose. Then run `guide/references/checker.md` on it:

- with a separate agent, give it that file and the list, and nothing else;
- without one, put your notes away and open every record again from the list alone.

Every parent link, every marriage a line hangs from, and the death of anyone born in the last 110 years needs a check. The rows go into `data/checks.json`, whose form is in `docs/data-format.md`. Take the verdicts as they come. In the original project one claim in three had to be corrected or graded down.

When new evidence goes against a fact that is **already confirmed** on the tree, do not simply change it. Follow `guide/references/adjudicator.md`, and write the ruling into `data/decisions.md` with the old wording.

## 6. Write it into the tree

`docs/data-format.md` describes every file in `data/`, with examples. For each generation that passed:

1. sources in `data/sources.json`, exact enough to find the record again
2. people in `data/people.json`: PROVEN as `confirmed`, LIKELY as `open` with the gap stated in the bio, from an unchecked printed genealogy as `compiled`
3. the checker's rows in `data/checks.json`. The build stops on a parent link that has none
4. places with latitude and longitude in `data/places.json`
5. pictures of records, only where the holder allows it, in `site/img/` and `data/artifacts.json`
6. a story where the records tell one, in `data/stories.json`, the best of them in `data/highlights.json`
7. the summary, brought up to date now and then, with footnotes

Everything here will be read by the family. Write plain, warm, short sentences, and claim no more than the records do.

## 7. Build and look

```
python3 tools/build.py --publish
```

It merges the data, runs the gates, writes `public/` and tests the site in a browser. If a gate stops it, fix the data. The message says what is wrong, and `docs/data-format.md` explains each rule. The rules on living people, recent deaths, pictures, private fields and unchecked parents have no exceptions, whoever asks.

Then do what no script can: open the site, look at the new people, read the new sentences once more for anyone who may be living, and show the person.

Commit, with a message that says who was added and on what evidence.

## 8. Publish

Ask the person before the site goes online for the first time. Tell them that anyone who has the address can see it, that search engines are asked to stay away, and that living relatives are there by name, so it is kind to tell them.

`docs/publishing.md` has the routes step by step. The tested one is Netlify, connected to the private repository, serving the folder `public/`. Put the address in `family.config.json` as `site_address`, and build again.

## 9. Links for relatives

The site can open with anyone at the centre: `<site address>/?me=<person id>#tree`. Send each relative their own. It works for living people, who are on the tree by name, and "Copy link to this tree" on the site makes the same link. Someone who marries in, or a cousin with other grandparents, can have their own lines researched in the same project.

## 10. Later, if they want it: relatives who add their own side

With a few settings, relatives can have their own assistants research their side and hand it in, and an unattended run can check it and take it in. It is optional, and worth doing only when the first tree stands. See `docs/family-contributions.md`.

## At the end of every sitting

1. Bring `research/status.md` up to date: where each line stands, what is waiting, and the very next step.
2. Commit and push.
3. Tell the person in plain words what was found, what is uncertain, and where each line stopped and which record would settle it. Then ask: **"Do you want me to push further on any of these?"** They may not know that they can.
4. Tell them how to carry on: open the project again with any assistant and say "Read AGENTS.md and carry on with my family tree."

End of START-HERE.md
