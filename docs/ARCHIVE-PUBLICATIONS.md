# Archives — publications Mechacut

Liens publics des publications de la maison, conservés pour référence.

## Publication X (thread) — « confiscate the calculator »

- **URL** : https://x.com/Davincc/status/2127414582369026338
- **Auteur** : @Davincc
- **Date de publication** : 2026-11-30 14:48 UTC
- **Sujet** : le benchmark cost-per-result (6 modèles, 40 tâches, bare vs tooled).
- **Metriques relevées à l'archivage** : likes 0 · reposts 0 · replies 0.

### Texte intégral (archivé tel quel)

> We pay an engineer $100,000 a month and confiscate the calculator while asking to run payroll in the head — then we measure why he/she errs.
> He/She is not a bad engineer, but an engineer deprived of the one thing she is hired for: a fast, exact instrument.
> That is what we do to large language models every time we let them answer raw....
> The waste is real and measurable!
>
> We took six of the most capable models on the market and put them in front of forty tasks whose correct answer is fixed by a public source — a law, a checksum algorithm, an ISO norm. The "2026-11-27 + net 30" invoice whose due date must cite §193 BGB, not §187. The Verhoeff check number. The ISO week that does not exist.
>
> We ran every task twice. Bare, then tooled. Same model. Same seed. Same harness. The only thing that changed was whether the model had a calculator.
>
> The mechanism is instrumentation, not intelligence.
> Ask a bare model the same question five times. It nails it once or twice. Ask it tooled, and it gets it every time.
>
> This is the signature of the missing thing: "The model knows the rule — it cites it from memory — but it cannot apply it reliably". Its pass-rate collapses from "sometimes right" to "rarely right, consistently" the moment we demand consistency.
>
> A calculator gives the same answer every time. A model doing arithmetic in its head gives a different answer each time, and one of them is wrong.
> Is that less intelligent? No. It is a bank teller asked to work without paper, without a pen, without her calculator, without a computer — and told to do the job of a modern banker. A surgeon handed a kitchen knife instead of her fine forceps: the skill is intact, the precision is gone. A car on bare rims: it moves, and it grinds with friction everywhere.
>
> The competence was always there. The instrumentation was not.
>
> And when they are wrong, they are confidently wrong.
> The most expensive failure is not a wrong answer. It is a wrong answer delivered with a straight face — the model that invents an answer instead of saying "this IBAN is invalid."
>
> Every one of the six models did exactly that, in the raw state, on the refusal tasks. Mistral 169 times, Qwen 168, Claude 90.
> This is a prison without guards: the model has no gate that says stop. Wire it to a deterministic tool, and the tool simply refuses by name. The hallucination disappears — not because the model got smarter, but because something outside it finally said no.
>
> The theory, told honestly: The operational deficit of a large language model is not a deficit of knowledge. It is the absence of a reliable deterministic substrate. And the fix is not to make the network deterministic — it never will be, by construction. The fix is to hand it a tool that is, and move the computation that must be exact to the outside.
>
> At that moment, competence crosses from "usually right" to "right, every time."
>
> That is what this benchmark measures. Nothing more, nothing less — and precisely because we keep the claim small, it is the one that stands.
> Full methodology, external oracles, paired statistics, and reproducibility hashes in the accompanying report. A cost-per-result study by Mechacut, frozen 2026-11-29.

### Liens référencés dans le fil

- Github Benchmark : https://github.com/Davincc77/mechacut-bench
- Mechacut suite : https://mechacut.studio
- Moovicut local free storyboard planner : (moovicut.studio)
