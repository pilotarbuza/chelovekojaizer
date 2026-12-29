# English

English has the best evidence. Letters are explained in `sources.md`.

## What was measured

- GPT-4o uses present participial clauses at 5.3 times the human rate and nominalizations at 2.1 times. Instruction-tuned Llama 3 sits at 2 to 5 and 1.5 to 2 times. **A**
- GPT-4o uses agentless passive about *half* as often as people. Hunting every passive is the wrong fix. **A**
- "Camaraderie" and "tapestry" appear over 100 times more often in GPT-4o text than in human text. **A**
- Experienced readers cite vocabulary most often (53% of explanations), then sentence structure (36%), grammar and punctuation (25%), originality (24%), quotes (22%). Vocabulary is also behind many of their false alarms. **A**
- In professional edits of model prose, the largest group was awkward word choice (28%), then sentence structure (20%), needless exposition (18%) and cliché (17%). **A**

## Replace or delete

| Pattern | Do this | Ev. |
|---|---|---|
| delve, underscore, showcase, intricate, crucial, additionally | Rebuild the sentence | A |
| foster, bolster, garner, leverage, pivotal, vibrant, seamless, landscape, realm | Same, unless it is the exact term | C |
| stands as a testament to, plays a crucial role, rich heritage | Give the fact, or delete | C |
| serves as, functions as, boasts | is, has | C |
| not just X, but Y; it's not X, it's Y | State Y | C |
| , highlighting / underscoring / reflecting … | Cut, or make it a sentence with evidence | A |
| experts say, studies show | Name them | C |
| it's worth noting, when it comes to | Delete | C |
| let's dive in, here's the thing, the result? | Delete | C |
| in conclusion, overall, ultimately | Delete with the repeated summary | C |
| despite these challenges, continues to thrive | Name the problem and stop | C |
| the future looks bright, only time will tell | End on the last fact | C |

## Sentences

- Put actors and verbs back: "the implementation of the policy led to a reduction in" → "the policy cut".
- Vary length because the thoughts differ in size. A string of six-word sentences is as mechanical as a string of twenty-word ones.
- Contractions are normal outside formal genres. Adding them does not fix an empty text, and newer models use them freely.
- Repeat a noun when it is the same thing. "The city… the metropolis… the urban hub" is a carousel.
- Starting with "And" or "But" is fine.

## Punctuation

- Em dash: weak evidence. Many good writers love it. Cut it where it only sets up a punchline.
- Curly quotes prove nothing; editors insert them.
- Sentence case for headings, unless the house style says otherwise.

## Non-native authors

Seven detectors flagged 61% of TOEFL essays by non-native writers as AI, on average (Liang et al. 2023). Simple, regular English is not a sign of a machine. When editing such a text, keep the author's level: do not raise it to magazine prose they would never write.

## Examples (invented)

**Before:** The festival stands as a testament to the town's vibrant heritage, showcasing local artists and fostering community engagement.
**After, with facts from the author:** Forty local artists showed work at this year's festival.
**After, without:** Local artists show their work at the festival. *And ask how many, and since when.*

**Before:** It's not just a tool, it's a new way of thinking about collaboration.
**After, if that is what the tool does:** Two people can edit the same drawing at once.

**Before:** Moreover, the study's findings underscore the importance of sleep, highlighting its crucial role in memory.
**After:** In the study, people who slept remembered more. *Add the effect size from the paper.*

## Leave alone

- "Robust", "significant", "landscape" as technical terms.
- Methods sections in passive voice.
- "Not X but Y" that corrects a real misconception.
