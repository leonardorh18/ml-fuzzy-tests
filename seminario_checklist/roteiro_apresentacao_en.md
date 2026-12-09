# CheckList Seminar — Presentation Script

> **AI-generated content (Claude).** Based on Ribeiro et al. (2020), *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*, ACL 2020. Review before presenting.

This is what to *say* on each of the 13 slides, written the way you would explain it to the class. Lines in *[brackets]* are stage directions — don't read them aloud. Total time: about 13–15 minutes.

| Part | Slides | Time |
| --- | --- | --- |
| Opening | 1 | 30 s |
| Part 1 — Motivation, contributions, related work | 2 · 3 · 4 | ~4 min |
| Part 2 — Key concepts | 5 · 6 · 7 | ~3 min |
| Part 3 — Methodology | 8 · 9 | ~2–3 min |
| Part 4 — Results, applications, conclusion | 10 · 11 · 12 | ~4 min |
| Closing | 13 | 15 s |

---

## Slide 1 — Cover

Good morning, everyone. Today we're going to talk about a paper called *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*. It was written by Ribeiro, Wu, Guestrin and Singh, and it was published at ACL 2020, one of the main conferences in natural language processing.

Let me start with a simple question. *[pause]* If a language model gets more than 90% on a benchmark, does that mean it really understands language? This paper shows that, very often, the answer is no. And it proposes a practical way to find out what a model can and can't do.

We split the talk into four parts: why the paper matters, the key ideas you need to follow it, how the method works, and what the authors found.

---

## Slide 2 — The problem: accuracy hides failures

So, let's start with the problem.

Today, when someone builds a language model, the usual way to check if it's good is to measure its **accuracy** on a test set. You get one number, like 92%, and if that number is high, we say the model works.

The authors argue that this is not enough, for three reasons. *[point to each card]*

First, **biased test sets**. The test set usually comes from the same data as the training set, so it has the same biases. A model can do great on the test set and still fail in the real world.

Second, **one number**. A single score tells you *how often* the model is right, but not *where* it fails, and not how to fix it.

And third, **narrow alternatives**. Other kinds of evaluation already existed — for robustness, for fairness — but each one looked at just one task or one skill.

Here's an example from the paper that I really like. *[point to the bottom line]* BERT gets 92.7% on a sentiment benchmark. That looks excellent. But give it a sentence like *"I thought the plane would be awful, but it wasn't"* — which is a positive sentence, because the plane was *not* awful — and it gets it wrong 85% of the time.

So a great score can hide very basic mistakes. And that's the motivation for this paper.

---

## Slide 3 — What the paper contributes

So what do the authors propose? Basically, three things. *[count on your fingers]*

The first one is **a method**. The idea is to test language models the same way we test software: instead of one overall score, you check **one skill at a time**. Does the model understand negation? Does it handle names correctly? Does it get the order of events right?

The second one is **a free tool**, also called CheckList. Writing thousands of tests by hand would take forever, so the tool generates them automatically. And it's open source, so anyone can use it.

And the third one is **evidence that it works**. With this method, the authors found serious bugs in research models like BERT, and also in commercial products from Microsoft, Google and Amazon. And when they gave the tool to other people, those people found about **three times as many bugs** as people who didn't use it.

So, in one sentence: a method, a tool, and evidence that it works.

---

## Slide 4 — Before CheckList: one piece at a time

Now, of course, people were already testing language models before this paper. So how is CheckList different?

The way I'd put it is: before CheckList, each approach covered **only one piece** of the problem. *[go through the cards]*

**Accuracy** on benchmarks — for example, the SQuAD leaderboard from Rajpurkar and colleagues — gives you only one number.

**Robustness and fairness tests** look at one skill or one task at a time. For example, Belinkov and Bisk showed that adding noise and typos can break translation models, and Prabhakaran and colleagues swapped people's names in sentences to detect bias. Useful, but each one is a separate study.

**Challenge sets**, like the stress tests by Naik and colleagues, are collections of difficult sentences — but they're small and made by hand.

And **knowledge tests** — in the paper they're called *probes* — check what a model has learned internally. Tenney and colleagues showed that BERT "knows" how to recognize names, with 96.7% accuracy. But knowing something inside doesn't mean the model actually *uses* it. And the CheckList paper shows exactly that: BERT, when it's used on a real task, still fails simple tests with names.

So CheckList brings all of these ideas together in one method, using ideas from software testing.

Now, to see how it works, we need a few concepts. *[hand over to Part 2]*

---

## Slide 5 — From accuracy to behavioral testing

Thanks. I'll explain the key concepts we need to understand the paper, starting with two of them.

The first is **held-out accuracy**. That's just the percentage of correct answers on examples the model never saw during training. It's the standard way to evaluate models — but, as we saw, it squeezes everything into one number.

The second is **behavioral testing**, also called black-box testing. This comes from software engineering. The idea is: you don't look inside the system at all. You give it an input, you check the output, and each test checks one specific behavior.

The easiest way to picture the difference is a school report card. *[point to the bottom line]* Accuracy is like a student's final average. Behavioral testing is the grade *for each subject*. A student can have a great average and still be failing math completely — and you only see that if you look at each subject separately. That's exactly what happens with these models.

---

## Slide 6 — Capabilities, perturbations, metamorphic tests

Three more words that appear all over the paper.

A **capability** is just a skill the task needs. For example, negation: the model has to understand that "not poor" is not a negative thing.

A **perturbation** is a small, controlled change to the input. For example, replacing "Chicago" with "Dallas" in a sentence.

And a **metamorphic test** is a test that compares outputs with each other, instead of checking them against an answer key. Think about it like this: if I only change the name of the city, the sentiment of the sentence shouldn't change. I don't even need to know what the correct sentiment is — I just check that the answer stayed the same.

This last idea is really important, because it means we can test a model on real data that doesn't have any labels.

---

## Slide 7 — The tasks and models

Finally, the tasks and models the authors used.

There are three tasks. *[point to the table]* **Sentiment analysis**: is a text positive, negative or neutral? **Quora Question Pairs**: do two questions ask the same thing? And **reading comprehension**: answer a question using a paragraph, with the SQuAD dataset.

The models are mainly **BERT and RoBERTa**. These are big language models that were trained on huge amounts of text, and then adjusted — fine-tuned — for each task.

One last term: a **masked language model**. That's a model that guesses a hidden word. If you give it "I really [mask] the flight", it might suggest "enjoyed" or "hated". CheckList uses this to help people write tests faster.

Okay, with these concepts in mind, let's see how the method actually works. *[hand over to Part 3]*

---

## Slide 8 — A matrix of capabilities × test types

Thanks. So, the heart of CheckList is this **matrix**.

*[point to the rows]* The rows are capabilities — like vocabulary, named entities, negation. *[point to the columns]* The columns are the types of test, which I'll explain on the next slide. And each cell shows a **failure rate**: the percentage of test cases the model got wrong.

These numbers come from a real commercial sentiment model tested in the paper. Look at negation. *[point to 76.4%]* The model fails 76.4% of a very simple negation test. That's the kind of thing a single accuracy number would never show you.

And remember, this is all black-box. We don't need access to the model's code or its training data — which is why the authors could test paid commercial APIs.

---

## Slide 9 — Three test types

These are the three columns of the matrix, and they're the core of the method.

**MFT** stands for Minimum Functionality Test. It's like a unit test in software: simple examples where we know the right answer. For example, "I didn't love the flight" should obviously be negative.

**INV** is an Invariance test. You make a change that *shouldn't* matter, and check that the answer stays the same. If I replace "Cuba" with "Canada" in a tweet, the sentiment shouldn't change.

**DIR** is a Directional Expectation test. You make a change with a *known* effect, and check that the answer moves in the right direction. If I add "You are lame" to the end of a tweet, the sentiment can't suddenly become *more* positive.

*[point to the bottom line]* The key point: **INV and DIR don't need labels**. They just compare the model's answer before and after the change.

And to create thousands of these tests, CheckList uses **templates**. For example, "I {negation} {positive verb} the {thing}" — and every combination of words becomes a test case.

The authors used all of this to test three tasks, with the commercial APIs of Microsoft, Google and Amazon, plus BERT and RoBERTa. They also ran a study with 18 people, comparing people who used CheckList with people who didn't.

So — what did they find? *[hand over to Part 4]*

---

## Slide 10 — Primary results

Thanks. There are two main results, one on each side of the slide.

*[left side]* On the left, **the models**. Models that were considered "solved" on benchmarks fail very basic things.

When the negation comes at the end of the sentence — "I thought the plane would be awful, but it wasn't" — the models from Microsoft and Amazon get it wrong **100% of the time**.

In reading comprehension, if the text says "He is a journalist, and she is an adviser", and you ask "Who is the journalist?", the model gets it wrong **every single time**.

On the Quora task, where BERT is actually better than humans on the benchmark, it confuses "before" and "after" **98%** of the time.

And here's one that's a bit worrying: if the text says "John is not a doctor, Mary is", and you ask "Who is a doctor?", the model answers "John" **89%** of the time. But if you swap the names, it only makes that mistake 3% of the time. So that's a clear gender bias.

Something surprising: the research models actually did better than the commercial ones on most tests. And the authors believe the models are using **shortcuts** instead of really understanding the text.

*[right side]* On the right, **the users**. Compared with people who had no help, people with the full CheckList tool created **twice as many tests**, and found about **three times as many serious bugs**. And Microsoft's own team found new bugs in a model they had already tested a lot.

One small caveat: each group in that study had only six people, so it's a strong sign, but not a statistical proof.

---

## Slide 11 — Main applications of CheckList

So where can CheckList be used in practice? The paper points to four main uses. *[go through the cards]*

First, **choosing a model**. Instead of comparing models by one score, you can compare them skill by skill — like the authors did with research and commercial models.

Second, the **development cycle**. Every time you release a new version of a model, you can run the same tests again, like regression tests in software. Microsoft's team said they would do exactly that.

Third, **benchmarks and pipelines**. These tests can be added to existing benchmarks and evaluation pipelines.

And fourth, **shared test suites**. Teams can build tests together and reuse them, because many tests work across different tasks.

And all of this works with any model — even a paid API — because you only need inputs and outputs. No access to the data or the model's weights.

---

## Slide 12 — Conclusion

To wrap up. *[pause]*

The main message of the paper is that **accuracy is useful, but not enough**.

The takeaways: CheckList works for any task and any model, it finds bugs even in commercial products, and it's easy to learn.

It also has limitations, and the authors are honest about them. It only tests behavior, so it won't catch things like labelling errors or security problems. **Passing a test doesn't prove the model is correct** — for example, the commercial models passed a simple fairness test, but that doesn't prove they're fair. And, in our opinion, the user study was quite small.

If you remember just one thing from this presentation, let it be this: *[point to the bottom line]* CheckList changes the question from **"How accurate is the model?"** to **"What can the model actually do?"**

Thank you very much. We're happy to take any questions.

---

## Slide 13 — References

*[Only if someone asks, or leave this slide on screen during questions.]*

These are our references: the CheckList paper itself, and the works it builds on that we mentioned during the talk — Beizer for black-box testing, Segura and colleagues for metamorphic testing, Rajpurkar and colleagues for the SQuAD benchmark, Belinkov and Bisk for robustness, Prabhakaran and colleagues for bias tests, Naik and colleagues for challenge sets, and Tenney and colleagues for knowledge tests. The CheckList tool is open source on GitHub.

---

## If someone asks…

| Question | What to answer |
| --- | --- |
| *What is black-box testing?* | "We only look at inputs and outputs, never inside the model. That's why we can test paid APIs." |
| *How can you test without labels?* | "INV and DIR compare the model's answer with its own answer before the change, not with an answer key." |
| *Where does the 85% come from?* | "It's BERT's failure rate on the 'negation at the end' test, in Table 1 of the paper." |
| *Why were research models better than commercial ones?* | "The authors call it a surprise and don't give a definitive explanation." |
| *Does passing a test prove a model is fair?* | "No. The authors say that not finding a failure doesn't prove the model is correct." |
| *Does CheckList replace other evaluations?* | "No, it complements them and puts them together in one framework." |
| *What are "knowledge tests"?* | "In the paper they're called probes: small classifiers that read the model's internal representations." |
