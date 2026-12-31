# When you can only chat

**First, check that this is really you.** Many chat assistants can now run code in a sandbox. If you can run Python and can get the kit, by download, by `git clone` or from a zip file that the person attaches, you are not chat-only. Follow `START-HERE.md` and hand back the HTML file. The person can download the kit from https://github.com/nicholascreedon1-web/family-tree-kit/archive/refs/heads/main.zip and attach it. That needs no account. If your sandbox has no internet but you can search the web in the chat, do the research in the chat and the building in the sandbox.

The rest of this page is for an assistant that cannot run programs at all. You can still do the most valuable part, the interview, the research and the checking, and end with one file, called a packet. Any assistant that can run programs turns it into the finished tree in a few minutes.

Read these first, in full. If you cannot open them, ask the person to attach them from the download above.

- `START-HERE.md`, the first message, and `docs/interview.md`
- `guide/references/research-playbook.md`, `source-recipes.md`, `access-and-humans.md` and `checker.md`, all in `guide/references/`
- `guide/references/packet-format.md`, with `guide/assets/example-packet.json` as the example

Then:

1. **Interview** the person. Begin with "Your first message to the person" in `START-HERE.md`. Keep what they say in the file from the start.
2. **Research** one line at a time, one generation at a time. If you cannot search the web, say so at once: the person can look things up and paste what they find, and you say what to search for and read the results.
   Ask the person to save a picture or a screenshot of each record as they open it, named as you say. They hand these over with the packet, and the best ones go on the tree.
3. **Check** each generation with your notes set aside. Better still, give the person the numbered list of claims with their citations, and have them paste it, together with `checker.md`, into a new chat or a different assistant. That second pair of eyes counts as `independent-agent`.
4. **Write the packet**: one JSON file in the format of `packet-format.md`. For a new tree there is nothing to hang it from yet, so:
   - `anchor.tree_ids` is empty, and `anchor.note` says "A new tree. The person at the centre is in living_links."
   - `living_links` has the person at the centre first, with `own_view` as `yes`, and then every living adult between them and the people who have died, by name only
   - `index_date` is today's date
   - the link from the last living person to the first who has died shows as uncertain, unless a check row proves it from a record. A grandparent with no record at all goes under `leads` and not under `people`
   - go through the checklist at the end of `packet-format.md` by hand
5. **Give it to the person** as a file, `family-packet-<surname>-<date>.txt`, or in one code block. Update it after every generation and say: "Please keep this. If this chat stops, start a new one with the same link and attach this file, and it will carry on."

## Building from the file

The person gives the packet to an assistant that can run programs, and says: "Read https://github.com/nicholascreedon1-web/family-tree-kit, follow START-HERE.md, and start from this packet." That assistant does the following:

1. Steps 4.1 and 4.2 of `START-HERE.md`, with the person at the centre as the packet names them. Then `python3 tools/build.py --no-browser` once.
2. Validate and convert, into a folder outside the project:

   ```
   python3 guide/scripts/validate_packet.py <packet> --index data/tree-index-full.tsv
   python3 guide/scripts/packet_to_project.py <packet> /tmp/converted --site site/data.js --name first
   ```

   An error that the anchor or a person cannot be found usually means that the name at the centre is spelled differently in the two places.
3. Read what was written. Open the records behind the parent links again (`guide/references/checker.md`). Copy the files into `data/` and the fixes script to `tools/fixes1.py`, and add the places. Put the person's pictures of the records on the tree with `tools/add_picture.py`, as `docs/data-format.md` shows under "Artifacts".
4. Keep the packet in `research/`. Its memories, leads, dead ends and next steps go into the notes there.
5. Go on with `START-HERE.md` from step 4.7, and give the person both files.

End of chat-only.md
