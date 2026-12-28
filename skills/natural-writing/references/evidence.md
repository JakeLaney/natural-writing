# Evidence

What the skill's advice rests on, checked December 2026. "Preprint" means not yet peer reviewed.

| Advice | Evidence | Limits |
|---|---|---|
| Don't loop on revisions, and don't trust a model's verdict that they helped | [SlopBench](https://arxiv.org/abs/2612.40127): 50 essays by Claude Opus 4.8, revised 16 times. Claude judges chose the final version over the first draft in 98–100% of comparisons, GPT judges in 69–86%, people in 8%. People chose even the first revision only 27% of the time. | Preprint. Conceptual essays only. |
| Telling a model to keep the voice isn't enough | [Voice Under Revision](https://arxiv.org/abs/2604.22142): 300 personal narratives rewritten by GPT-5.4, Claude Sonnet 4.6 and Gemini 3.1 Pro. All three moved 13 of 13 style markers the same way. A voice-preserving prompt shrank the shift by 32%. | Preprint. Measures style, not reader preference. |
| Start from the author, since editing afterwards doesn't fully restore voice | [Can You Make It Sound Like You?](https://arxiv.org/abs/2604.24444): 81 people edited AI drafts of personal texts. The results moved toward their own style and still measured closer to the AI's. | Preprint. The writers themselves felt the edited text represented them. |
| A few voice samples help, and training helps far more | [Readers Prefer Outputs of AI Trained on Copyrighted Books](https://arxiv.org/abs/2510.13939): with prompting and examples, expert readers' odds of preferring the AI on quality were 0.13. After training on the author's complete works they were 1.87. General readers liked the AI in both cases. | Literary excerpts up to 450 words. |
| Several parallel drafts, then choose | [AI-Slop to AI-Polish](https://arxiv.org/abs/2504.07532): nine professional writers ranked the best of 20 parallel edits first (average rank 1.58), ahead of a random edit (2.09) and the original (2.26). | Used an editor and a judge trained on expert edits. General chat models judged writing near chance, which is why this skill asks the author to choose. |
| Base models for phrasing | [Measuring, Localizing, and Reducing the AI-Like Writing Style](https://aclanthology.org/2026.emnlp-main.708.pdf): post-trained models' text is further from human text than their base models' text. | Measures similarity and detection, not reader preference. |

**Where this is judgment, not evidence.** No study found here shows that adding a second vendor's draft improves
writing for human readers. The skill offers it because independent drafts give the author a real choice. The list of
things to cut in step 5 is editorial experience, and the skill as a whole has not been tested on human readers. The drafting script has been tested for matching an
author's voice (`evals/` in the repository).
