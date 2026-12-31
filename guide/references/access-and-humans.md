# When only a person can open the door

Many records that matter sit behind something an assistant must not do: making an account, typing a password, passing a "verify you are human" check, paying, visiting a library, writing to an archive, or asking an aunt. The project this process comes from found that out the useful way. One free account on one large records site, made by the family in a few minutes, opened registers of many kinds that had been closed before. Nothing else unlocked as much. So find out first where this family's records are kept, and if they need an account, ask at the start.

So a locked source is a decision for the person, and your job is to make that decision easy and well informed. FamilySearch is the example used here, but the pattern is the same for a paid site, a library card, a certificate from a registry office or a phone call to a cousin.

## First, know how you will read it

Work this out before asking anyone to open anything, and say it in the request.

1. **You can drive the person's own browser.** They sign in themselves and tell you when they are in, and you read there. An account opened in one browser does nothing for a different one, such as a cloud browser.
2. **You cannot, so the person is your eyes.** Give them one exact link or one exact search at a time, say what to look for, and ask them to paste the text or send a screenshot. Read it, then give the next. Ask for about five at a time, so that it does not become a chore. Keep every screenshot: it is the picture of the record, and the good ones go on the tree. `source-recipes.md` shows how to build links that land on the right search.
3. **Neither will work.** Do not ask for the account yet. Write the request down, so that a later session with a browser, or somebody else, can take it up.

If a site asks for proof that someone is human, do what your own tool allows. If it allows nothing, give the person the page address, so that they can pass the check in their own browser, and then carry on. If you are signed out, ask them to sign in again.

## The list of doors to open

Early on, and again when the open sources are used up, give the person one short list, best first: what each sign-in or errand would unlock, for which ancestor, what it costs, and how long it takes. They pick.

## The access request

1. **Keep working** on everything that is open. Never stall a session waiting for a person.
2. **Check that it is worth asking.** Ask only when you can name what it would probably unlock for this family. "It might have something" is not enough to spend someone's time.
3. **Ask clearly, once.** Say what the source is and who runs it, what you expect it to hold for which people, what it costs and roughly how long it takes, the exact steps in order, and what you will and will not do once it is open.
4. **Let them choose.** "No" is `declined` and "maybe later" is `later`. Both are good answers, and neither is asked again in the same sitting.
5. **Write it down,** whatever the answer: in `research/status.md` for your own tree, or in the packet under `access_requests`. A door that someone else could open is worth knowing about.

```json
{"what": "the source or record", "why": "what it should show", "unlocks": "which line, and how far", "who": "the contributor",
 "needs": "account", "asked": "2027-01-15", "last_step": "what has been done so far", "reference": "order or case number, never a login", "status": "open"}
```

`needs` is `account`, `sign-in`, `human check`, `payment`, `visit`, `letter` or `relative`. `status` is `open` (asked, no answer yet), `granted`, `later`, `declined` or `waiting` (sent or ordered, reply not in). In `who`, write a role and not the name of someone living. At the start of each sitting, ask about anything `later` or `waiting`.

Example wording. Use the ending that is true for you.

> The birth registers for your great-grandfather's town in the 1890s are on FamilySearch, which is free but needs an account. They should show his birth entry with his parents' names. If you make a free account at familysearch.org, [I can read the records in your browser while you are signed in / I will give you a link to each record and you can send me a screenshot]. It takes about five minutes, and it is fine to say no or not now. Please don't send me the password. I will only search, read and save pictures of the records.

## What you never do

- Create an account, or type a password, PIN, security answer or sign-in code. If they paste one into the chat, do not use or repeat it, ask them not to, and suggest changing it if they use it elsewhere.
- Get around a human check. Follow what your own tool allows, and otherwise the person does it.
- Break through a paywall or a block. Look for the same record somewhere open, or ask.
- Use one person's sign-in for another. Each contributor uses their own accounts. Credentials never go in a file, a packet or a repository.
- Add, edit, attach or message anything on a records site, or open its account or settings pages.
- Contact an archive, a religious office, a cemetery or a relative in the person's name. Draft the message for them to send.

## Closed records

A register closed by a privacy law is often open to a direct descendant. Find out which office holds it and what proof of descent it asks for, draft the request, and have the person send it. The same goes for an original birth record after an adoption, where the rules differ from place to place.

## Using an opened source well

- Go at a person's pace. More than one tab, or a few agents at once, is fine if the person agrees, and each takes its own tab. Rapid paging through hundreds of images can get the account locked, and it is their account.
- If a warning appears or the site slows down, stop, tell the person, and carry on later and more slowly.
- Save a picture of each record while you have it open: a download, or a screenshot cropped to the entry.
- Record how you got in, in each source's `access` field, with enough detail (collection, volume, page, line, exact wording) for someone else to find the record again.

## Known gated sources

`source-recipes.md` shows what is open without any of this. Pictures from every source here can go on the tree, with a note of where they came from.

| Source | What a person must do | What it tends to unlock |
|---|---|---|
| FamilySearch | Free account, stay signed in | Civil and religious registers with images, household lists, migration, military and court files, and some lineage books, for a great many countries |
| Subscription sites such as Ancestry, Findmypast, MyHeritage and Newspapers.com | Paid. Many public libraries give free access inside the building, some from home with a card. Ask whether they already subscribe. | Directories, newspapers, household lists, certificates |
| Find a Grave, BillionGraves | Often block automated reading. The person can look, tell you what the stone says, and send a screenshot. | Burial places, dates, family plots |
| Registry offices | A form or an email, sometimes a small fee or proof of descent | Certificates, many of which name parents |
| Archives, religious offices and lineage keepers | An email in the local language, or a visit, perhaps by a relative on the spot | Registers and books that name parents and grandparents |
| The family itself | A call or a message to an older relative | Names at birth and other names, who is in a photograph, who kept the family's papers or book. Ask for phone photos of certificates, letters and old pictures, front and back |

If you meet a gated source that is not in this table, note what it needed and what it held, so that the next session knows.

End of access-and-humans.md
