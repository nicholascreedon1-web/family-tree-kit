# Private records of what was taken in

Kept by the maintainer. Nothing here reaches the site. There is one folder for each packet, with the same name as its folder in `packets/`, or `<date>-form-<surname>` for one that came through the website's form:

- `accepted.json`: the packet as it was accepted, after the second check, with refused items taken out
- `check.json`: the rows of the second check
- `record.md`: how it came (a file from a relative, or the pull request and the commit it was reviewed at), what was added, what was held back and why, and the answer to each validator warning

`credits.md` says who contributed what and whether they agreed to be named. `form-log.md` lists the form submissions that have been dealt with.

A folder in `packets/` with no `record.md` here was merged by a run that did not finish. The next run takes it up like an open pull request.
