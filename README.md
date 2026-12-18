# One Piece Card Game rules

This is TCGgym's unofficial rule set, version **0.1.1**. The rules are written in our own words and verified by [Karan Kochar](https://karankochar.dev) against the [Comprehensive Rules](https://en.onepiece-cardgame.com/pdf/rule_comprehensive.pdf), version 1.2.1. The [manifest](manifest.json) records the document hash. See [Sources and third-party notices](PROVENANCE.md) for the other references.

The [rule set](ruleset/ruleset.json) describes the table and legal plays. The [format](formats/cr-1.2.1.json) pins the rules document and contains no bans or restrictions. The [35 original test cards and two decks](test-cards/) exercise the engine. No published card catalog or pictures are included.

## How a game works

The section numbers below refer to the Comprehensive Rules. The [core scenarios](https://github.com/pyrotank41/tcggym/blob/main/crates/tcggym-engine/src/tests_m7.rs) exercise these decisions with original cards.

| Rule sections | What the engine does |
| --- | --- |
| 2, 3, 5-1 · Deck construction | Check one Leader, 50 main-deck cards and 10 DON!! cards. Check Leader colors and the four-copy limit for main-deck card numbers. Keep the DON!! deck visible and the main deck hidden. |
| 5-2 · Setup | A seeded flip picks who chooses the first player. Resolve start effects, draw five cards and ask about a mulligan in turn order. Set Life from each Leader's stat. |
| 6-2 through 6-4 · Start of turn | Resolve start effects before refresh. Return attached DON!! and ready the active player's cards. The first player skips their first draw and takes one DON!! on that turn. Later DON!! phases take up to two. |
| 3-7, 3-8, 6-5 · Main phase | Pay by resting active DON!!, use abilities or give DON!! to a Leader or Character. Each given card adds 1,000 power during its owner's turn. A sixth Character requires making room. A second Stage replaces the first. |
| 6-5-6, 7-1 · Attack | Neither player attacks on their first turn. Rest an eligible attacker and choose the opposing Leader or a rested Character. A newly played Character normally waits until a later turn. |
| 7-1-2, 10-1-4 · Block | An eligible Blocker can rest and take over as the target. A card can't block for itself, even if it gains the keyword during this attack. |
| 7-1-3 · Counter | Discard a card with a Counter value or pay for a Counter Event. If a combatant leaves during this window, finish the open window and skip damage. |
| 7-1-4, 7-1-5 · Resolution | Equal power favors the attacker. A defeated Character is knocked out. A hit on the Leader deals damage. Resolve end-of-battle effects. |
| 4-6, 10-1-5 · Life | Check each damage card in order. Its owner can take it into hand or use an eligible Trigger. An activated card goes to the trash after resolution if the effect hasn't moved it elsewhere. |
| 6-6, 8-6 · Timing | The turn player handles their simultaneous effects first. Players order their own eligible effects. End Phase expiries and turn-duration cleanup use separate steps. |
| 1-2, 9-2 · Ending | A hit on a Leader with no Life loses the game. Double Attack at one Life takes that card and allows its Trigger. The remaining point of that hit doesn't end the game. An empty deck normally loses immediately. |

## Rulings worth testing

The [timing and visibility tests](https://github.com/pyrotank41/tcggym/blob/main/crates/tcggym-engine/src/tests_qa2.rs) include cases from the publisher's [rules and Q&A](https://en.onepiece-cardgame.com/rules/).

- **Selecting a group** (4-8-1, 8-6-2). Finish choosing cards before applying the operation. A batch of cards played together shares one group of entry reactions. A card removed before its queued entry effect begins can't start that effect.
- **Replacement effects** (8-1-3-4). Try the affected card's own replacement first. When replacements have equal priority, the player can choose the order. An action that requires actual destruction doesn't follow a move that replaced the destruction.
- **Protected cards** (Q&A for OP04, page 8, and OP09, page 8). A player can select a protected card for an effect even when protection prevents the move. A prevented move can't pay a required cost.
- **Reveals** (11-2). Temporary reveals close with the effect or payment. A required ordered hand-to-deck move shows the selected identities without showing their order. A private look stays with the player who looked.

## Limits and practice choices

- A printed Counter adds power to the current defender, including a Blocker after a redirect. The general Q&A (page 3, question 6) allows a wider choice of recipients. Counter Events use their own targeting rules. See the [Counter tests](https://github.com/pyrotank41/tcggym/blob/main/crates/tcggym-engine/src/tests_w2h.rs).
- Use the dated formats for rotation and bans. Check event-specific entry and release-date restrictions separately.
- To bound a practice game, the pack caps actions at 400 per turn and sets a 200-turn limit with Life as the tiebreak. The engine can also stop a loop at its effect-step limit.
- Passing these scenarios doesn't establish how every card interaction works. Version 0.1.1 is early. If a ruling looks wrong, [report the turn](https://github.com/pyrotank41/tcggym-onepiece/issues) with the rule set version, cards, choices and expected result.

## Formats and releases

**Standard Regulation** is the default. The [November 27, 2026 list](formats/standard-2026-11-27.json) and [October 12 list](formats/standard-2026-10-12.json) allow blocks 2–5 and X. The [April 2027 rotation](formats/standard-2027-04-01.json) moves to blocks 3–6 and X. It carries forward the latest published restrictions until the publisher announces a change.

**[Extra Regulation](formats/extra-2026-11-27.json)** allows every block. The same bans, pair limits and copy limits apply. Extra Grand Battle is an event played under this format.

Dates are inclusive. The importer uses [block assignments](ruleset/blocks.json) to recognize older printings with updated eligibility. See [sources](PROVENANCE.md) and [event ideas](ROADMAP/BACKLOG.md).

TCGgym includes this game for offline play. The original cards here are examples. The published card data (numbers, names, text, stats and engine definitions) lives in the separate [card data repository](https://github.com/pyrotank41/tcggym-onepiece-cards), which TCGgym installs and updates automatically. Card pictures are a separate download after signing in.

**Beta rules** is an opt-in channel for test formats. Players choose it in the app's update settings. It carries the stable rules plus formats that are still being checked. Beta formats are never Standard or Extra Regulation and never used for ranked play. When preview cards are present, it also carries a **Preview** format: the current Standard with preview cards allowed. See [release instructions](RELEASING.md#beta-channel).

**[Red Bull Double DON!! (beta)](beta/formats/red-bull-double-don-2026-11-27.json)** follows the organizer's [event rules](PROVENANCE.md#red-bull-double-don). The format replaces one of each deck's ten DON!! cards with a **Double DON!!**. It gives +2,000 power during its owner's turn instead of +1,000. It is the first DON!! each player receives and has its own spot in the cost area. For costs, conditions and counts it is one DON!! card. Players choose whether it is the DON!! they pay with, set active, give or return. The card pool is Standard Regulation. The format notes mark the provisional readings. It needs TCGgym 0.2.3 or later.

Run `./validate.sh /path/to/tcggym` to check this working copy against the pinned engine. See [release instructions](RELEASING.md) and the [pack reference](https://github.com/pyrotank41/tcggym/blob/main/docs/FORMAT_V0.md).

[GNU AGPL version 3 or later](LICENSE). Unofficial; not affiliated with any card game publisher.
