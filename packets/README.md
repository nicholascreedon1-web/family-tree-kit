# Handing in a research packet

This folder is the way in for relatives' research, once the owner has set that up (`docs/family-contributions.md`). If you are an assistant helping someone add their side of the family, start with `guide/GUIDE.md`, which has the whole process and the rules. `guide/references/hand-in.md` says how to send the result. This page is the same thing in short.

1. Branch from `main`: `contrib/<surname>-<yyyy-mm-dd>`.
2. Add one folder and nothing else:

   ```
   packets/<yyyy-mm-dd>-<surname>/packet.json
   packets/<yyyy-mm-dd>-<surname>/<picture>.jpg      only pictures the packet lists with may_publish true
   ```

3. Check it before you push, and fix every error:

   ```
   python3 guide/scripts/validate_packet.py packets/<folder>/packet.json --index data/tree-index-full.tsv
   ```

4. Open one pull request into `main`, titled `Research packet: <what it covers>`. While you are still working, title it `Starting: <surname> line, <place>`.
5. An automatic check answers in a comment. If it found something, fix it on the same branch and push again.

The maintainer rechecks every link against its record, publishes what holds up, and answers on the pull request.

Never push to `main`, never merge, and never change or add a file outside your own folder. The check fails if you do. To hand in more on a line that has already been merged, use a new folder with a new date.
