# Sharing the tree

## The simple way: send the file

`python3 tools/build.py --publish` writes `family-tree.html`, the whole tree in one file. The person can:

- open it with a double click, on a computer
- send it by email or in a message, or put it on a shared drive
- keep it on a memory stick with the family papers

Nothing else is needed. The relative opens it in any browser. On some phones it has to be saved first and then opened from the files, and some mail programs block HTML files, so a shared drive is the way round that. The map background and the fonts need the internet, and everything else works without it. In a file, the map service may refuse the background, and then the pins stand on a plain grid.

**Before it goes out,** tell the person that whoever has the file can see all of it and pass it on. Living relatives are in it by name, so it is kind to tell them. `family-tree-save.zip` holds the private notes, so it stays with the person.

**A new version** is a new file. The old copies stay as they were, so put the date in the message that goes with it.

In the file, "Share what you know" gives the relative their words to copy, and they send them to the owner themselves, with any photos. "Copy link to this tree" is not shown in the file, because a link to a file on one computer helps nobody else. Each relative can press "Change" to put themselves at the centre, and the button comes back once the tree is on a website.

## If you want a website (optional)

A website gives one address that always shows the newest version, and lets each relative have a link that opens the tree with them at the centre. The build also makes `public/`, a plain folder of files that any web host can serve. The host builds nothing.

**A site like this is not secret.** Search engines are asked to stay out, but anyone with the address can open it. Agree that with the person first. Some record sites have their own terms about showing their images on a public website. That is the owner's call, and the kit refuses no picture. Hosts change their plans and buttons, so read what the page says, and mention any cost before they agree. The person makes the account and signs in themselves.

**Drag and drop on Netlify (free, no repository).** Open https://app.netlify.com/drop, sign in, and drop the `public` folder on the page. To update, drop it again on the project's Deploys page.

**Netlify from a private repository.** For people who already use one. The site this kit was made from works this way. In Netlify choose "Add new project", "Import an existing project", and the repository. Leave the build command empty. The folder is `public`, which `netlify.toml` already says. Every push that changes `public/` updates the site, and each update uses some of the plan's allowance.

**Cloudflare Pages (free plan, not tested here).** In the dashboard, under Workers & Pages, create a Pages project. Upload the `public` folder, or connect a repository with no build command and the output directory `public`.

**Any other host** works too. Copy the contents of `public/` to it.

Afterwards:

1. Put the address in `family.config.json` as `site_address`, build again and upload again.
2. On Netlify, messages from "Share what you know" can reach the owner by themselves. Set `"share_form": "netlify"`, build and upload. In the project's settings, under Forms, switch on form detection, upload once more, add an email notification, and send one test message. Everywhere else leave `"share_form": "copy"`.
3. Open the site on a phone and a computer, and look at the map.
4. Send each relative their own link: `<address>/?me=<person id>#tree`. It works for living people too. "Copy link to this tree" on the site makes the same link.

## If you want a private repository (optional)

The save file is all the backup you need. Someone who uses git anyway may like to keep the project folder in a repository, for the history and for connecting a host. It holds the names of living relatives and the research notes, so make it **private**. A fork of this kit would be public, so make a new private repository instead, and point the folder at it with `git remote set-url origin <address>`. The person creates it and signs in themselves. The two result files are left out of it on purpose, and the build makes `family-tree.html` again at any time.

## When something is wrong

**The new version has a fault.** Send or upload the last good one again, and look for the cause afterwards. Older copies of `family-tree.html` and `family-tree-save.zip` are the history, so give each sitting's save file a date in its name and keep the last few.

**A living person asks to be taken off.** Do it the same day, without question.

1. If nobody hangs from their record, remove the record and every mention of its id in `data/`. If someone does, change the name to "Name withheld" and the id to `living-1`, everywhere.
2. Search `data/`, `tools/fixes*.py` and `research/` for the name. Put it in `research/do-not-publish.txt`, so that the build stops if it ever comes back.
3. Build, with `--removal "asked for by a living person"` if there are fewer people. Save.
4. Give the person the new file, and upload `public/` again if there is a website.
5. Tell the owner that files already sent out still hold the name, and so do older save files and any repository's history. They can ask relatives to delete the old copy.

End of publishing.md
