# Research playbook

How to find people and prove who their parents were. It was written down from a real project of several hundred people.

1. Method
2. Pushing past a dead end
3. Grades and what counts as proof
4. Traps
5. Where to look
6. Pictures of documents
7. The researcher's notes, and what the checker gets

## 1. Method

- **The aim is generations.** Named parents, then their parents, each with a record. A life story is welcome and comes second.
- **One line for each researcher.** Depth on one line beats a thin spread. Where your tool can run several agents, give each its own line. If you work alone, take one line at a time.
- **Start from what is proven and step back one generation.** For each person you want birth, marriage, death, and a record that names them together with a parent.
- **Check each generation before starting on the one above it.** A mistake at the bottom wastes everything built on it.
- **Start with what the family holds and what the elders know,** and then work from the newest record backwards. A death notice may name children, a marriage entry parents, a household list the people at home, a register of births the parents and witnesses. Each tells you where to look next.
- **Learn the naming custom first,** and what the place was called at the time. `source-recipes.md` says why.
- **Follow the whole household.** Brothers, sisters, lodgers, witnesses and sponsors are how two people of one name are told apart.
- **Write down what the record says, not what you conclude.** Original spelling in quotation marks, date and place, who made it, and where it can be seen again.
- **Records in other languages.** Quote the original words, with a transliteration where the script differs and a translation. "I could not read it" means not checked. For anything that a line hangs on, ask for a fluent reader.
- **Save a picture of every record as you read it.** Section 6 says how. It is the proof the checker reads, and what the family most enjoys.
- **Record what you searched and did not find.** It saves the next person hours.

## 2. Pushing past a dead end

The first "not found" is where the work starts. Many of the best finds come from a second or third attempt on a line someone had given up on.

When you think a line is finished, work through this ladder and write one entry for each rung, in your research notes or in the packet's `line_ends`: found, empty, closed (raise an access request), or does not apply.

1. **Names.** Every spelling and script, the other names they used, and a search with no family name at all: given name, year and place, or the parents' names.
2. **Their own other official records:** military, residence, pension, migration, court, land.
3. **Brothers, sisters and children.** Their records often name the parents when his do not.
4. **Every household list that exists** from birth to death, reading the neighbours as well as the house.
5. **Registers of the community they belonged to,** religious or otherwise, with witnesses and sponsors.
6. **Estate papers, newspapers, directories, local histories, and lineage or clan books.**
7. **The same record somewhere else:** a second copy, or the page images when the index finds nothing.
8. **A person.** Something only a relative, an archive or an account can supply.

**One fresh-eyes attempt, every time,** inside what the person agreed may be searched. Give the line a second attempt by someone who has not worked on it (`docs/briefs/search-harder-task.md` is the message to send): a new helper, on the strongest model your tool lets you choose, or the next sitting if you have none. Give it the generation table and the list of what was tried, and ask only: "What has not been tried?"

**When to stop.** After two full attempts with nothing new, the line is `exhausted`. If the next step needs a person or a reply, it is `waiting`. Running out of allowance is a pause and not a stop: write `paused` and the next rung. In every case name the record that would settle it.

Pushing means more searching, never a lower standard. If a grade goes up during a second attempt, it is because of a new record. An empty box is not always a failed search: some registers were lost or never kept, and some parents were never written down. A line that ends honestly with "parents not found" is correct, and one padded with a plausible family is damage that someone has to find and undo.

## 3. Grades and what counts as proof

| Grade | Meaning | Where it goes |
|---|---|---|
| PROVEN | A record names this person and the relationship unmistakably, and at least three other facts (place, age, spouse, children) tie the record to our person and not a namesake. | On the tree as `confirmed`. |
| LIKELY | Everything fits and there is one gap, such as a matching name, age and village but no record stating the relationship. | On the tree as `open`, which shows as uncertain, with the gap stated in the bio. |
| LEAD | Same name in the right sort of place and nothing tying them to ours, a family story, a DNA match, or anything from an online tree. | In the notes. |

**Two questions before PROVEN.** Could someone have had reason to state this falsely or differently: immigration papers, inheritance, adoption, safety, a clerk's label? If so, look for a second source made for another purpose. And which relationship does the record prove: birth, legal, or on paper? A certificate can be reissued or amended. The kind goes in `parent_kinds`.

**A line is only as strong as its weakest link.** Everyone above a LIKELY link is LIKELY for this tree, however good their own records are, because they may be somebody else's ancestors. After two uncertain links in a row, stop climbing and work on the lower one. Anyone above a LEAD is a LEAD.

### Printed genealogies and lineage books: `compiled`

This is a normal and valuable way to reach the old generations. Some families have a printed genealogy or several pages in a local history. Others have a clan or lineage book, a priest's or community's register of a line, or an oral genealogy written down by its keeper (source kind `lineage`). All are graded the same way. A booklet written from a relative's memory is not one of these: it is family memory, even in print. The site shows these people as `compiled`, so the reader always knows what they rest on.

1. **Prove the join first.** The newest person in the book who is ours has to fit by dates, place, spouse and children, and not by name alone. That one link gets the full treatment.
2. **Then follow the book back** as far as it goes. "Stop after two LIKELY links" is for uncertain links and not for a line that one careful book carries.
3. **Save a picture of each page** that names a generation, and cite the book, the page or entry, and who holds it. If it is in another language, give the original words and a translation.
4. **Grade each link LIKELY, with the status `compiled`.** The checker opens the page of the book, as with any record. The wife's or mother's family may have a book of its own, so look for one.
5. **Watch for weak spots:** "probably", "it is supposed", a child with no record of their own, a leap to another country, people the book leaves out, or two books that disagree. Say so in the bio, and mark that person `open`.
6. **Turn compiled into confirmed where you can.** Original registers, estate papers and gravestones are the usual way. A record that proves a compiled link is a welcome change of `status`.

An online tree is not a compiled genealogy. It is a lead.

### DNA

A match (source kind `dna`) is a lead. It says that two people are related, never how, and it names no ancestor by itself. It can support a link that records already suggest. A shared amount fits several relationships, and in communities where people married within the group matches look closer than they are. An ethnicity estimate proves nothing about a named ancestor or membership of a people. Never upload, share or name a match without the person's say. Matches are living people, so they stay in the private notes.

### Links through living people

This is the one place that states the rule. The other documents point here.

1. **Between two living people.** The family's word is enough, because they know it first hand. If they do not, because it comes from research, a DNA match or a guess, it stays in the private notes until the people concerned agree. The site shows both by name, and the panel says "on the family's word". Nothing about them is researched.
2. **From someone living up to someone who has died.** The person who has died needs at least one record of their own, like everybody else. The link may at first rest on the family's word. Then the site draws it as uncertain, with a dashed outline and a sentence that says why, whatever the status of the parent. It becomes certain when a record that names both has been checked, such as a birth certificate or a death notice that lists the living child, and the link has a PROVEN row in `data/checks.json`. Ask for one early.
3. **The uncertainty stays on that one link.** The people further up keep the grades their own records give them.
4. **A grandparent known only from family memory** stays in `research/` until there is one record, and it may be something the family owns: a certificate, a funeral programme, a death notice, a photograph of the gravestone. If the person wants them on the tree before that, `docs/data-format.md` in the kit describes the status `told`. Someone who has died is never entered as living to get round this.
5. **Between two people who have died** there is no exception. The link needs a checked record, and family memory is a LEAD.

The build enforces all of this except the honesty of the check rows: it marks the links itself, and it stops when someone who has died has no record and is not `told`.

Stronger and weaker evidence, roughly in order:

1. An original record made at the time by someone who knew: a register entry, a certificate, a will naming children.
2. A record made later from memory: the parents on a death certificate, an age in a household list, a death notice, a funeral programme, a memorial list or a witness's statement (source kind `testimony`). A memoir or autobiography by someone who knew the people belongs here too, when it states the relationship outright.
3. A transcription or index of either. Good for finding, weaker for proof. Say so.
4. A printed genealogy, a local history or a lineage book. Often right, sometimes copied from one another. Entries about people alive when it was written are the strongest.
5. Family memory and other people's online trees. Leads only, even when many trees agree, because they copy each other.

Two independent records agreeing are worth more than one good one. When records conflict, keep both, say which you prefer and why.

## 4. Traps

- **Common names.** A name shared by thousands is nobody until a record ties them to ours. That holds for family names and for given names repeated in every generation.
- **Two children of the same name.** Several families in one town may have a daughter of the same name and age, and a name was often given again after a child died. Write down every household that fits, and find the record that names the parent. That record picks the family, not the likeliest story.
- **Five generations on one guess.** A long, well-documented family was once hung on a single repaired join and had to be taken off again.
- **A name in the "father" column is not always a father.** Read later corrections and margins as separate statements, made by someone else at another time.
- **Marriage intentions are not marriages.** Say which the record is.
- **Ages drift.** A few years' difference between records is normal. Where births were registered, ten years usually means a different person. Where they were not, ages and even passport dates may be guesses, so neither match nor reject on age alone.
- **Spelling moves.** Lindqvist and Lindquist, Kowalski and Kowalska, Chan and Chen can be one family. Clerks wrote what they heard.
- **Name order and parts.** The family name may come first, there may be two, and the last word may be a father's name or a religious name. Record all the parts as written.
- **Calendars.** Write the date in the common calendar and quote the original beside it. Some registers run 12 or 13 days behind, and some count years from a ruler or another era.
- **A coincidence feels like a discovery.** The right name in the right city is a lead until a record connects it.
- **Dates from transcriptions.** If you have not seen the register, say that the date comes from a transcription.

## 5. Where to look

`source-recipes.md` has the kinds of record, how to find who holds them for any place and period, and the worldwide starting points. `sources-by-place.md` has short entry points for some places and communities, to open only for the ones this family belongs to.

Gated sources, and how to ask a person to open them, are in `access-and-humans.md`.

## 6. Pictures of documents

Pictures are at the heart of this. **The aim is a picture of the record behind every proven parent link**, and of anything else worth seeing: a gravestone, a letter, a passport, a newspaper notice, a signature, a family photograph. They come from any site or any album: an archive, a records site, a newspaper site, a phone photo of a certificate.

**Save it while you are reading it.** Going back for it later costs twice as much.

1. **Get the picture.** Download the image if the site offers it, or take a screenshot through your browser tool with the entry zoomed in. Most browser tools save the screenshot as a file and give its path in the result. Copy that file into `research/pictures/` and crop it to the entry with Pillow. If you can do neither, ask the person for a screenshot, with the exact link and what to have in view.
2. **Crop to the entry,** with the column headings or the page number if they fit, and large enough to read. Keep the whole page as well when the household or the neighbours matter.
3. **Name it so that it can be found,** for example `lindqvist-anna-1867-birth-entry.jpg`.
4. **Write down where it came from:** the site or the archive, the collection, the page or image number, and the address. For the family's own, write "family photograph".
5. **List it with the claim it proves,** so that the checker can read the same picture. In your own tree, keep the originals in `research/pictures/`, and put the good ones on the tree with `tools/add_picture.py` once the claim has been checked.

The best ones go on the tree, each with a line on what to look at. In a packet, list them all under `images`.

Two points are about people and not about sources. Crop out or cover living people who are named on the page, and use no photographs of children who may be living. An old photograph of an ancestor as a child is welcome.

## 7. The researcher's notes, and what the checker gets

Notes open with the generation table: person, born, died, spouse, parents, grade, and the record that proves the link. One row for each person, oldest last. Under it come the evidence, what was searched without success, and the best next steps. In your own tree the notes live in `research/`, one file for each line. In a packet the table goes in as `generation_table`.

The checker gets only a list of claims, each with:

- the claim, stated exactly ("Cornelius Quillfeather, born 1888, was the son of Erasmus Quillfeather and Dorothea Inkpen");
- the record or records, with enough detail to open the same page;
- the key words of the record in quotation marks;
- the picture of the record, if there is one;
- the proposed grade.

End of research-playbook.md
