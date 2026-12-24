# Letting relatives add their own side

Optional, and for later. Relatives can always send what they know through the site or in a message, and you can research it with the owner. This page is for families where someone else wants to do their own research, with their own assistant, on the same tree.

## How it works

1. A relative copies a message from the site and gives it to their assistant.
2. The assistant follows `guide/GUIDE.md`: interview, research, checking. It writes everything into one file, called a packet.
3. The packet arrives as a pull request in `packets/`, or as a file sent to the owner.
4. An automatic check looks at its form. This is `.github/workflows/validate-packet.yml`, which works on GitHub as it is.
5. A maintainer run, following `MAINTAINER-RUN.md`, has every link checked again by an agent that did not do the research, takes in what holds up, builds, publishes and answers.

Nobody's word is enough at any point, and every change is a commit that can be undone.

## Setting it up

**1. Decide where relatives' assistants read the guide.** The repository is private, so they need one of these:

- **Relatives with access.** Invite them to the private repository. They see everything in it, notes included. Set `guide` to `https://github.com/<owner>/<repository>/blob/main/guide/GUIDE.md`. Their assistant has to be signed in as them, so this suits relatives who already use a coding agent with GitHub.
- **A public copy of the guide only.** Make a second, public repository, for example `<name>-contribute`. Put its address in `guide`, set `site_address`, build, and then:

  ```
  git clone https://github.com/<owner>/<name>-contribute /tmp/public-guide
  python3 tools/sync_public.py /tmp/public-guide
  ```

  Look through it, commit and push. It holds the guide and an index of people who have died, and the script stops if someone living is named. Anyone can read it, so ask the owner first.

**2. Settings.** In `family.config.json` set `repository` to `owner/name` and `guide` as above. Build and publish. "Add your side of the family" now appears on the site.

**3. Try it.** Have an assistant that knows nothing about the project read the guide and hand in a small packet.

**4. Decide how packets are taken in.** The owner can start it by hand: "Follow MAINTAINER-RUN.md." If their tool can run tasks on a schedule, a daily or weekly run can do it unattended. It needs a shell, `gh` signed in with access to this one repository, web access, and a browser for the test. The first command of the run looks whether anything is waiting, so an empty run costs almost nothing. Before switching it on, tell the owner plainly that it publishes on its own what passed every gate, that it never pays, signs in or writes to anyone except on the pull requests, and that a summary comes at the end of each run.

## What a contributor cannot do

Overwrite anything, change files outside their own packet folder, raise a grade, or put someone living on the tree beyond a name. The check on the pull request and the gates in the build hold this, not trust.

End of family-contributions.md
