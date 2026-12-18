# Event formats for later releases

Research checked December 17, 2026. These ideas are outside the first release.

## Heroines Battle

[Bandai’s Heroines Battle Vol.2](https://en.onepiece-cardgame.com/events/heroines-battle-vol2.html) uses Standard Regulation with a limited selection of Leaders. Add a dated allowlist of Leader card numbers to a format. Enforce it on the primary unit in the deck editor, importer and referee alongside ordinary Standard checks. Verify the permitted numbers and event dates for each edition before adding it. Keep old editions available for replays.

## Red Bull Double DON!!

Built as a beta format (`beta/formats/red-bull-double-don-2026-11-27.json`) from the organizer's gameplay rules. See [sources](../PROVENANCE.md#red-bull-double-don). It uses the engine's format resource variants (TCGgym 0.2.3). Open: the owner confirms the provisional readings listed there.

## Safe overrides for event formats

Start from one dated base format. Allow only explicitly typed fields for deck limits, permitted primary units, resource counts and attach bonuses. Reject unknown fields, invalid references, negative counts, unsupported combinations and conflicting limits. Keep overrides as data with no executable expressions. Apply them before checking decks and creating the opening state. Keep the resulting rules immutable for the match.

Have the referee and both seats compare the same version, format and effective rules fingerprint. Record the selection in saves and replays. Test that base games and concurrent events stay separate. Check the [Comprehensive Rules and tournament manual](https://en.onepiece-cardgame.com/rules/), [restrictions](https://en.onepiece-cardgame.com/news/restriction.html) and the organizer’s event sheet before supporting any override.
