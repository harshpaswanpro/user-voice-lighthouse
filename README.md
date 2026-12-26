# User voice lighthouse

> **Who should be answered first?** 117 of 118 unhappy reviews got a reply, but only 18 of 80 replies held the answer.

**When 118 unhappy users write to an English-speaking app, who should be answered first, and what should the reply say?**

A support desk built on 600 real app reviews: a priority queue, a reply checker, a weekly note for the product team, and guides for calling users. It opens as a 3D lighthouse you can steer.

### [▶ Take the night watch](https://harshpaswanpro.github.io/user-voice-lighthouse/)

[![A lighthouse at night: the beam finds a boat, a reply is written, and the boat sails to harbour](assets/lighthouse.gif)](https://harshpaswanpro.github.io/user-voice-lighthouse/)

Each boat is one review with one to three stars. Its colour is the topic, and its distance is how far the public reply left that person from an answer. Turn the lamp, hear a call and write back. A reply that passes the check brings the boat in.

## What I found

I read 600 public reviews of [Stimuler](https://play.google.com/store/apps/details?id=com.stimuler), newest first, from 16 October to 21 December 2026.

- **The team is quick.** It replied to 117 of 118 unhappy reviews, and 91 of 113 heard back by the next day.
- **Few replies hold the answer.** Of the people who gave a reason, **18 of 80** got an answer in the reply and **50** were asked to write in.
- **Some had already written in.** Twelve people said so. For the nine whose reply came later, five got a priority contact and 4 of 9 were sent to the same inbox again.
- **Lesson level is the most common reason**, just ahead of the AI tutor and calls.

![What the public reply did, by topic](assets/replies.png)

## What a support team can use

| File | What it does |
|---|---|
| [`results/queue.csv`](results/queue.csv) | Everyone in the order to answer them, with the reason, the next step and which team to tell |
| [`results/weekly_note.md`](results/weekly_note.md) | One page for Monday: what changed, and five people to look at first |
| [`results/reply_macros.csv`](results/reply_macros.csv) | Ten model replies to adapt |
| [`guides/`](guides) | How we reply, how to hand a bug to another team, a 15-minute user call and its log |

Check a reply before it goes out:

```
$ voicelight check "Sorry for the inconvenience. Please email us." --topic money --wrote-before
- It does not name their problem, so it could be sent to anyone
- They already wrote to support; do not ask them to write again
- It gives no next step and no time
- They have waited once already; say when they will hear back
- It uses a stock phrase
```

## Can it sort messages by itself?

**No, and I measured why.** I fixed the sorting rules first, then tested them on 49 older reviews I had not read.

| On unseen reviews | Result |
|---|---|
| Spotted whether the person had already contacted support | 49 of 49 |
| Named a topic at all | 10 of 49 |
| Named the right topic | 8 of those |

So the rules are good enough to pull repeat writers to the front, and a person still reads every message. Only four of the 49 had written before, so more data could change that score.

## Limits

- I chose each topic by hand, alone. A second reader would move some.
- Reviews are not a fair sample of users, and the counts are small.
- A public "please write to us" may lead to a good private answer. I cannot see those.
- The points that set the order are my judgement. Change them in [`config.yml`](config.yml).
- The checker reads words, not truth. It cannot tell whether a promise will be kept.
- Practice messages and model replies are my own words, not real reviews.

No names, review text or reply text are stored. See [`data/README.md`](data/README.md).

## How it works

1. `reviews.py` loads the coded reviews and refuses any value outside the code list.
2. `triage.py` reads a message with fixed rules and works out the queue.
3. `replies.py` checks a reply. The page uses the same patterns.
4. `report.py` writes the numbers, the weekly note and the chart.
5. `site.py` writes the page. The sea, boats and light are WebGL written for this project, with no libraries.

## Run it

```
pip install -e ".[dev]"
voicelight run
pytest
```

With Docker: `docker build -t voicelight . && docker run voicelight`

The tests check the rules, the queue, every reply problem, the data file and the page, and fail if this README stops matching the numbers.

[MIT licence](LICENSE). An independent project, not connected to Stimuler.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
