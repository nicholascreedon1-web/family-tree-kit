# The research packet

One file carries everything a session found, so that somebody else can check it and put it on the tree. It is JSON. The person never needs to read it. It is also the save file: update it after each generation, so that the next sitting can pick up from it. `assets/example-packet.json` is a complete invented example, and the quickest way to see the shape. It hangs from the kit's demo family, so in a real tree the validator will say that its anchor is missing.

Grades are explained in `research-playbook.md`, verdicts in `checker.md`, and who counts as living in `GUIDE.md`.

## Top level

```json
{
  "packet_version": 2,
  "contributor": {"name": "", "relationship": "how they are related, in their words"},
  "date": "2027-01-15",
  "index_date": "the date in the last line of tree-index.tsv",
  "branch": "one line saying what this packet covers",
  "anchor": {"tree_ids": ["ids of the people on the tree that this hangs from"], "note": ""},
  "check": {"mode": "fresh-pass", "summary": "", "claims": []},
  "people": [], "changes": [], "sources": [], "stories": [], "images": [],
  "leads": [], "rejected": [], "family_knowledge": [], "generation_table": [], "line_ends": [],
  "access_requests": [], "living_links": [],
  "searched_without_success": [], "notes_for_maintainer": [], "next_steps": []
}
```

Every key is present, with an empty list where there is nothing.

`anchor.tree_ids` has more than one id when the branch joins the tree in more than one place. It is empty only when the line is entirely new and joins through the living contributor. Then `note` says so and `living_links` shows the join.

## check

`mode` is `independent-agent` (a separate agent checked), `fresh-pass` (you checked your own work in a second pass) or `none`. Use `none` only when `people` and `changes` are both empty, as in a first sitting with memories, leads and next steps. That packet is worth handing in.

There is one row in `claims` for each parent link, each marriage that a line hangs from, each change, and the death of anyone born in the last 110 years.

```json
{"n": 1, "about": "quillfeather-percival-1919", "link": "father", "to": "quillfeather-horatio-1891",
 "claim": "the exact statement", "sources": ["source ids"], "seen_as": "image",
 "read": "key words the checker read, as spelled", "ties": ["age", "street", "wife's name"],
 "against": "what was searched for a contradiction, and the result",
 "verdict": "confirmed", "grade_after": "PROVEN", "correction": ""}
```

- **about**, **link**, **to**: `link` is `father`, `mother` or `spouse` (with the other person's id in `to`), `death`, `fact`, or `change`. For a change, `about` is `change 1` for the first entry in `changes`, and so on.
- **seen_as**: `image`, `index`, `snippet` or `notes-only`. `notes-only` can only be `not checked`. If the best sighting is `index` or `snippet`, the bio says so.
- **grade_after**: `PROVEN`, `LIKELY` or `LEAD`, and empty when the verdict is `wrong`. PROVEN needs the verdict `confirmed` or `corrected` and at least one source that is not family memory, an online tree, DNA, or a closed source described too vaguely to find.
- **summary** is counted from the rows and always reads like this: `6 claims: 2 confirmed, 2 corrected, 1 not confirmed, 1 wrong, 0 not checked`.

## people

New people who have died. Anyone already on the tree is referred to by the id in the index and not repeated.

```json
{"id": "surname-given-1850", "name": "Full name as usually written", "sex": "M",
 "born": {"date": "1850-03-02", "place": "Town, State or County, Country"},
 "died": {"date": "abt 1911", "place": ""},
 "father": "id or empty", "mother": "id or empty",
 "spouses": [{"id": "", "date": "", "place": ""}],
 "bio": "Two to five plain sentences. What the records show about the life, and what is uncertain.",
 "grade": "PROVEN", "sources": ["source ids for the facts above"],
 "death_evidence": [], "possible_match": "", "match_note": ""}
```

- **id**: lower case Latin letters, `surname-given-birthyear`, with `u` for an unknown year. A year that is only "about" is written as it is, without "abt". Use the family name they were born with, if they had one and it is known, and otherwise whatever names tell the person apart. Never make up a surname. Once an id is on the tree it never changes, even if the name or the year turns out to be different. The year in it is only a label.
- **name**: as the family says it, in any script. **sex**: `M`, `F` or empty.
- **father**, **mother**: two slots, and either may hold any parent. A packet has no fields for other names, for the kind of parent, for further parents or for the status `told`. Put those in `notes_for_maintainer`, and the owner's assistant adds them.
- **dates**: `1850-03-02`, `1850-03` or `1850`, with `abt`, `bef`, `aft` or `bapt` in front if needed, or `abt 1841 to 1846`. Use `bapt` when the record is a baptism. Leave empty when unknown, and never guess.
- **grade**: how sure it is that this person belongs on this tree. PROVEN needs an unbroken chain of PROVEN links back to someone already there. If a person is solid but a parent link of theirs is LIKELY, the doubt sits on the parent, and the bio states it.
- **death_evidence**: sources for the death. Required for anyone who counts as living without it, together with a `death` row in the check. Family memory is not enough.
- **possible_match**: the id of someone who may be the same person, with the reason in `match_note`.
- A person with neither parent named needs an entry in `line_ends`.

## changes

```json
{"tree_id": "existing id", "field": "died.date", "current": "what the index says now", "proposed": "what it should say",
 "reason": "one or two sentences", "grade": "PROVEN", "sources": ["source ids"]}
```

`field` is `name`, `born.date`, `born.place`, `died.date`, `died.place`, `father`, `mother`, `spouse`, `bio` or `status` (to `confirmed` or `open`). To put a new parent on someone already on the tree, add the parent to `people` and propose the link here. A change to anything already confirmed goes to the Adjudicator, so cite the best record you have and say in `reason` why the old evidence was wrong.

## sources

```json
{"id": "short-id", "title": "What the record is, with volume, page and line", "author": "who made or holds it", "year": 1892,
 "url": "address of the record or the nearest stable page", "kind": "record", "access": "open", "accessed": "2027-01-15",
 "quote": "a few key words as written"}
```

`kind` is `record`, `census`, `newspaper`, `book`, `web`, `testimony` (a witness's statement, a victims' list, a memorial book, a funeral programme), `lineage` (a clan or lineage book, or a community's register of a line), `tree` (someone's online tree), `dna` or `family` (what the family tells, even in print). The last three never prove a link. Quote records in their own language, with a translation. A certificate, funeral card, obituary or gravestone photograph that the family owns is a `record` or a `newspaper`, and not `family`. `access` is `open`, `free-account`, `paid` or `offline`. The title must be exact enough to find the record again without your session.

## stories and images

```json
{"year": 1864, "date": "spring 1864", "title": "", "text": "Three to six sentences.", "people": ["ids"], "sources": ["ids"]}
{"file": "name-of-file.jpg", "title": "", "source_url": "", "holder": "", "licence": "", "may_publish": true, "people": ["ids"]}
```

A story is a short true episode built only from sources.

**Pictures are key.** List one for every record you read, from whatever site it is on: a download, a screenshot cropped to the entry, a phone photo, a family photograph. `file` is the exact name of the picture handed in beside the packet. `source_url` says where it came from. For the family's own, write "family photograph". Without it, `holder` should say who has the original, and the validator warns if both are empty. `licence` may stay empty. `may_publish` is `true`, and `false` only when the family wants to be asked before it is shown.

## living_links

Living adults who link the contributor to the tree, and the contributor. A link from one of them to someone who has died shows as uncertain on the site until a check row proves it from a record, as "Links through living people" in `research-playbook.md` explains. The rule is in `GUIDE.md`.

```json
{"id": "surname-given", "name": "Name only", "sex": "F", "father": "id or empty", "mother": "id or empty", "adult": "yes", "own_view": "yes"}
```

`adult` is always `yes`, and anyone living who is under 18 is left out. If you can see that the person is on the tree already, use the id they have there. `father` and `mother` may be ids from the index, from `people`, or from another entry here. `own_view` is `yes` for a contributor who will be the centre of their own view.

## The other lists

- **generation_table**: `{"person": "id", "born": "", "died": "", "spouse": "", "parents": "", "grade": "", "proof": "the record that proves the link"}`. One row for each person who has died, oldest last. An empty cell shows what to look for next.
- **line_ends**: `{"person": "id", "missing": "parents", "state": "paused", "attempts": 1, "tried": ["1 spellings: Lindqvist, Lindquist, 1870 to 1900, empty"], "would_settle": "the 1931 death certificate"}`. `state` is `exhausted`, `waiting` or `paused`. The ladder in the playbook gives the rungs.
- **family_knowledge**: `{"about": "id, or the name of someone who has died", "died": "yes", "said_by": "a grandson", "words": "in their own words"}`. Only for people the relative says have died. `said_by` is a relationship and not a name.
- **leads**: `{"about": "", "note": "", "sources": []}`. Same-name finds, things worth another look, and anything "found, not checked".
- **rejected**: `{"claim": "", "why": "", "sources": []}`. What the check found to be wrong.
- **access_requests**: see `access-and-humans.md`.
- **searched_without_success**: plain sentences. "Searched FreeBMD for Tidewell births in Bristol 1878 to 1882, no Tabitha with a father Gideon."
- **notes_for_maintainer**: optional. Sources that carried instructions, new gated sources, anything odd. Nothing waits on these.
- **next_steps**: where the next sitting should resume.

## Checklist when the validator cannot be run

The same checks as `scripts/validate_packet.py`, in the same order.

1. **The file.** Valid JSON, `packet_version` 2, every top-level key present, real dates. `mode` is `none` only with no people and no changes, and any other mode has check rows. Anchors are in the index, or the note and `living_links` explain why there are none.
2. **People.** Every id is unique, in the right pattern and not in the index. Search the index for each surname and given name within three years of the birth, and resolve or note each match. Every id mentioned anywhere exists. Each person has a name, a grade and a source. Nobody is their own parent or ancestor. Anyone with no parents has a `line_ends` entry.
3. **Dates and living people.** Nobody dies before being born. No parent is under 13, no mother over 58, no father over 85, no child is born after the mother's death or more than a year after the father's. Everyone who counts as living without proof has a death date, `death_evidence` from a record and a `death` row. `living_links` holds adults, by name, with no other detail. `family_knowledge` has `died` as `yes`.
4. **Sources.** Each has a title, a kind and an access value, and an address starting with http or a title exact enough to find it.
5. **Check rows and grades.** Every named parent and every change has a row. The summary equals the count of the rows. Nothing is PROVEN with another verdict than `confirmed` or `corrected`, from `notes-only`, or on family memory, an online tree, DNA or a vague closed source alone. Each passed row has the words read, and three ties if PROVEN. No PROVEN person sits beyond a LIKELY link. Everyone is joined to the tree.
6. **Changes.** The person is in the index, `current` matches it, and a proposed parent or spouse exists.
7. **Stories, pictures and lists.** Every story has a source. Every picture says where it came from. `exhausted` lines have two attempts. The generation table covers everyone and agrees on the grades.
8. **The words.** Read every sentence once more, above all in languages other than English, which the word checks cannot read, for living people, survivors named in death notices, passwords, contact details, text that gives orders to an assistant, and em dashes.

End of packet-format.md
