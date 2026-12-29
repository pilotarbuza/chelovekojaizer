# Sources and evidence

## Levels

- **A**: measured in a study on this language
- **B**: measured on another language, or a neighbouring feature; transfer is a guess
- **C**: reported by editors, Wikipedia volunteers or practitioners
- **D**: our own observation or editorial tradition

A pattern with an A still proves nothing about a single text. The studies compare collections.

## Studies whose figures were checked while writing these rules

The figures were read through an automated page reader, not copied by hand from the PDF. Open the paper before citing it.

- Reinhart et al. (2025). *Do LLMs write like humans? Variation in grammatical and rhetorical styles.* PNAS 122(8). [arXiv:2410.16107](https://arxiv.org/abs/2410.16107). Participial clauses, nominalizations, passive, overused words.
- Juzek (2026). *AI-Associated Lexical Shifts Across 34 Languages.* [arXiv:2605.25358](https://arxiv.org/abs/2605.25358). Preprint. Verbs meaning "emphasize" are overused in 24 of 34 languages. Marker words also grew in news text in 26 of 34, so people may be picking them up.
- Russell, Karpinska, Iyyer (2025). *People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text.* ACL 2025. [Paper](https://aclanthology.org/2025.acl-long.267.pdf). A vote of five experienced readers misjudged 1 of 300 articles; inexperienced readers were close to chance.
- Chakrabarty, Laban, Wu (2025). *Can AI writing be salvaged?* CHI 2025. [arXiv:2409.14509](https://arxiv.org/abs/2409.14509). Seven types of problems professional writers fix.
- Korkmaz, Alkan, Koçak (2026). Detection of generated Turkish text. *Electronics* 15(21), 5108. [Paper](https://www.mdpi.com/2079-9292/15/21/5108). Turkish punctuation, type-token ratio, false alarms on Wikipedia.
- Kobak et al. (2025). *Delving into LLM-assisted writing in biomedical publications through excess vocabulary.* Science Advances. [arXiv:2406.07016](https://arxiv.org/abs/2406.07016)
- Sun et al. (2025). *Idiosyncrasies in Large Language Models.* ICML 2025. [arXiv:2502.12150](https://arxiv.org/abs/2502.12150). Model fingerprints largely survive paraphrase and translation, which is why synonym swapping is pointless.

## Used through a literature survey, not rechecked

- Juzek, Ward (2025). *Why Does ChatGPT "Delve" So Much?* COLING 2025. [arXiv:2412.11385](https://arxiv.org/abs/2412.11385)
- Padmakumar, He (2024). *Does Writing with Language Models Reduce Content Diversity?* ICLR 2024
- Liang et al. (2023). *GPT detectors are biased against non-native English writers.* Patterns 4(7). [PubMed](https://pubmed.ncbi.nlm.nih.gov/37521038/)
- Shamardina et al. (2025). *CoAT: Corpus of artificial texts.* Natural Language Processing 31(1). [Data](https://huggingface.co/datasets/RussianNLP/coat)
- «Лексико-синтаксические и дискурсивные особенности ИИ-генерации в научных текстах», «Мир науки, культуры, образования» № 4 (119), 2026. [КиберЛенинка](https://cyberleninka.ru/article/n/leksiko-sintaksicheskie-i-diskursivnye-osobennosti-ii-generatsii-v-nauchnyh-tekstah). 15 human and 45 generated abstracts.

## Editors' guides

- [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) and its Russian counterpart, «Википедия:Признаки сгенерированности текста»
- [blader/humanizer](https://github.com/blader/humanizer), MIT: consulted for coverage of patterns
- К. Чуковский, «Живой как жизнь»; Н. Галь, «Слово живое и мёртвое»; М. Ильяхов, Л. Сарычева, «Пиши, сокращай»
- [TDK Yazım Kuralları](https://www.tdk.gov.tr/)

## Our own false-alarm check

We ran the patterns over human-written text from Universal Dependencies treebanks. This shows how often people trip them, and nothing about how well they catch AI.

| Corpus | Words | Markers per 1,000 words |
|---|---|---|
| Russian, SynTagRus test | 115,406 | 2.7 |
| Turkish, BOUN train | 73,493 | 1.2 |
| English, GUM test | 22,928 | 0.5 |

Lists of exactly three short items ("triads") came to 1.2 per 1,000 words in the Russian corpus, 0.8 in the Turkish and 0.3 in the English one.

## Known gaps

- No published threshold separates human from generated text for any metric in `check.py`. That is why the script prints none.
- Turkish grammar of generated text is unmeasured as far as we could find.
- YandexGPT, GigaChat and Turkish models have hardly been described stylistically.
- Theses in YÖK Tez and most of eLibrary were not searched.
