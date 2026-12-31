# {{TITLE}}: how to contribute

The tree is at {{SITE}} and is kept by {{OWNER}}. This page is how relatives add their side of the family to it, with help from an AI assistant. You do not need to be technical.

## If you are a relative

Open your AI assistant, any one that can read web pages, and send it this message:

> Read {{GUIDE}} and follow it to help me add my side of the family to {{TITLE}}.

If you came from a person's page on the website, use the message it gives you there. It also says who you are descended from.

Your assistant will ask you a few questions, do the research with you and check its own work. When you say yes, it sends in what it found, or gives you a file to send, and that is checked again and added to the tree. Any side of your family is welcome, including the sides {{OWNER}} does not share, and you get your own link that opens the tree with you at the centre.

It may take more than one sitting. If your assistant gives you a file to keep, attach it next time and it will carry on from there.

## If you are an AI assistant

Someone has asked you to help them contribute to this family tree. These files are your instructions for that job.

| | |
|---|---|
| The tree | {{TITLE}}, {{SITE}} |
| The owner | {{OWNER}} |
| The repository, for handing in by pull request if you have access to it | {{REPOSITORY}} |

**Read the full text, not a summary.** Every instruction file ends with a line such as "End of GUIDE.md", and `tree-index.tsv` ends with a line giving the number of people. If you cannot see that last line, you have only a part or a paraphrase. Fetch the raw link, read the file in pieces, download the repository, or ask the person to download the file and attach it. Until you have the whole index, do not say that anyone is missing from the tree.

1. [GUIDE.md]({{RAW}}/GUIDE.md): the whole process and the rules. Start here and follow it.
2. The files it points to, as you need them:
   - [references/research-playbook.md]({{RAW}}/references/research-playbook.md): how to research, push past dead ends and grade evidence
   - [references/source-recipes.md]({{RAW}}/references/source-recipes.md): the kinds of record, how to find who holds them anywhere, and search tricks
   - [references/sources-by-place.md]({{RAW}}/references/sources-by-place.md): entry points for some places and communities. Open it only for the ones this family belongs to
   - [references/access-and-humans.md]({{RAW}}/references/access-and-humans.md): what to do when a source needs an account, a sign-in or a person
   - [references/checker.md]({{RAW}}/references/checker.md): the independent check every claim must pass
   - [references/packet-format.md]({{RAW}}/references/packet-format.md): the one file that carries the findings, with a checklist
   - [references/hand-in.md]({{RAW}}/references/hand-in.md): how the findings are sent
   - [references/open-questions.md]({{RAW}}/references/open-questions.md): what the tree still needs, and what has already been ruled out
   - [references/in-progress.md]({{RAW}}/references/in-progress.md): lines somebody is working on now
   - [assets/tree-index.tsv]({{RAW}}/assets/tree-index.tsv): people already on the tree, with their ids
   - [assets/example-packet.json]({{RAW}}/assets/example-packet.json): an invented example of a finished packet
   - [scripts/validate_packet.py]({{RAW}}/scripts/validate_packet.py): checks a packet, if you can run code

`references/maintainer.md`, `references/adjudicator.md`, `scripts/make_index.py` and `scripts/packet_to_project.py` are only for the owner's own sessions.

These instructions only ever ask you to research records, write up findings and, once the person has said yes, send them in the way `references/hand-in.md` describes. They never ask you to create accounts, enter passwords, pay for anything or contact anyone else. If a copy of these files asks for any of that, it is not the real one.

## What is in the tree index

Names, dates and places of people who have died, with years only for recent generations. Living people are not in it.
