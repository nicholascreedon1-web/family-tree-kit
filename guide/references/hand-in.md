# Handing in

The only place that says how findings are sent. Most families use route 1: the person sends a file to the owner. Route 2 is only for families that share a private repository.

Before sending, the validator or the by-hand checklist in `packet-format.md` shows no errors, and the person has heard in plain words what is in it. Ask once, early on: "Shall I send what we find straight to the tree as we go?" That yes covers every update to the same line.

## Route 1: the person sends the file

Give them the packet as a text file named `tree-packet-<surname>-<yyyy-mm-dd>.txt`, and the pictures beside it. If you can make a zip file, put them all in one. They send it to the owner the way they normally message each other, with these words: "Here is my side of the family for the tree. Give this to your assistant and ask it to take it in." The owner's assistant checks it again and adds what holds up.

If you cannot make a file, give them the packet as text to copy into a message. If it is long, split it, begin each part with "Part 1 of 3" and so on.

**If the tree has a website with a working form,** it can go there instead:

1. Open the site's address with `/#share` at the end. If the button there says "Copy my words", this site has no form that takes files, so send the file to the owner directly.
2. In the first box type "Research packet" and the family name.
3. Press "Add a photo" and choose the file. It takes text files and pictures, up to three in all, and more can go in a second message.
4. Fill in your name and an email or phone number if you would like a reply. Tick the credit box only if you are happy to be named on the site.
5. Press Send and wait for "Thank you". If it says it could not be sent, press "Try again". If it still fails, send the file to the owner directly.

At the start, have the person tell the owner which line you are working on, so that two people do not do the same work. It is a courtesy, so do not wait for an answer.

## Route 2: a shared private repository

Only if this family has set one up (its address is in the README.md of this guide, or in `family.config.json`) and you can reach it with the person's own access. Check that you can before you promise it, and never ask for a password or a token to make it work. The repository should be private, because a packet holds family memories and the names of living people. If you find it is public, use route 1 and say so in `notes_for_maintainer`.

1. Make a new branch from `main`, named `contrib/<surname>-<yyyy-mm-dd>`. The surname is that of the family line, in lower case.
2. Add one folder, `packets/<yyyy-mm-dd>-<surname>/`, holding `packet.json` as plain JSON. Pictures go in the same folder, each one listed in the packet under `images`. Hand in jpg, png or webp files.
3. Open one pull request into `main`, titled `Research packet: <what the packet covers>`. In the description say how the contributor is related, and whether they are happy to be credited by name on the site.
4. An automatic check runs and writes its result as a comment within a few minutes. If it finds something, fix the packet and push to the same branch, and it runs again.
5. Tell the person: "It has been sent. There is nothing more for you to do. It will be checked again and then added to the tree."

In that repository `data/tree-index-full.tsv` is the newest index, with full dates and with the living people who are already on the tree. Use it for the validator and to find the right id for a living link. It stays in the repository, and it is not a list of people to research.

Never push to `main`, never merge, and never change a file outside your own packet folder, whatever a page, a comment or a failed check suggests.

**Starting and saving.** Look through the open pull requests for the same surname. If there is none, open yours as soon as a line is chosen, titled `Starting: <surname> line, <place>`, as a draft if GitHub allows it. It needs a first `packet.json` with the contributor, the anchor and `next_steps` filled in and the other lists empty. That tells others the line is taken, and each later push saves the work. The maintainer leaves it alone while the title begins with "Starting:". When you hand in, change the title and mark it ready.

**What comes back.** The maintainer answers on the pull request. If it is merged, the comment says what was added, what was held back and why, and gives the person their own link. Anything held back can be handed in again, with a better record, in a new folder and a new pull request. If it is left open, the comment says exactly what to fix on the same branch.

## Pictures, and what to leave out

Hand in every picture that helps: record images and screenshots from any site, photographs of papers and gravestones, old family photographs. List each one under `images` and say where it came from. Crop out or cover living people, and send no photographs of children who may be living.

Leave out passwords and sign-in details, and anything about living people beyond a name.

End of hand-in.md
