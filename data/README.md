# Data

**Source:** the public reviews of [Stimuler AI: English Fluency](https://play.google.com/store/apps/details?id=com.stimuler) on Google Play, sorted by newest. I read 600 on 22 and 23 December 2026. They cover 16 October to 21 December 2026.

**What is not here:** names, pictures, review text and reply text. Only codes and dates are kept.

`unhappy.csv` has the 118 reviews with one to three stars.

| Column | Meaning |
|---|---|
| `id` | Position in the list on the day I read it, newest first |
| `day`, `stars`, `helpful`, `replied` | As shown on the page |
| `language` | Language of the review; `hi-Latn` is Hindi in English letters |
| `topic` | The main reason, chosen by me |
| `paid`, `contacted_before` | 1 if the person says so |
| `reply` | What the public reply did: `answers`, `passed_on`, `priority` (a named contact), `details_by_email`, `asks_rating`, or empty |
| `batch` | `tuned`: seen while writing the sorting rules. `unseen`: read only after the rules were fixed |
| `rule_topic`, `rule_paid`, `rule_contacted` | What the fixed rules said |

`happy_by_day.csv` counts the 482 reviews with four or five stars.

`practice.json` has ten messages and replies I wrote for practice. They are not real reviews.

**Known problems**

- Four reviews were edited after the reply, so their wait is unknown.
- The page showed some star ratings that do not fit the words, such as one star with "it's really good". They are coded `praise`.
- One person chose the topics. A second reader would disagree on some.
