# Event formats for later releases

Research checked December 17, 2026. These ideas are outside the first release.

## Heroines Battle

[Bandai’s Heroines Battle Vol.2](https://en.onepiece-cardgame.com/events/heroines-battle-vol2.html) uses Standard Regulation with a limited selection of Leaders. Add a dated allowlist of Leader card numbers to a format. Enforce it on the primary unit in the deck editor, importer and referee alongside ordinary Standard checks. Verify the permitted numbers and event dates for each edition before adding it. Keep old editions available for replays.

## Red Bull “Double Down”

The owner’s description is “one DON, and DON gives +2000”. The organizer calls the event [Red Bull Double Don!!](https://www.redbull.com/us-en/events/red-bull-double-don) and describes special cards with double power.

[CHECK] Verify the exact rules in the [organizer’s official rules](https://policies.redbull.com/custom/99c18c40-5630-44ff-8e0f-c57b9423e7fb/Red%2BBull%2BDouble%2BDon%21%21%2B2026%2BOfficial%2BRules_EN-5PnMSVRa.pdf) and with [Bandai](https://en.onepiece-cardgame.com/events/). Confirm the number of DON!! cards, whether “one” refers to the deck or another limit, when they enter play and what doubling changes. The engine would need format-level overrides for resource deck size and attach bonus, plus tests for costs, timing and removal.

## Safe overrides for event formats

Start from one dated base format. Allow only explicitly typed fields for deck limits, permitted primary units, resource counts and attach bonuses. Reject unknown fields, invalid references, negative counts, unsupported combinations and conflicting limits. Keep overrides as data with no executable expressions. Apply them before checking decks and creating the opening state. Keep the resulting rules immutable for the match.

Have the referee and both seats compare the same version, format and effective rules fingerprint. Record the selection in saves and replays. Test that base games and concurrent events stay separate. Check the [Comprehensive Rules and tournament manual](https://en.onepiece-cardgame.com/rules/), [restrictions](https://en.onepiece-cardgame.com/news/restriction.html) and the organizer’s event sheet before supporting any override.
