# Source recipes

Where to look, and the search addresses and tricks that worked in the project this process comes from. They lean towards the United States, England and Ireland. For anywhere else, start with the last section. They were true when written, so if one fails, note it and move on.

## What opens without an account, and what does not

| Access | Where | What it is good for |
|---|---|---|
| **Open, no account** | archive.org: census film and state indexes, many put there by Reclaim the Records | Census pages 1790 to 1930, births, marriages and deaths by state |
| | National Archives catalog, `https://catalog.archives.gov`, and its 1940 and 1950 census sites | Census, draft cards, naturalisations, passenger lists |
| | Chronicling America, `https://www.loc.gov/collections/chronicling-america/`, and state newspaper sites | Obituaries, weddings, local news |
| | Find a Grave and BillionGraves, for reading. They often block automated reading | Burial places, dates, family plots, stones |
| | National archives abroad, for example Norway's Digitalarkivet | Parish books and censuses, often as page images |
| | Local library, county and historical society sites | Obituary indexes, cemetery lists, town histories |
| | FamilySearch's public ancestor pages, see below | Quick leads to parents, spouses and children |
| **Free account, the person signs in** | FamilySearch record images and indexes. On the real trees this one account unlocked more than everything else together | Nearly every kind of record, for a great many countries |
| | AmericanAncestors, `https://www.americanancestors.org`, guest access | New England records and genealogies |
| **Paid** | Ancestry, Newspapers.com, MyHeritage, Findmypast and similar. Ask before anything costs money | Directories, newspapers, certificates. Many public libraries give free access inside the building |

**The order that works.** Build as much as you can from the open sources. Then give the person a short list of what a sign-in would unlock, and for whom, and let them choose.

**How to read a site that needs a sign-in.** If you have a browser tool that works in the person's own browser, they sign in and you read there. If not, the person is your eyes: you give one exact link, and they paste the text or send a screenshot. `access-and-humans.md` says how to ask.

**Save the picture while you are there.** Download the image, or take a screenshot of the entry through your browser tool, from whichever site you are on, and note the address. If you cannot, ask the person for a screenshot. `research-playbook.md`, section 6, has the steps.

**If a page will not load for you,** it may need a real browser, or your tool may block the address. Try the browser tool, then a web search for the same record elsewhere, then the person.

## FamilySearch's public ancestor pages (no account)

- One person: `https://ancestors.familysearch.org/en/<person ID>`, where the ID looks like `XXXX-XXX`. Search by name at `https://ancestors.familysearch.org/en/search`, which needs a real browser. A web search for the name, a year and "ancestors.familysearch.org" often finds the page too.
- They show parents, spouse, children and the titles of the sources attached, for people who have died.
- **Treat them as leads to check.** They come from the shared tree, which anyone can edit. On one real tree they pointed to the right parents for 78 of 81 links, and dates or places differed on about half. So they are a fast way to learn which record to look for, and the record is what proves it.
- The source titles are the most useful part. Look for the same census, register or certificate on an open archive.

## FamilySearch records (free account needed)

- Search by address, which is surer than the form:
  `https://www.familysearch.org/en/search/record/results?q.givenName=Anna&q.surname=Lindqvist&q.birthLikePlace=Minnesota&q.birthLikeDate.from=1890&q.birthLikeDate.to=1894`
- Results load a second or two after the page. Other parts to add: `q.fatherGivenName`, `q.fatherSurname`, `q.motherGivenName`, `q.motherSurname`, `q.spouseGivenName`, `q.spouseSurname`, `q.residencePlace`, `q.residenceDate.from` and `.to`, `q.deathLikePlace`, `q.deathLikeDate.from` and `.to`, `q.marriageLikePlace`, `q.marriageLikeDate.from` and `.to`, `q.anyPlace`. Add `.exact=on` after a name, as in `q.surname.exact=on`, for exact spelling, and `f.collectionId=<number>` to stay in one collection.
- A record page looks like `https://www.familysearch.org/ark:/61903/1:1:XXXX` and usually links to the image. Cite that address with the collection, film and image number.
- Registers with no index are browsed from the Catalog, `https://www.familysearch.org/en/search/catalog`, by place. A key icon means the film opens only at one of their centres.
- The shared Family Tree and the "Genealogies" are other people's work, so they are leads only.
- Some handwritten collections can be searched by their full text at `https://www.familysearch.org/en/search/full-text`.

## Census and other film on archive.org

- Search archive.org for the census year, state and county, or for "soundex 1920 Ohio". Population schedules 1790 to 1930 and the 1880, 1900 and 1920 name indexes are there.
- One page: `https://archive.org/download/<item-id>/page/n<number>_w1600.jpg`. If that address fails, use the enlarged piece below with `pct:0,0,100,100`.
- A reel covers a county, in order of town. The town is written at the top of each page, so jump ahead in steps of 20 or 50 images until the town appears, then read page by page. Where a Soundex index exists (1880, 1900, 1920) it gives the sheet number.
- An enlarged piece, as percentages of the page: `https://iiif.archive.org/iiif/<item-id>$<number>/pct:x,y,w,h/1270,/0/default.jpg`
- Find a reel by the census year, state and county, for example "12th census of population 1900 Ohio". Note the item id of each one you use in the shared brief.
- The full text of a book: `https://archive.org/stream/<item-id>/<item-id>_djvu.txt`. If the file has another name, `https://archive.org/metadata/<item-id>` lists them.
- One page of a book, to look at and to save: `https://archive.org/details/<item-id>/page/<n>/mode/1up`. Here `<n>` is the printed page number. The image number in the other two addresses counts every scan from the cover, so it runs a few pages ahead.
- Printed genealogies and town histories: search archive.org for the surname and "genealogy", or the town and "history". These are the way into the old lines.
- The name indexes are filed by Soundex code, which is the first letter and three digits for the consonants that follow. Lindqvist is L532 and Quillfeather is Q413.

## Later United States censuses

- 1950, by name: `https://1950census.archives.gov/search/?state=MN&county=St.%20Louis&name=Lindqvist`. Independent cities count as their own county.
- The 1950 result pages are huge, so read them in small pieces. It can also be searched by enumeration district.
- 1940: `https://1940census.archives.gov`, by enumeration district once you know a street.

## State and province indexes

Every American state and Canadian province keeps its own births, marriages and deaths, and what is online differs widely. Search for the state's archives, its historical society and its health department. Some free ones to know:

- **Missouri** has images of death certificates from 1910, naming parents, at the Secretary of State's site. **West Virginia** has births, marriages and deaths with images at its archives. **Arizona** has birth and death certificates with images.
- **Minnesota, Illinois, Ohio, Washington** and many others have name indexes at the state archives or historical society, from which a certificate can be ordered.
- **New England and New York.** Several states have an index online with name, town, date, volume and page, and usually no parents. For New York, deaths outside the city from 1957 are open data at `https://health.data.ny.gov/resource/vafa-pf2s.json`, by name, and earlier indexes are page images on archive.org, alphabetical within each year. Maine marriages and deaths are at `https://www.mainegenealogy.net`, which opens with a plain web fetch.
- **Reclaim the Records** has put many state indexes on archive.org. Search there for the state, the event and the year.

## Newspapers

- **Old Fulton NY Post Cards,** `https://fultonhistory.com/Fulton.html`, holds millions of pages, mostly from New York State. It is slow, tends to work only in a person's own browser, and wants one search at a time. Put exact phrases in quotes, and use `Lindqvist w/15 "Harbour street"` for words near each other. It gives no page address, so cite the file name and a phrase that finds it again.
- **State newspaper projects.** Many states have a free site of their own, such as NYS Historic Newspapers, `https://nyshistoricnewspapers.org`, and HRVH for the Hudson valley, `https://news.hrvh.org`. Search for the state and "historic newspapers".
- **Google News Archive** has old issues of some American and Canadian papers. `https://news.google.com/newspapers?nid=<nid>&dat=YYYYMMDD&printsec=frontpage`, where nid is the paper's own code.
- **Chronicling America,** `https://www.loc.gov/collections/chronicling-america/`, at the Library of Congress, for the rest of the country.

## England, Ireland and Spain

- FreeBMD, `https://www.freebmd.org.uk`. Births from late 1911 show the mother's maiden name, which finds brothers and sisters. FreeCEN has censuses and FreeREG parish registers.
- Lancashire Online Parish Clerks, `https://www.lan-opc.org.uk`. Marriages give fathers' names and work.
- Irish civil and church records, `https://www.irishgenealogy.ie`. The 1901 and 1911 censuses, `https://nationalarchives.ie`. Catholic registers as page images, `https://registers.nli.ie`.
- PARES, `https://pares.cultura.gob.es`, including its migration portal.
- Steve Morse's one-step pages, `https://stevemorse.org`, search the ship lists better than the ship sites do. The lists name the last residence and the nearest relative left behind.

## Church archives

Church books often hold what the civil records lack, and they sit under the church body, where an ordinary search does not find them. Work out the denomination, the parish and the diocese, conference or synod, then look for that body's own archive.

- **Catholic Boston and eastern Massachusetts.** The Archdiocese of Boston's sacramental registers, 1789 to 1920, are at AmericanAncestors. A free guest account browses the page images parish by parish, and the name index is paid. A baptism names both parents, the mother by her own surname, and the godparents.
- **Spain.** Many dioceses' parish registers are on FamilySearch as page images, found through its Catalog under the town and then the parish (for Asturias, the Diocese of Oviedo). A baptism there names the parents and all four grandparents with their home villages.
- **Ireland.** The Catholic registers at `https://registers.nli.ie` are page images by parish, with no account.
- **Anywhere.** Search for the diocese or church body by name with "archives" and "sacramental records" or "parish registers". Where they are not online, the archive usually answers a letter, which the person sends.

## Burials

- `https://www.interment.net`, the county GenWeb cemetery lists, BillionGraves and Find a Grave. A family plot shows who belongs together. If a site blocks you, the person can look and send a screenshot.

## Anywhere else

The addresses below are well known, and they have not been tried in this project, so check them first.

- **Any country.** Look in the FamilySearch wiki, `https://www.familysearch.org/en/wiki/`, for the country and then the district. It says which registers exist, from which year, who holds them and whether they are online. Then search for the national archives and the regional archive by name.
- **Norway** Digitalarkivet, **Sweden** Riksarkivet, **Denmark** Rigsarkivet, **Finland** the National Archives and Hiski: free page images of parish books.
- **France** departmental archives, **Belgium** the State Archives, **Netherlands** Open Archives and WieWasWie, **Italy** Antenati, **Portugal** Tombo and the district archives: civil and church registers, mostly free.
- **Germany** Archion (paid) and Matricula (free, Catholic, also Austria and Slovenia), **Poland** Geneteka and Szukaj w Archiwach, **Czechia** the regional archives.
- **Canada** Library and Archives Canada, **Australia** Trove and the state registries, **New Zealand** Papers Past.
- **Latin America and the Philippines** FamilySearch has the most by far, often as images with no index.
- **Jewish families** JewishGen and Yad Vashem. **African American families** the Freedmen's Bureau records, the 1870 census as the first to name most families, and estate papers before it.
- **Africa, the Middle East and much of Asia.** Written civil registers may start late or not be public. Clan and lineage books, temple, mosque and church registers, land papers and recorded interviews with the oldest relatives carry more. Treat each by the same grades.

Learn the naming custom first: patronymics that change each generation, farm names, two surnames, a family name written first, or a birth name kept for life. It decides what a matching surname is worth.

End of source-recipes.md
