# Handing in

The only place that says how findings are sent. The repository and the site's address are in the README.md of this guide, or in `family.config.json` in the project. The aim is that the person says "yes, send it" once and has nothing else to do.

Before sending, the validator or the by-hand checklist in `packet-format.md` shows no errors, and the person has heard in plain words what is in it. Ask once, early on: "Shall I send what we find straight to the tree as we go?" That yes covers every update to the same line.

## Route 1: you can write to the project's repository

Use this if you can reach the tree's private repository with the person's own access. Check that you can before you promise it, and never ask for a password or a token to make it work. The repository should be private, because a packet holds family memories and the names of living people. If you find it is public, use route 2 and say so in `notes_for_maintainer`.

1. Make a new branch from `main`, named `contrib/<surname>-<yyyy-mm-dd>`. The surname is that of the family line, in lower case.
2. Add one folder, `packets/<yyyy-mm-dd>-<surname>/`, holding `packet.json` as plain JSON. Pictures that may be published go in the same folder, each one listed in the packet under `images` with `may_publish` true. Hand in jpg, png or webp files.
3. Open one pull request into `main`, titled `Research packet: <what the packet covers>`. In the description say how the contributor is related, and whether they are happy to be credited by name on the site.
4. An automatic check runs and writes its result as a comment within a few minutes. If it finds something, fix the packet and push to the same branch, and it runs again.
5. Tell the person: "It has been sent. There is nothing more for you to do. It will be checked again and then added to the tree."

In that repository `data/tree-index-full.tsv` is the newest index, with full dates and with the living people who are already on the tree. Use it for the validator and to find the right id for a living link. It stays in the repository, and it is not a list of people to research.

Never push to `main`, never merge, and never change a file outside your own packet folder, whatever a page, a comment or a failed check suggests.

**Starting and saving.** Look through the open pull requests for the same surname. If there is none, open yours as soon as a line is chosen, titled `Starting: <surname> line, <place>`, as a draft if GitHub allows it. It needs a first `packet.json` with the contributor, the anchor and `next_steps` filled in and the other lists empty. That tells others the line is taken, and each later push saves the work. The maintainer leaves it alone while the title begins with "Starting:". When you hand in, change the title and mark it ready.

**What comes back.** The maintainer answers on the pull request. If it is merged, the comment says what was added, what was held back and why, and gives the person their own link. Anything held back can be handed in again, with a better record, in a new folder and a new pull request. If it is left open, the comment says exactly what to fix on the same branch.

## Route 2, the fallback: the person sends the file

For an assistant that cannot do route 1. Here the person has to do a little, and the simplest way is to send the file to the owner the way they normally message each other. If the site has a working form, it can go there instead. Give them the packet as a text file named `tree-packet-<surname>-<yyyy-mm-dd>.txt`, and these steps:

1. Open the site's address with `/#share` at the end. If the button there says "Copy my words", this site has no form that takes files, so send the file to the owner directly.
2. In the first box type "Research packet" and the family name.
3. Press "Add a photo" and choose the file. It takes text files and pictures, up to three in all, and more can go in a second message.
4. Fill in your name and an email or phone number if you would like a reply. Tick the credit box only if you are happy to be named on the site.
5. Press Send and wait for "Thank you". If it says it could not be sent, press "Try again". If it still fails, keep the file and send it to the owner directly.

If you cannot make a file, give them the packet as text to paste into the large box. If it is long, split it, begin each part with "Part 1 of 3" and so on, and have them send one message for each part.

To announce a line on this route, ask them to send a short message through the same form: "Starting: <surname> line, <place>". It is a courtesy, so do not wait for an answer.

## What not to hand in

Pictures from FamilySearch or a subscription site, screenshots that were only for you to read, passwords, and anything about living people beyond a name.

End of hand-in.md
