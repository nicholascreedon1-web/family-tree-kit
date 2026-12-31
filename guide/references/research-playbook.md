# Research playbook

How to find people and prove who their parents were. It was written down from a real project of several hundred people.

1. Method
2. Pushing past a dead end
3. Grades and what counts as proof
4. Traps
5. Free sources by place
6. Pictures of documents
7. The researcher's notes, and what the checker gets

## 1. Method

- **The aim is generations.** Named parents, then their parents, each with a record. A life story is welcome and comes second.
- **One line for each researcher.** Depth on one line beats a thin spread. Where your tool can run several agents, give each its own line. If you work alone, take one line at a time.
- **Start from what is proven and step back one generation.** For each person you want birth, marriage, death, and a record that names them together with a parent.
- **Check each generation before starting on the one above it.** A mistake at the bottom wastes everything built on it.
- **Work from the newest record backwards.** An obituary names children and siblings, a death record names parents, a marriage record often names both fathers, a census shows the household, a baptism names parents and sponsors. Each tells you where to look next.
- **Follow the whole household.** Brothers, sisters, lodgers, witnesses and godparents are how one John Smith is told from another.
- **Write down what the record says, not what you conclude.** Original spelling in quotation marks, date and place, who made it, and where it can be seen again.
- **Save a picture of every record as you read it.** Section 6 says how. It is the proof the checker reads, and what the family most enjoys.
- **Record what you searched and did not find.** It saves the next person hours.

## 2. Pushing past a dead end

The first "not found" is where the work starts. Many of the best finds come from a second or third attempt on a line someone had given up on.

When you think a line is finished, work through this ladder and write one entry for each rung, in your research notes or in the packet's `line_ends`: found, empty, closed (raise an access request), or does not apply.

1. **Spellings.** Every spelling of the surname, and a search with no surname at all: first name, year and place, or the parents' first names.
2. **Their own later records.** Death certificate or index, obituary, draft card, Social Security application, naturalisation, second marriage.
3. **Brothers, sisters and children.** Their obituaries, marriages and death records often name the parents when his do not.
4. **Every census** from birth to death, reading the neighbours and lodgers as well as the house.
5. **Church records** as well as civil ones, with godparents and witnesses.
6. **Wills, deeds, directories, newspapers and town histories.**
7. **The same record somewhere else,** or the page images when the index finds nothing.
8. **A person.** Something only a relative, an archive or an account can supply.

**One fresh-eyes attempt, every time, without being asked.** Then give the line a second attempt by someone who has not worked on it (`docs/briefs/search-harder-task.md` is the message to send): a new helper, on the strongest model your tool lets you choose, or the next sitting if you have none. Give it the generation table and the list of what was tried, and ask only: "What has not been tried?"

**When to stop.** After two full attempts with nothing new, the line is `exhausted`. If the next step needs a person or a reply, it is `waiting`. Running out of allowance is a pause and not a stop: write `paused` and the next rung. In every case name the record that would settle it.

Pushing means more searching, never a lower standard. If a grade goes up during a second attempt, it is because of a new record. A line that ends honestly with "parents not found" is correct, and one padded with a plausible family is damage that someone has to find and undo.

## 3. Grades and what counts as proof

| Grade | Meaning | Where it goes |
|---|---|---|
| PROVEN | A record names this person and the relationship unmistakably, and at least three other facts (place, age, spouse, children) tie the record to our person and not a namesake. | On the tree as `confirmed`. |
| LIKELY | Everything fits and there is one gap, such as a matching name, age and village but no record stating the relationship. | On the tree as `open`, which shows as uncertain, with the gap stated in the bio. |
| LEAD | Same name in the right sort of place and nothing tying them to ours, a family story, or anything from an online tree. | Not on the tree. |

**A line is only as strong as its weakest link.** Everyone above a LIKELY link is LIKELY for this tree, however good their own records are, because they may be somebody else's ancestors. After two uncertain links in a row, stop climbing and work on the lower one. Anyone above a LEAD is a LEAD.

### Printed genealogies and town histories: `compiled`

This is a normal and valuable way to reach the old generations, and most of the depth in the tree behind this kit came from it. Many families of the 1600s to the 1800s have a printed genealogy, or several pages in a town history, written by someone who read registers that are hard to reach today. The site shows these people as `compiled`, so the reader always knows what they rest on.

1. **Prove the join first.** The newest person in the book who is ours has to fit by dates, place, spouse and children, and not by name alone. That one link gets the full treatment.
2. **Then follow the book back** as far as it goes. "Stop after two LIKELY links" is for uncertain links and not for a line that one careful book carries.
3. **Save a picture of each page** that names a generation, and cite the book, the page and the family number.
4. **Grade each link LIKELY, with the status `compiled`.** The checker opens the page of the book, as with any record. A wife's family often has a book of its own, so look for one.
5. **Watch for weak spots:** "probably", "it is supposed", a son with no baptism, a leap across the ocean, or two books that disagree. Say so in the bio, and mark that person `open`.
6. **Turn compiled into confirmed where you can.** Printed volumes of early town records, wills and gravestones are often online. A record that proves a compiled link is a welcome change of `status`.

An online tree is not a compiled genealogy. It is a lead.

### Links through living people

This is the one place that states the rule. The other documents point here.

1. **Between two living people.** The family's word is enough, because they know it first hand. The site shows both by name, and the panel says "on the family's word". Nothing about them is researched.
2. **From someone living up to someone who has died.** The person who has died needs at least one record of their own, like everybody else. The link may at first rest on the family's word. Then the site draws it as uncertain, with a dashed outline and a sentence that says why, whatever the status of the parent. It becomes certain when a record that names both has been checked, such as an obituary that lists the living child, and the link has a PROVEN row in `data/checks.json`. Ask for that obituary early.
3. **The uncertainty stays on that one link.** The people further up keep the grades their own records give them.
4. **A grandparent known only from family memory is not on the tree.** Keep them in `research/`. One record is enough to put them on, and it may be something the family owns: a certificate, a funeral card, an obituary, a photograph of the gravestone. Until then the chart shows a place that is "not found yet". Someone who has died is never entered as living to get round this.
5. **Between two people who have died** there is no exception. The link needs a checked record, and family memory is a LEAD.

The build enforces all of this except the honesty of the check rows: it marks the links itself, and it stops when someone who has died has no record.

Stronger and weaker evidence, roughly in order:

1. An original record made at the time by someone who knew: a register entry, a certificate, a will naming children.
2. A record made later from memory: a death certificate's parents, a census age, an obituary. A memoir or autobiography by someone who knew the people belongs here too, when it states the relationship outright.
3. A transcription or index of either. Good for finding, weaker for proof. Say so.
4. A printed family or town history. Often right, sometimes copied from one another.
5. Family memory and other people's online trees. Leads only, even when many trees agree, because they copy each other.

Two independent records agreeing are worth more than one good one. When records conflict, keep both, say which you prefer and why.

## 4. Traps

- **Common names.** A Smith in a big city is nobody until a record ties them to ours.
- **Two children of the same name.** Several families in one town may have a daughter Rosa of the same age. Write down every household that fits, and find the record that names the parent. That record picks the family, not the likeliest story.
- **Five generations on one guess.** A long, well-documented family was once hung on a single repaired join and had to be taken off again.
- **A name in the "father" column is not always a father.** Read later corrections and margins as separate statements, made by someone else at another time.
- **Marriage intentions are not marriages.** Say which the record is.
- **Ages drift.** A two-year difference between censuses is normal. A ten-year one is a different person.
- **Spelling moves.** Lindqvist and Lindquist, Smith and Schmidt, Reilly and O'Reilly can be one family. Clerks wrote what they heard.
- **Spanish names carry two surnames,** the father's then the mother's. Record both for every person, and the grandparents a baptism names.
- **A coincidence feels like a discovery.** The right name in the right city is a lead until a record connects it.
- **Dates from transcriptions.** If you have not seen the register, say that the date comes from a transcription.

## 5. Free sources by place

This is a starting point and not a limit. `source-recipes.md` has the search addresses and the tricks for these, and says where to begin for other countries. Sites change, so if one fails, note it and move on.

- **United States.** Census page images on archive.org and at the National Archives, state death and marriage indexes scanned by Reclaim the Records, draft cards and naturalisations in the National Archives Catalog, Chronicling America and state newspaper projects, town histories, printed volumes of early town records, cemetery lists.
- **England and Wales.** FreeBMD, FreeCEN, FreeREG and the county Online Parish Clerk projects.
- **Ireland.** irishgenealogy.ie, the 1901 and 1911 censuses at the National Archives of Ireland, the Catholic registers at registers.nli.ie, Griffith's Valuation and the Tithe Applotment Books.
- **Spain.** PARES and its migration portal, provincial and municipal archives, newspaper libraries. Civil registration begins in 1871. Before that, parish books.
- **Anywhere else.** The last section of `source-recipes.md` says where to start.
- **Ships.** The Ellis Island database and Steve Morse's one-step tools. Manifests name the last residence and the nearest relative left behind.

Gated sources, and how to ask a person to open them, are in `access-and-humans.md`.

## 6. Pictures of documents

Pictures are at the heart of this. **The aim is a picture of the record behind every proven parent link**, and of anything else worth seeing: a ship list, a gravestone, a newspaper notice, a signature, a family photograph. They come from any site or any album: FamilySearch, Ancestry, a newspaper site, an archive, a phone photo of a certificate.

**Save it while you are reading it.** Going back for it later costs twice as much.

1. **Get the picture.** Download the image if the site offers it, or take a screenshot through your browser tool with the entry zoomed in. Most browser tools save the screenshot as a file and give its path in the result. Copy that file into `research/pictures/` and crop it to the entry with Pillow. If you can do neither, ask the person for a screenshot, with the exact link and what to have in view.
2. **Crop to the entry,** with the column headings or the page number if they fit, and large enough to read. Keep the whole page as well when the household or the neighbours matter.
3. **Name it so that it can be found,** for example `lindqvist-anna-1867-baptism.jpg`.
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
