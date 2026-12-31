# The data format

Everything on the site comes from JSON files in `data/` and from `family.config.json`. `tools/merge.py` puts them together into `site/data.js`. The demo family is a working example of every kind, so look at its files before you clear it, or in a fresh copy of the kit afterwards.

1. Files and ids
2. Dates and places
3. People
4. Sources
5. Checks
6. Places
7. Artifacts
8. Stories and highlights
9. Summary
10. Settings
11. The gates, and what to do when one stops you
12. Corrections as scripts

## 1. Files and ids

Each file holds a list of records. `people.json` can be joined by `people-<anything>.json`, and the same goes for `sources`, `checks`, `places` and `artifacts`. Use a second file for each big branch if one grows too long. `stories.json`, `highlights.json` and `summary.json` are single files.

A field that is not listed here stops the build, because almost everything in these files becomes public. Notes, grades, quotations and contact details belong in `research/`.

Ids are lower case Latin letters with hyphens, and unique. A person is usually `familyname-given-birthyear`, with `u` when the year is unknown. The family name in it is the `family_name` they were born with, if they had one and it is known. Otherwise use whatever names tell the person apart. Never make up a surname to fill the pattern. A year that is only "about" goes in without "abt". A living person's id has no year. Once an id is used it never changes, even if the year turns out wrong.

## 2. Dates and places

Dates: `1850-03-02`, `1850-03` or `1850`, with `abt`, `bef`, `aft` or `bapt` in front if needed, or `abt 1841 to 1846`. Empty when unknown. Never guess. If the family or a record gives an event instead ("the year of the flood"), write the range it allows and quote the words in the bio. For a record in another calendar, store the date in the common calendar and quote the original in the check row or the bio.

Places: write the same place the same way everywhere, from small to large: `Bergen, Norway`. Where the name or the country has changed, give the one of the time and then today's: `Breslau, Germany (now Wrocław, Poland)`. It gets a pin when that text is the name of a record in `places.json`, or begins or contains it. The build lists places with no pin.

## 3. People

```json
{"id": "quillfeather-cornelius-1888", "name": "Cornelius Quillfeather", "sex": "M",
 "born": {"date": "1888-05-30", "place": "Bristol, England"}, "died": {"date": "1961-12-24", "place": "Halifax, Nova Scotia, Canada"},
 "father": "quillfeather-erasmus-1859", "mother": "inkpen-dorothea-1863",
 "spouses": [{"id": "thistledown-philippa-1892", "date": "1915-10-02", "place": "Halifax, Nova Scotia, Canada"}],
 "bio": "One to three plain sentences.", "status": "confirmed", "sources": ["demo-ship-1912"], "living": false,
 "events": [{"what": "sailed to Halifax", "date": "1912-04", "place": "Halifax, Nova Scotia, Canada"}]}
```

- `name` is the name as the family says it, in any script.
- `family_name` is optional: the family name as the family states it, never guessed from the word order. It names the line on the chart, and the living-name check uses it, so give it above all for living people whose name has three or more words. Leave it out for someone who had none.
- `other_names` is optional: `[{"name": "Kornelius Federkiel", "kind": "spelling on arrival", "seen": "passenger list, 1912"}]`. `kind` is free text, such as "birth name", "married name", "in Chinese characters", "Hebrew name" or "nickname". They are shown in the panel and found by the search. For someone living, leave out `seen` and any numbers.
- `sex` is optional: `M`, `F` or empty.
- `father` and `mother` are ids, or `null` when not known. They are two slots, and either may hold any parent, so two mothers or two fathers work. The parents need their own records.
- `parent_kinds` is optional: `{"father": "birth", "mother": "adoptive"}`. The values are `birth`, `adoptive`, `step`, `foster`, `legal`, `on paper` and `unknown`. Left out means birth. Anything else is shown in the panel.
- `other_parents` is optional, for parents beyond the two on the chart, such as a birth mother beside two adoptive parents: `[{"id": "inkpen-dorothea-1863", "kind": "birth", "note": "Named on the first birth record"}]`. The rules are the same as for any parent link. Leave out `note` when the child or the parent is living.
- `spouses`: write it on one of the two or on both, when a record says they were married. `date` and `place` may be empty. The site shows the parents of a child side by side in any case. A marriage with a date or a place needs a `spouse` row in the checks, and the build reminds you of one that has none.
- `sources` needs at least one that is a record. Someone known only from memory, a DNA match or an online tree is not on the tree yet, with the one exception under `told`.
- `status`: `confirmed` (PROVEN), `open` (LIKELY, shown as uncertain, with the gap stated in the bio), `compiled` (from a printed genealogy or a lineage book that nobody has checked against records, a normal way to reach the old generations) or `told`. When a parent link is only LIKELY, the parent and everyone above are `open`, or `compiled` when they come from a book.
- `told` is for when the person asks to have someone on the tree who is known only from the family's memory. The person has died, and the source is of kind `family`, saying who told it by relationship and not by name. The site shows them as "Told by the family", never as proven.
- `events` is optional: where they lived, worked, served or sailed. It feeds the map and the life events in the timeline.
- `bio` is one to three plain sentences, about 30 words: work, offices held, moves, anything human. Nearly everyone who has died should have one. `docs/the-target.md` shows the style.
- `nickname` is optional: what the family called them.

**Someone living** has names, family links and nothing else:

```json
{"id": "quillfeather-otis", "name": "Otis Quillfeather", "sex": "M", "born": {"date": "", "place": ""}, "died": {"date": "", "place": ""},
 "father": "quillfeather-barnaby-1921", "mother": "pepperwhistle-odette-1925", "spouses": [{"id": "lanternby-juniper", "date": "", "place": ""}],
 "bio": "", "status": "confirmed", "sources": [], "living": true, "adult": true}
```

`adult` has to be `true`. It is never published. Leave out anyone living who is under 18.

The link from someone living to a parent may rest on the family's word. The build works out which links have no proven row in `checks.json` and marks them, so there is nothing to write here. The rule, and how the site shows it, is under "Links through living people" in `guide/references/research-playbook.md`.

## 4. Sources

```json
{"id": "demo-ship-1912", "title": "Passenger list of the steamer Example Star, Bristol to Halifax, April 1912, lines 14 and 15",
 "author": "Port of Halifax", "year": 1912, "url": "https://example.org/the-record", "kind": "record"}
```

| `kind` | For |
|---|---|
| `record`, `census`, `newspaper`, `book`, `web` | What they say. A certificate, funeral card or gravestone photograph that the family owns is a `record`, and any household list can be a `census` |
| `testimony` | A record made later from memory: a named witness's statement, a victims' list, a memorial book, a funeral programme. It counts as a record of a death and of the people it names |
| `lineage` | A clan or lineage book, a priest's or community's register of a line, or an oral genealogy written down by its keeper. It gives the status `compiled`, once the join to the family is proved. Cite the page or entry and who holds it |
| `family` | What the family tells, including a booklet or a tree written from a relative's memory, even in print |
| `tree`, `dna` | An online tree, and a DNA match. Leads only, and neither counts as a record. Name no match in a title |

 The title must be exact enough for someone else to find the record. `url` is the record's own page, or empty for something offline. Titles are public, so no living names in them.

## 5. Checks

One row for each parent link between two people who have died, and one for the death of anyone born in the last 110 years. It is the proof that the link was looked at a second time. Not published.

```json
{"about": "quillfeather-cornelius-1888", "link": "father", "to": "quillfeather-erasmus-1859", "sources": ["demo-ship-1912"], "seen_as": "image",
 "read": "nearest relative, father, Erasmus", "ties": ["age", "address", "brother"], "against": "No other man of that name in the port lists.",
 "verdict": "confirmed", "grade_after": "PROVEN", "checked_by": "independent-agent", "date": "2027-01-15"}
```

- `link` is `father`, `mother`, `parent` (for an entry in `other_parents`, with that person's id in `to`), `death` or `spouse`. For a death, `to` is empty.
- `read` holds the words in their own language. When that is not English, add a translation. A `spouse` row is for a marriage that is given a date or a place, or that a line hangs from. The build reminds you of a missing one and does not stop.
- A link to someone with the status `told` needs no row and can never be PROVEN.
- A link between someone living and a parent needs no row to go on the tree. With a PROVEN row it is shown as certain, and without one as resting on the family's word. In `read`, write only the name and the relationship of the living person.
- `seen_as` is `image`, `index`, `snippet` or `notes-only`. `verdict` is `confirmed`, `corrected`, `not confirmed`, `wrong` or `not checked`. `guide/references/checker.md` explains them.
- `grade_after` is `PROVEN` or `LIKELY`. PROVEN needs `confirmed` or `corrected`, an opened record and the words read in it. A link that came back `wrong`, or as a LEAD, is taken out of the tree and noted under "Rejected" in `research/`.
- For a link that comes from a printed genealogy or a lineage book, the checker opens the page. The row is `not confirmed` and `LIKELY`, `read` holds the words of the book, and the people above the join have the status `compiled`.
- `owner_override` is optional and private. On a parent link graded `LIKELY` it lets both people be `confirmed`, while the verdict and the grade stay as the checker wrote them: `"owner_override": {"status": "confirmed", "by": "owner", "date": "2026-12-30", "basis": "why the owner is sure"}`. `date` and `basis` are needed. Only the owner of the tree can decide it, so never add one on your own, and the bio must say what the link rests on.
- `checked_by` is `independent-agent` (a separate agent or a new chat that saw only the claims) or `fresh-pass` (the same agent in a second pass). Be honest about which.

Write only what a check really found. A made-up row is worse than a missing one.

## 6. Places

```json
{"id": "bergen", "name": "Bergen, Norway", "lat": 60.3913, "lon": 5.3221, "region": "Norway"}
```

`lat` is north and `lon` is east, so the Americas have a negative `lon`. Two to four decimals are enough. Take them from a source and not from memory, for example the place's page on Wikipedia or a search at https://www.openstreetmap.org, and look at the pin afterwards. `region` is the heading under which the map can show it alone, usually the country, or the region if the family stayed in one country. If a place cannot be located, leave it out.

## 7. Artifacts

Pictures of records, newspaper clippings, book pages and photographs. **They are what the family looks at first.** Aim for one behind every proven parent link, and for anything else worth seeing. They come from any site or album. `guide/references/research-playbook.md`, section 6, says how to capture them.

One command puts a picture on the tree:

```
python3 tools/add_picture.py ~/Downloads/shot.png --title "Passenger list of the Example Star, 1912" \
  --from demo-ship-1912 --page "sheet 3" --people quillfeather-cornelius-1888 quillfeather-horatio-1891 \
  --date 1912-04 --kind record --place halifax --caption "The two brothers are on lines 14 and 15." \
  --look "The nearest relative: The last column names the father, Erasmus. That proves the link." \
  --look "The brother: Horatio is on the next line with the same father." \
  --transcription "The words, as written."
```

It turns the picture upright, drops hidden data such as the place a photo was taken, saves a jpg in `site/img/` and writes the entry in `data/artifacts.json`. `--from` is best as the id of a source, because then the picture is matched to the parent link it proves. It can also be a web address, or words such as "Family photograph, from Aunt May's album". Give `--look` two to four times. `--replace` puts a better picture in place of one with the same `--id`. It refuses the ids of living people.

The entry it writes, which you can also edit by hand:

```json
{"id": "a-ship-1912", "file": "img/demo-ship-1912.jpg", "title": "Passenger list of the Example Star, 1912", "date": "1912-04", "kind": "record",
 "source": {"id": "demo-ship-1912", "page": "sheet 3"}, "people": ["quillfeather-cornelius-1888"], "place": "halifax",
 "caption": "One sentence.", "reading": [{"label": "The nearest relative", "text": "What to look at, and what it proves."}], "transcription": "The words, as written."}
```

- The file is in `site/img/`: jpg, png, webp, gif, bmp or tiff. Its size and the small copy are made by the build.
- `kind` is `record`, `newspaper`, `book page`, `photograph`, `portrait`, `postcard` or `map`.
- `caption` is one sentence. `reading` is the close reading: two to four labelled notes on what to look at and why it matters. `transcription` holds the words of the part shown, with a translation if the family does not read that language.
- `source` has the `id` of a source, or its own `title`, `url` and `author`. For the family's own photograph, write "Family photograph" as the title. If there is no note of where a picture came from, the build warns and goes on.
- The owner of the tree decides which pictures go on it.
- Two points are about people. Crop out or cover living people who are named on the page or shown, and use no photographs of children who may be living. No tool can see this for you, so look at each picture.

## 8. Stories and highlights

```json
{"id": "s-1912-rain", "year": 1912, "date": "April 1912", "title": "Two brothers sail for Halifax", "text": "Three to six sentences, about 90 words.",
 "people": ["quillfeather-cornelius-1888"], "artifact": "a-ship-1912", "place": "halifax", "sources": ["demo-ship-1912"]}
```

`artifact` and `place` may be `null`. A story is built only from sources. `highlights.json` picks the best ones, in order:

```json
{"story": "s-1912-rain", "hook": "He chose the city because it rained", "tag": "Journeys"}
```

The hook is at most 70 characters. The tag is one of Mysteries, Journeys, War and service, Work and trade, Love and loss, Faith, Sport, Firsts. With no highlights the page is left out of the site.

## 9. Summary

One object: `title`, `intro`, `sections` (each with a `heading` and a list of `paragraphs`) and `notes` (each with `n`, `text` and `url`). A paragraph points to a note with its number in square brackets, like `[3]`. Begin with a section called "How to read this", which says what confirmed, compiled and open mean. Then go line by line in plain prose, and end with what is still open. It can be in any language, and so can every bio, story and caption. The app's own labels are in English.

## 10. Settings

`family.config.json`:

| Setting | What it is |
|---|---|
| `title` | The title of the site, for example "The Lindqvist family tree" |
| `centre` | The id of the person in the middle when the site opens |
| `centre_called` | What the family calls them |
| `owner` | Who keeps the tree, as relatives know them. It appears on the site |
| `site_address` | Where the site is, if the tree is on a website. Otherwise empty |
| `repository` | Empty. Only for families that share a private repository: its `owner/name`. Never published |
| `guide` | The page a relative's assistant should read. Empty unless contributions are set up, and then "Add your side" appears on the site. See `docs/family-contributions.md` |
| `share_form` | `copy`, for a new tree: the relative copies the words of "Share what you know" and sends them to the owner. `netlify` sends them through Netlify, for a site hosted there. In `family-tree.html` it is always `copy` |
| `family_starts` | Starting couples for the Family view, as lists of ids. Empty means they are worked out |
| `map` | `tiles` is the address of the map pictures, `credit` and `credit_url` the line shown on the map, `max_zoom` how far in it goes |
| `demo` | `true` only for the invented family |

**The map.** The background comes from OpenStreetMap's own servers while someone is looking at the Places view. There is nothing to prepare and no key. Those servers are run by volunteers: light family use is welcome, the credit line has to stay, and they can see the visitor's network address. To use another provider, put its address in `tiles`, with `{z}`, `{x}` and `{y}`, and its credit in `credit`. With `tiles` empty, the pins stand on a grid of latitude and longitude. OpenStreetMap may refuse map pictures to a page that is opened as a file, such as `family-tree.html`. The pins then stand on a grid, and everything else works. On a website, or through `tools/preview.py`, the map shows.

## 11. The gates, and what to do when one stops you

| Rule | What it means | What to do |
|---|---|---|
| living | A living person's record holds more than a name and links, or their name stands in a bio, story, highlight, picture text, source or place. In the summary a name alone is allowed, and a name with a date, a place or another detail in the same sentence is not | Take the name or the details out |
| do-not-publish | A name from `research/do-not-publish.txt` is somewhere in the public data | Take it out |
| no-record | Someone who has died has no source that is a record | Keep them in `research/` until there is one. If the person asks for them to be on the tree, see `told` in section 3 |
| under-18 | Nobody has said that a living person is an adult | Add `"adult": true` if it is so. If not, leave them out |
| maybe-living | No death on record, and nothing shows a birth more than 110 years ago | Find the death, use a date that shows their age, such as `bef 1900`, or mark them as living |
| recent-death | Born in the last 110 years and shown as dead without a source and a check | Find and check a record of the death, or mark them as living |
| private | A field from a packet or from notes is about to become public | Move it to `research/` |
| unchecked | A parent link has no row in `checks.json`, or the row does not support the grade | Have it checked |
| first-name | The first name alone of someone living, beside a date, a place or another detail | Reword it. If it is about somebody else, see below |
| recent-birth | A text gives a birth in the last 110 years that belongs to nobody on the tree who has died | Take it out if the person may be living |
| living-words | Words such as "still lives" or "survived by" and a name | Take it out, or write "survived by family" |
| contact | An email address or a phone number | Take it out |
| age | A parent was under 13 or over 75, or had died | Usually a wrong link. For a true exception, see below |
| field, reference | A misspelled field, or an id that does not exist | Correct it |
| warning | `merge.py` dropped or could not read something, or an id is used twice | Correct it |
| counts | There are fewer people, sources, pictures or stories than in the last build | Find what was lost. If it was on purpose, build with `--removal "the reason"` |

A true fact that looks impossible, such as a father of 78, goes in `data/gates-allow.txt` with the record that proves it. So does a text that one of the last word rules stopped by mistake, with a line that says who it is really about. The line is the key that the failed gate printed, then ` # ` and the reason: `age berg-anna-1850 father # The baptism of 1850 gives his age as 78`. The first eight rules in the table, down to `unchecked`, have no exceptions, and a line for them in that file does nothing.

**What the text rules can and cannot catch.** They read every text on the site for the names of people marked as living, also with other accents, capitals or hyphens, and for the names on the private list. **The rules about wording, such as living-words and recent-birth, read English only.** If the tree has another language or script, the build says so, but it can miss a language or a short text. A person then has to read every text for living people before the tree is shared, and so do you. The names themselves are looked for in any script and in either order, but not with changed endings, such as Kowalskiej for Kowalska. The rules do not understand what they read. They cannot know about a living person who is neither on the tree nor on the list, a nickname nobody wrote down, a misspelled name, "his youngest daughter in Ohio", or a detail in the next sentence. They cannot read the words inside a picture. When a first name is shared with someone who has died, they only print a note. So put every name that must stay off on the private list, and read every new sentence and picture yourself before you publish.

## 12. Corrections as scripts

You can correct any of these files directly, because the last save file keeps the old version. There is one other way, for changes that came in a packet from a relative. The converter writes them as a script, `tools/fixes1.py`, `tools/fixes2.py` and so on. The build runs these in order and they fill `data/overrides.json`, which is laid over the people files. So if editing a person has no effect, look for them there and change the script.

End of data-format.md
