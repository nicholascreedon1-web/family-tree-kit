# Template: the picture pass

For the wave that goes back to every proving record with no picture yet. It is careful, simple work, so a small, fast model can do most of it. `python3 tools/scorecard.py` lists the proven parent links that have none. Give one agent the records on open archives and another the ones behind the person's sign-in, because the way in is different.

```
You are saving pictures of the records behind a family tree. No new research: every record on your list has been read and
checked. The family will look at these pictures first, so make them good.

Read first: [path]/research/briefs/shared-brief.md (the rules), and "A picture" in [path]/docs/the-target.md (the style).
Browser: [none, use the image addresses in source-recipes.md / the person's own browser, in your own tab / the cloud browser]

Your list:
[number | what the record is | its address, page and line | the source id | the people it shows, by id | the link it proves]

For each one:
1. Open it, and make sure it is the right page and line.
2. Save the image: download it if the site offers that, or zoom in and take a screenshot. Any site is fine, sign-in sites included.
3. Crop tight to the item. Keep the column headings or the page number if they fit. The words must be readable.
   For a household, keep the whole household. For a newspaper, keep the notice with its headline.
4. Crop out or cover living people who are named or shown, and save no photographs of children who may be living.
5. Save it to [path]/research/pictures/ as [surname-given-year-what].jpg
6. Write its entry: title, date, kind (record, newspaper, book page, photograph, portrait, postcard or map), a caption of one
   sentence, two to four notes on what to look at and why it matters ("Label: note"), the words shown, exactly as written,
   and where it came from. If they are not in the family's language, add a translation.

If you cannot save one, list it under "Pictures to ask the person for", with the exact link and what to have in view.
If the page does not say what the list says it does, stop on that one and report it. That matters more than the picture.

Write the entries to [path]/research/pictures-wave-[n].md. Do not edit data/, site/ or tools/.
Finish with a short report: how many saved, how many to ask for, and anything that looked wrong.
```

**Afterwards** the writer opens each picture, and puts the good ones on the tree:

```
python3 tools/add_picture.py research/pictures/quillfeather-cornelius-1912-passenger-list.jpg \
  --title "Passenger list of the Example Star, 1912" --from demo-ship-1912 --page "sheet 3" --date 1912-04 --kind record \
  --people quillfeather-cornelius-1888 quillfeather-horatio-1891 --caption "The two brothers are on lines 14 and 15." \
  --look "The nearest relative: The last column names the father, Erasmus, and his street in Bristol." \
  --look "The brother: Horatio is on the next line with the same father." \
  --transcription "14 Quillfeather, Cornelius 23 umbrella maker father, Erasmus Quillfeather, 9 Nib Lane, Bristol"
```

`--from` is best as a source id, because then the scorecard can match the picture to the link it proves.

**A message to the person,** for the ones that only they can open:

> I can't save these three pictures myself. Could you open each link while you are signed in, zoom in until the entry fills the screen, and send me a screenshot? 1. [link]: the line for Cornelius, about half way down, with the last column in view. 2. [...]

End of picture-capture-task.md
