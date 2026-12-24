# Publishing the site

`python3 tools/build.py --publish` makes `public/`, a plain folder of files. Any web host can serve it, and the host builds nothing. Commit `public/` with the rest, because connected hosts serve exactly what is committed. The build replaces `public/` only when the gates and the browser test have passed. After a failed build it is still the last good version, so a commit cannot put an untested site online. Never edit `public/` by hand.

Before the first time, agree with the person who will get the address. **The site is not secret.** Search engines are asked to stay out, in three places, but anyone with the address can open it. A password on the whole site is possible at some hosts, usually on a paid plan.

The repository stays private, whatever the host. Hosts change their plans and their buttons, so read what the page says, and tell the person about any cost before they agree. The person makes the account and signs in themselves.

## Route 1: Netlify, from the repository (the tested route)

The site this kit was made from is published this way. There is a free plan with a monthly allowance, and each publication uses some of it, so publish finished work and not every small change.

1. The person signs up at https://www.netlify.com with their GitHub account, and allows Netlify to see **only this one repository**.
2. "Add new project", "Import an existing project", GitHub, and the repository.
3. Branch `main`. Leave the build command empty. The folder to publish is `public`, which `netlify.toml` already says.
4. Deploy. The address is something like `https://<name>.netlify.app`. The name can be changed in the project's settings. Choose one that does not give away more than the family wants.
5. For the "Share what you know" form: in the project's settings, under Forms, switch on form detection, then deploy once more, and add an email notification so that the owner hears about messages. Send one test message from the site.

From then on, every push to `main` that changes `public/` updates the site. Other pushes are skipped, because `netlify.toml` tells Netlify to skip them.

## Route 2: Netlify, by dragging the folder (free, no repository, not tested here)

Open https://app.netlify.com/drop, sign in, and drop the `public` folder on the page. To update, drop it again on the project's Deploys page. It suits people who work with a chat assistant or keep the project only on their computer.

## Route 3: Cloudflare Pages (free plan, not tested here)

It can read a private repository, and it understands the `_headers` file.

1. In the Cloudflare dashboard, under Workers & Pages, create a Pages project and connect the repository.
2. Framework: none. Build command: empty. Output directory: `public`.
3. Set `"share_form": "copy"` in `family.config.json` and build again, because the form needs Netlify.

## GitHub Pages: usually not the right choice

Not tested here. On GitHub's free plan it needs a **public** repository, which would show your notes and the names of living relatives to everyone. With a paid plan it can publish from a private one, through a workflow that uploads `public/`, and the site itself is still open to anyone. Do not make the repository public to get free hosting. If you do use it, set `"share_form": "copy"`.

## After the first publication

1. Put the address in `family.config.json` as `site_address`, build with `--publish`, commit and push.
2. Open the site on a phone and a computer. Look at the map, because the build tests it with grey stand-in pictures only.
3. Open one personal link: `<address>/?me=<person id>#tree`.

## When something is wrong

Put the last good version back first, and look for the cause afterwards:

```
git log --oneline -- public
git restore --source <good commit> -- public
git commit -am "Put back the last good version" && git push
```

If a living person asks to be taken off, do it without question, on the same day. If nobody hangs from their record, remove it. If someone does, change the name to "Name withheld" and the id to `living-1`, everywhere, and build with `--removal "asked for by a living person"` if there are fewer people. Tell the owner that older commits in the private repository still hold the name.

End of publishing.md
