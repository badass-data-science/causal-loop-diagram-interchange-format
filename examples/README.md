# Example models

Made-up CLDIF 0.1 models, written for the expressiveness test in
[docs/expressiveness-review.md](../docs/expressiveness-review.md). Each
directory holds one model; its root file is `model.cldif.json`. None of
them describes a real organization (D29.4).

- **System archetypes**, as generic structures with our own labels:
  `limits-to-growth`, `shifting-the-burden`, `fixes-that-fail`,
  `drifting-goals`, `escalation`, `success-to-the-successful`,
  `tragedy-of-the-commons`, `growth-and-underinvestment`.
- **Practices around links:** `ambiguous-price` (a link not yet split,
  which gives the warning `link.opposing-mechanisms-unsplit`), `split-price`
  (the same belief, one link per mechanism), `moderated-effect` (a
  link that keeps its sign and names its moderator in `moderatedBy`),
  `contested-link`, `self-loop`.
- **Models in several files:** `workshop`, two workshop groups' diagrams
  joined through shared variables.
- **Extensions:** `multilingual-labels`.

`tests/test_examples.py` checks that every example is valid, gives only
the warnings it is meant to, and is in storage form. Try one with:

```
cldif validate examples/shifting-the-burden/model.cldif.json
```
