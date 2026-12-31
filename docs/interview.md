# The interview

Aim: the names, the rough dates and places, and the leads that only the family has. Ask two or three things at a time, in ordinary words, and react to the answers. "I don't know" is a fine answer. Stop when it gets tiring, because there will be other sittings.

## First, the shape of the tree

1. Whose tree is this? Who should be in the middle, and what do people call them? It is usually a living adult who is happy to be named. It can also be someone who has died, such as a late parent, and then `start_fresh.py --died` sets them up.
2. What were their parents called, with their mother's name before she married?
3. The same for all four grandparents. These are the four lines.
4. What should the site be called? Suggest a title, and let them choose.

## Then each grandparent's line, one at a time

- Full name, maiden name, nicknames, and other spellings they have seen
- Roughly when and where they were born, married, worked, died and are buried
- Brothers and sisters, and who they married
- What the family says about where they came from
- Religion, trade and army service, because these say which registers to look in
- Who else might know, and what they have: letters, a family Bible, certificates, albums with names on the back, a tree someone started. Ask for phone photos of all of it, front and back. Pictures are what the family will enjoy most

**For each person who might be alive, ask early and kindly: "Has she died, as far as you know?"**

- **Yes.** Research may go ahead. If they were born in the last 110 years, they go on the tree as someone who has died only when a record of the death is found. Until then they are left off, and the chart shows that place as not found yet, so ask for a record straight away. An obituary, a funeral card, a certificate or a photograph of the gravestone is enough.
- **No, or not sure.** Do not research them. They can be on the tree by name only, if they are over 18.
- Children are left off entirely. If you learn a child's name, put it in `research/do-not-publish.txt`, the name and nothing else, and nowhere besides. The build then stops if it ever turns up in the public data. Do the same for anyone who wants to be left off.

Ask whether any part of the family story is painful or private. Facts about people who have died are stated plainly when a record says so, but it is their family, and they decide what is published. Write the answer in `research/status.md`, and ask again before you make a story or a highlight of an early death, an illness, a separation or anything of that kind.

## What to do with the answers

Family memory is a lead, not proof, however sure people are. For people who have died, write it down in the person's own words in `research/family-memories.md`. If the words give a date, a place or an illness of someone living, leave that part out. Give each memory the relationship of the one who said it ("a granddaughter") and not a name. It is private and never published as it stands. A memory often says where to look, and it is worth keeping for its own sake.

Living people who link the person to the first ancestor who has died go straight into `data/people.json`, by name only. "Links through living people" in `guide/references/research-playbook.md` says how those links are shown.

If the person has a tree from another program, a GEDCOM file or a printed one, read it as a list of leads. Take one line at a time through the research and the check like anything else. Nothing is imported in bulk.

## Before you start searching

Say back what you understood, in a few lines, and let them correct it. Agree which line comes first, and why. Mention that you may later ask them to open a source that needs a person, such as a free account, or to send a screenshot.

End of interview.md
