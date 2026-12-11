# Grammar-Based Fuzzing of Chat Models — Presentation Script

> **AI-generated content (Claude).** All numbers come from `results_local/paper_stats.json`, the same as the paper. Review before presenting.

This is what to *say* on each of the 11 slides, written the way you would explain it to the class. Lines in *[brackets]* are stage directions — don't read them aloud. Total time: about 12–14 minutes.

| Block | Slides | Time |
| --- | --- | --- |
| Target, problem and research questions | 1 · 2 · 3 | ~3 min |
| Techniques, implementation and design | 4 · 5 · 6 | ~3–4 min |
| Results and a concrete failure | 7 · 8 · 9 · 10 | ~5 min |
| Conclusions and limitations | 11 | ~1–2 min |

---

## Slide 1 — Cover

Good morning, everyone. Our project is called *Grammar-Based Fuzzing and Differential Testing of Small Hugging Face Chat Models*.

In short, we built a fuzzer that automatically writes test questions for chatbots, sends the same questions to three different models, and checks who got them wrong.

The subtitle already gives away our main conclusion: *[point to the subtitle]* "what it finds, and where its oracles fail". Finding failures turned out to be easy. The hard part was deciding, automatically, whether an answer is right or wrong.

---

## Slide 2 — Target software and problem

So, what are we testing? *[point to the bottom line]* Three small, open chat models from the Hugging Face Hub: Qwen 2.5 with half a billion parameters, SmolLM2 with 360 million, and TinyLlama with 1.1 billion. We ran all of them locally, on a normal CPU.

Today these models are used as software components, inside other applications. So they should be tested like software. But there are three problems. *[go through the cards]*

First, **they rarely crash**. Most fuzzers find bugs by making a program crash. A chatbot almost never crashes — it always answers *something*. So a crash oracle finds almost nothing.

Second, **the input is natural language**. There's no file format or parser that the fuzzer can explore, like in a compiler or a PDF reader.

And third, **there's no single right answer**. If I ask "tell me about Brazil", what is the correct reply? This is the classic *test-oracle problem*: how do you know if the output is correct?

One note: we also wrote a client for the hosted Hugging Face API, but we didn't use it in the experiments, because we didn't have an access token.

---

## Slide 3 — Research questions and motivation

Our main question is: is grammar fuzzing plus differential testing effective for chatbots — and what limits it? We broke that into four research questions. *[point to each card]*

**RQ1, effectiveness**: how many failures does it find, of what kinds, and at what cost?

**RQ2, oracles**: what do the differential oracle — comparing models — and the metamorphic oracle — comparing paraphrases — add, beyond simply knowing the right answer?

**RQ3, guidance**: does it help to guide the grammar towards parts it hasn't used yet, compared to choosing at random?

And **RQ4, oracle reliability**: how often are our automatic oracles themselves wrong?

*[point to the motivation line]* Why does this matter? The LLM fuzzers we found in the literature mostly look for jailbreaks — tricking the model into saying something forbidden. And metamorphic frameworks compare a model only with itself. Nobody had measured how often these oracles are actually right. That's the gap we tried to fill.

---

## Slide 4 — Techniques

We combined four classic testing ideas, and I'll show all four with one real example from our main run: the sum 2 plus 88. For each one, I'll say what we **expect** and what we actually **got**. *[go card by card, left to right]*

First, **grammar-based fuzzing**: a grammar writes the question. Here it wrote "What is 2 plus 88?". What do we expect as the answer? **90.** And we know that before asking anyone, because the fuzzer chose the numbers and the operation itself.

Second, **coverage guidance**: the fuzzer remembers which words it has already used, and prefers the ones it hasn't — "What is" instead of "How much is" again, "plus" instead of "+". It picks pieces of the sentence, not whole sentences. In our run, the first version said "How much is 2 + 88?", and the next one switched to "What is 2 plus 88?". The wording changes, but the expected answer doesn't: it's **still 90**.

Third, **differential testing**: we ask the same question to three models. What we expect: all three agree — ideally, all three say **90**. What we got: **30, 90 and 106**. They disagree, so someone is wrong — but the disagreement alone doesn't tell us who.

Fourth, **metamorphic testing**: same model, different wordings. What we expect: the **same answer every time**, because it's the same question. What we got from Qwen: **100, 30 and 200**. Three wordings, three different answers — and none of them is 90.

*[point to the dark bar]* And this is our addition: **ground truth**. We compare every answer with the expected one, **90**. So now we can give a verdict: SmolLM2 was right, and Qwen and TinyLlama were wrong.

*[optional, if there's time]* Each idea has a classic precedent — LangFuzz and The Fuzzing Book for grammars, Csmith and DeepXplore for differential testing, and CheckList for metamorphic testing. And all of this works because we only use tasks with a checkable answer: arithmetic, counting letters, reversing a string, JSON, and copying Unicode text exactly.

| Technique | What we expect | What we got |
| --- | --- | --- |
| Grammar-based fuzzing | A valid question with a known answer: 90 | "What is 2 plus 88?" |
| Coverage guidance | A new wording, same answer (90) | "How much is 2 + 88?" → "What is 2 plus 88?" |
| Differential testing | The 3 models agree (on 90) | 30 · 90 · 106 → disagreement |
| Metamorphic testing | Same answer in every wording | Qwen: 100 · 30 · 200 → inconsistent |
| Ground truth | Each answer equals 90 | Only SmolLM2 was right |

---

## Slide 5 — Implementation

This slide shows how one test goes through our tool, **chatfuzz**, using the same example: 2 plus 88. There are four steps. *[top row, left to right]*

Step one, the **skeleton**. A skeleton is the task and its values, before any words — just the data. The fuzzer draws them at random: the task is addition, the numbers are 2 and 88. Since we chose them, we already know the answer: **90**.

Step two, the **grammar**. A grammar is a set of templates with blanks — like "What is ___ plus ___?". Each blank has a few options. The grammar fills the blanks with the skeleton's values and turns it into a real sentence: "What is 2 plus 88?".

Step three, **paraphrases**. A paraphrase is another way of asking the same question. The grammar just picks other options for the blanks: "How much is 2 + 88?", or "Please work out 2 + 88.". The words change, but the answer must still be 90.

Step four, the **models**: each wording goes to all **three models**. Three questions times three models — that's **nine answers**. *[point to the grid]* And here they are, the real ones. Each row is a model, each column is one way of asking. Green means correct.

One detail: the models answer with sentences. TinyLlama said "The numeric result of 2 + 88 is 116." So we keep only the number: 116.

So in this one small example, only **2 of the 9** answers are correct — both from SmolLM2. And notice the SmolLM2 row: 90, 90, and then 288. Even the model that got it right changed its answer when we changed the wording.

*[footer, quickly]* And a few details: the same prompt always gives the same reply, errors are kept as results, and the tool itself has 19 unit tests.

---

## Slide 6 — Experimental design

We ran four experiments, all on a normal computer, with no GPU. *[go card by card, left to right]*

First, the **main campaign**: we asked the three models our questions. We started with 60 tasks — like "add 2 and 88". Each task was asked in up to three ways, so we got 170 questions. Three models answered each one: **510 answers**. This is where our main results come from — RQ1 and RQ2.

The next two are **ablations**. *[point to the dark bar]* An ablation means turning one part off to see if it matters. Here, the part we turned off is the **coverage guidance** — the fuzzer remembering which words it already used and preferring the rest. The value **b** is the chance that it follows this strategy at each choice. With **b = 0**, it never does: it picks at random and often repeats — in one test we ran, it said "Kindly" five times in eight questions and never said "Please". With **b = 0.8**, our default, it prefers an unused word 80% of the time and still picks freely the other 20%.

**Ablation 1** asks: does guided mode give more **variety of questions**? Here we don't ask any model. The fuzzer itself keeps a list of the grammar options it has used, so we just count: options used, out of 41. We generated 120 questions per run and repeated it with 30 different random seeds — a seed is just the starting point of the random draw — so the result doesn't depend on luck.

**Ablation 2** asks: does that also give more **variety of errors**? Now we do ask real models: 30 questions, in random and in guided mode, sent to Qwen and SmolLM2, three times. We count the errors, and the **kinds** of error — a kind is which model failed, on which task, with which question template. Both ablations answer RQ3.

And last, the **oracle validation**: we took 60 answers and checked by hand whether our automatic oracles judged them correctly. That's RQ4.

*[footer, quickly]* And everything is repeatable: the same question always gets the same answer.

---

## Slide 7 — RQ1: effectiveness

Now the results. *[point to the big number]* **64.5%** — almost two out of three replies failed. That's 271 failures out of 420 graded replies.

*[point to the table]* By model, SmolLM2 got 47% right, Qwen 40%, and TinyLlama only 19%. The difference between SmolLM2 and Qwen is not statistically significant, but both are clearly better than TinyLlama — which, funnily enough, is the biggest of the three.

Where do they fail? Look at **reverse**: reversing a string worked **once in 90 tries**. Big numbers are also a problem: when one operand had six digits, only 9% were correct, against 44% when both had fewer than four. And TinyLlama got **zero** in JSON — not because the JSON was wrong, but because it wraps the JSON in explanatory text.

Another interesting point: in 25 of 150 model–task pairs, the model got some paraphrases right and others wrong. So the answer depends on how you ask.

And the cost: 54 minutes of CPU, so roughly five failures per minute.

---

## Slide 8 — RQ2: oracles without ground truth

For RQ2, we asked: what if we *didn't* know the right answer? Since we do know it, we can measure how well the other two oracles would do on their own, over 360 replies.

*[left card]* The **differential** oracle catches almost everything: 98.8% recall. But its precision is 73.9% — about one in four alarms falls on a model that was actually right. When models disagree, it flags all of them, including the correct one.

*[middle card]* The **metamorphic** oracle is the opposite: more precise, 88%, but it finds less, 79.5%. It misses a model that is *consistently* wrong — if all paraphrases get the same wrong answer, there's nothing to compare.

*[dark card]* And here's the key result: in **58 of 111** disagreements, **no model was correct**. So you can't just take a majority vote to decide who's right. The classic blind spot of differential testing — all models giving the same wrong answer — happened only once.

That's why the title says: differential testing finds almost everything, and decides almost nothing.

---

## Slide 9 — RQ3 guidance and RQ4 oracle reliability

Two results on this slide.

*[left side, the chart]* **RQ3**. The blue line is guided expansion, the orange one is random. With the same budget of 120 prompts, the guided fuzzer covers the whole grammar in 27 of 30 seeds; the random one only in 4 of 30. So guidance does what it promises: it covers the grammar faster.

But — with real models, the number of failures barely changed: 30.3 against 30.0. And the variety of failures went up only a little, from 17 to 18.7 distinct signatures, with just three seeds. So covering more of the grammar did not mean finding more kinds of behaviour. One possible reason: the models fail mostly because of the task and the numbers — big sums, reversing text — and much less because of the words we use to ask. With three seeds, we see this as an indication, not a proof.

*[right card]* **RQ4**. Our automatic oracles agreed with manual judgment in **95%** of the 60 replies, with a kappa of 0.89, which is very high agreement.

The interesting part is *where* they disagreed. All three errors were the same: valid JSON wrapped in prose, which our strict JSON oracle rejects. If we use a more lenient oracle, TinyLlama's JSON score goes from **0% to 83%**. So one oracle decision completely changes a result.

One honest caveat: the manual judgment was done with AI help, and it still needs to be reviewed by our group.

---

## Slide 10 — A concrete failure

Here's a concrete example of a failure. *[point to the table]*

We asked Qwen the same question three times, in three wordings that our grammar generated: how many times does the letter "r" appear in "strawberry"? The right answer is 3.

First wording: **3**, correct. Second wording: **1**. Third wording: **10**.

Same task, same model, three different answers. Only the metamorphic oracle catches this — and it becomes a reproducible bug report: here are the prompts, same task, different answers.

*[bottom left]* It gets even more fragile: when counting the letter "t", just changing the final instruction — "give only the numeric result" versus "answer with only the number" — changed the answer from 1 to 2.

*[bottom right]* And a Unicode example: we asked it to copy three emojis exactly — a woman technologist, a rocket and the Brazilian flag. Qwen returned a *man* technologist and added an unrelated sentence in Chinese.

---

## Slide 11 — Conclusions and limitations

To wrap up. *[point to the title]* Our main conclusion is that **generating inputs was not the bottleneck — the oracles were**.

*[left column]* Conclusions: failures appeared in 64.5% of replies, in every model and every category. Knowing the expected answer turns differential and metamorphic signals into real verdicts. Paraphrases reveal answers that depend on wording. Coverage guidance covers the grammar, but not necessarily more behaviours. And results should be reported with both a content criterion and a format criterion, because that choice can change a number from 0 to 83%.

*[right column]* And the limitations: we only tested three small, local models, not the hosted API. We only check tasks with a computable answer. The main campaign used one seed, and Ablation 2 only three. The manual judgments were AI-assisted and still need review. And everything is in English, single-turn and based on templates.

As future work: test the hosted API with sampling, bigger models, multi-turn conversations, and an independent human evaluator.

Thank you very much. We're happy to take any questions.

---

## If someone asks…

| Question | What to answer |
| --- | --- |
| *Why such small models?* | "They run on a CPU without a GPU, which is what we had. And they're from three different families." |
| *Why greedy decoding?* | "So the answer is deterministic. Otherwise, a difference between paraphrases could just be randomness." |
| *What is a "canonical answer"?* | "The part of the reply the oracle compares: the last integer, the reversed string, or the JSON keys." |
| *Why is the number oracle "the last integer"?* | "Models often repeat the calculation before the result. It's a heuristic, and RQ4 measures how often it fails." |
| *Isn't 64.5% just because the models are small?* | "Partly, yes. That's why we say finding failures was easy; our focus is on how reliable the oracles are." |
| *Who judged the 60 replies?* | "The AI helped with the judgment, and it's declared in the paper. It still needs a human review." |
| *What does "guided" mean?* | "The fuzzer remembers which words it already used and prefers the others. b is the chance it does that at each choice: 0 means random, 0.8 means 80% of the time." |
| *Why b = 0.8?* | "It's our default: mostly prefer unused words, but keep some randomness. We didn't tune it — we only compared it with b = 0. Trying other values is future work." |
| *Who checks the coverage in Ablation 1?* | "Nobody reads the questions. The fuzzer keeps a list of the options it used, so coverage is just a count: options used divided by 41." |
| *What is a "kind of error" in Ablation 2?* | "The combination of model, task and question template. Ten wrong sums from Qwen with the same template count as one kind." |
| *Can I reproduce it?* | "Yes. REPRODUZIR.md has the steps, the model versions are pinned, and the reference replies are in the repository." |
