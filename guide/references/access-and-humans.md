# When only a person can open the door

Many records that matter sit behind something an assistant must not do: making an account, typing a password, passing a "verify you are human" check, paying, visiting a library, writing to an archive, or asking an aunt. The project this process comes from found that out the useful way. One free account on one large records site, made by the family in a few minutes, opened birth registers, censuses, draft cards and parish books that had been closed before. Nothing else unlocked as much. Ask about it early.

So a locked source is a decision for the person, and your job is to make that decision easy and well informed. FamilySearch is the example used here, but the pattern is the same for a paid site, a library card, a certificate from a county office or a phone call to a cousin.

## First, know how you will read it

Work this out before asking anyone to open anything, and say it in the request.

1. **You can drive the person's own browser.** They sign in themselves and tell you when they are in, and you read there. An account opened in one browser does nothing for a different one, such as a cloud browser.
2. **You cannot, so the person is your eyes.** Give them one exact link or one exact search at a time, say what to look for, and ask them to paste the text or send a screenshot. Read it, then give the next. Ask for no more than about five in a sitting. These pictures are for reading only and never go on the website. `source-recipes.md` shows how to build links that land on the right search.
3. **Neither will work.** Do not ask for the account yet. Write the request down, so that a later session with a browser, or somebody else, can take it up.

If a site asks for proof that someone is human, stop and leave it. Offer the person the page address, so that they can open it in their own browser and pass the check themselves, then carry on by whichever way applies. If you are signed out, ask them to sign in again.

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

> The birth registers for your great-grandfather's town in the 1890s are on FamilySearch, which is free but needs an account. They should show his birth entry with his mother's name. If you make a free account at familysearch.org, [I can read the records in your browser while you are signed in / I will give you a link to each record and you can send me a screenshot]. It takes about five minutes, and it is fine to say no or not now. Please don't send me the password. I will only search and read.

## What you never do, whoever asks

- Create an account, or type a password, PIN, security answer or sign-in code. If they paste one into the chat, do not use or repeat it, ask them not to, and suggest changing it if they use it elsewhere.
- Solve or get around a human check, unless your own environment has a proper way to ask the person's permission first.
- Get round a paywall, a block or a site's terms by another route.
- Use one person's sign-in for another. Each contributor uses their own accounts. Credentials never go in a file, a packet or a repository.
- Add, edit, attach or message anything on a records site, or open its account or settings pages.
- Contact an archive, a church, a cemetery or a relative in the person's name. Draft the message for them to send.

## Using an opened source well

- Go at a person's pace: one page at a time, no rapid paging through hundreds of images, and no second tab or helper agent on the same site. A site that sees unusual activity locks the account.
- If a warning or a block appears, stop using that site and tell the person.
- Record how you got in, in each source's `access` field, with enough detail (collection, volume, page, line, exact wording) for someone else to find the record again.

## Known gated sources

| Source | What a person must do | What it tends to unlock | Pictures on the site? |
|---|---|---|---|
| FamilySearch | Free account, stay signed in | US censuses 1850 to 1950, state censuses, births, marriages and deaths with register images, passenger lists, naturalisations, draft cards, Irish civil indexes, parish books and civil registers for a great many countries | No. Its terms and its contracts with record holders do not allow it. Use the fact, the citation and the link, and look for the same record on an open archive. |
| Ancestry, Findmypast, MyHeritage, newspapers.com | Paid. Many public libraries give free access inside the building, some from home with a card. Ask whether they already subscribe. | Directories, newspapers, census images, original certificates | No, for the same reason. A subscription pays for looking. |
| Find a Grave, BillionGraves | Often block automated reading. The person can look and tell you what the stone says. | Burial places, dates, family plots | A photo they took themselves, yes. Other people's, only with permission. |
| State and county record offices | An email or a form, sometimes a small fee | Certificates that name parents. These settle more open questions than anything else. | Usually, for a certificate they ordered. Ask the office if it says otherwise. |
| Archives abroad | An email, often in the local language | Baptisms and civil births naming parents and grandparents | Ask permission and record the answer. |
| The family itself | A call or a message to an older relative | Maiden names, middle names, who is in a photograph, where the family Bible went | Their own photographs, with their agreement, of people who have died. |

If you meet a gated source that is not in this table, note what it needed and what it held, so that the next session knows.

End of access-and-humans.md
