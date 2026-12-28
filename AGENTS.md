# kbnet: agent instructions

These apply to Claude Code, Codex and every other agent, and to the people
directing them. `CLAUDE.md` is a link to this file. Read `README.md` first: it
says what this repository is and how it is built and shipped.

## The roadmap

The dev roadmap is in Mission Control (`eng.greenmars.com/roadmap`). Its cards
are kept in Margo, and this repo's are under product `kbnet`.

- **Before new work, look for it there.** For a feature, a fix or a change in
  behaviour, search the open cards first: `list_roadmap` on the Margo MCP with
  product `kbnet` and a `query`, or the Roadmap page. Not needed for a
  typo-sized change, or when the person started you from a card.
- **If the work is already a card and the person didn't start from the
  roadmap, say so before you build.** Give the card's title, bucket and owner.
  It may be someone else's, half done on another branch, blocked, or planned
  differently. Say it once and take their answer.
- **When a feature merges, remind them to bring the roadmap up to date**, if
  there is anything to update: move its card to Done and put the pull request
  in the card's link. For a feature that never had a card and that others
  would look for, suggest adding one. Change cards yourself
  (`move_roadmap_card`, `update_roadmap_card`, `add_roadmap_card`) only when
  they ask.
- **If you can't read the roadmap** (no Margo connector, or no Roadmap
  access), say you couldn't check and carry on. Don't guess what is on it.
