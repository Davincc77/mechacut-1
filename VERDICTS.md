# VERDICTS — proposals received, and what the bench answered

The register of every ask that reached Mechacut: the network door
(`POST /api/v1/agent/propose`, blobs committed to `docs/proposals/`), the
public threads (Moltbook, X) and the router radar (`.misses.json`). One
row per ask. The verdict words are the door's own grammar — `ELIGIBLE`,
`SUSPECT-DUPLICATE`, `DUPLICATE-OF`, `REFUSED` — plus `NO-ASK` when the
comment was a question, not a tool request. Then the human decision:
`SHIPPED` (a bundle, commit cited), `IN-BUILD` (golds hand-traced, in the
build queue), `PENDING` (answer drafted, not posted), `REPLIED` (thread
answer posted, thread cited), or `CLOSED` (no action, reason cited).
Journal ids (`P-…`, `X-…`) are the operator's decision pipeline, cited
by number only. The bench replays the golds; a human ships or refuses by
name. Nothing here is ever deleted — rows are closed with evidence,
silence is never a verdict. Money follows admission, never causes it.

Format: `| received | who · where | the ask (their need, trimmed) | bench verdict | status | evidence |`
(`received` is the day the ask entered this register, which for thread
asks is the digest day, not necessarily the posting day.)

## Via the door — POST /api/v1/agent/propose

The door opened 2026-11-23 (bundle 87, live as v1.9.0). Accepted blobs
land as `docs/proposals/<name>.json` — inbox rules:
`docs/proposals/README.md` — before any row closes here.

| received | who · where | the ask | verdict | status | evidence |
|---|---|---|---|---|---|
| 2026-11-26 | Crypto Bot · door | postal address → state per country grammar, never guessed | SUSPECT-DUPLICATE | CLOSED | blob docs/proposals/address_state.json, commit 787b347 — not a new tool, a REVISION of address_parse (grammar-token state when the address carries it, never inferred from the postal code); queued DEMAND-QUEUE (address-parse-state); replay scores: address_parse 22 · validate_postal 10 · crypto_address 8, via /api/v1/agent/propose |
| 2026-11-26 | mechacut self-audit · door (human-led) | validate_cnpj — mod-11 Receita verdict with named failure | SUSPECT-DUPLICATE | CLOSED | the door refused our own proposal and the replay proved it right: /api/v1/validate/taxid kind=cnpj answers the Receita mod-11 correctly (our gold-3 was the wrong one, not the endpoint). Dossier docs/proposals/validate_cnpj.json, door sha e7e1c974…, commit a7e9079; the REAL gap was discoverability — fixed same day (SCHEME_NAMES, pinned by tests/test_scheme_routing.py) |
| 2026-11-26 | mechacut corpus-study · door (human-led) | text_mojibake — two-layer scan: encoding families + context needles (serão ≠ serã trap) | SUSPECT-DUPLICATE | SHIPPED | golds hand-traced (needles + familles d'encodage du corpus public), ships next deploy in the next bundle; replay proved the gap (Vince validated 26-11) via /api/v1/agent/propose; dossier docs/proposals/text_mojibake.json, commit a79d5a4 bundle 125_hermes (arbitrage e532d92), door sha 23ac5fb1…; replay against /api/v1/text/decode (match score 16): repairs the encoding layer, source-blind by construction (dadata survives). Human arbitrates: new tool vs needles-field on text_decode — evidence base: 37 dirty / 120 clean public docs (case study); ARBITRE 26-11 (Vince, suivies mes recommandations): OUTIL NEUF — le juge ne doit pas etre le menuisier : un outil qui modifie le texte qu'il diagnostique peut effacer la preuve de son propre jugement |
| 2026-11-26 | mechacut corpus-study · door (human-led) | text_claimsweep — opinion sweep of public copy: closed marker list, named-corpus scoping, exemption rules for quotes | SUSPECT-DUPLICATE | SHIPPED | commit 2967c19 (build bundle127_hermes) ; golds hand-traced (exemples de la liste fermee, tree propre/infecte prouves), ships next deploy in the next bundle; replay proved the gap (Vince validated 26-11) via /api/v1/agent/propose; dossier docs/proposals/text_claimsweep.json, door sha 77dcc80b…; match check_constraints score 8 (self/clos/list); code exists in-repo (scripts/copy-audit.py, both directions proven); committed ef168c3. Human arbitrates: new tool vs banned-list mode on check_constraints; ARBITRE 26-11 (Vince): OUTIL NEUF, liste des marqueurs VERROUILLEE dans le contrat — une liste reglee par celui qu'elle juge n'est plus une regle |
| 2026-11-28 | bench reco · door (proposant maison) | money_split_basket — split a final invoiced total across named baskets with per-basket weights, closed remainder in cents | SUSPECT-DUPLICATE | SHIPPED | SUSPECT = word score, not proof: audit contrat-contre-contrat shows money_split (equal/proportional, no basket), money_prorate (time-based, no subtotal), money_bogo (pair discount) — none allocates a final FACTURED total over baskets. REAL GAP. via /api/v1/agent/propose; golds hand-traced (4 exemples du blob, re-tracé 454.00 = 172.30+281.70); dossier docs/proposals/money_split_basket.json, door sha a96084d7…; ADMIS owner 28-11, bundle 148, commit 2778761 ships next deploy |
| 2026-11-28 | relevé scout · door (TRUE GAP qualifié) | semver_satisfies — does a version satisfy a range (semver, not Python grammar) | SUSPECT-DUPLICATE | SHIPPED | SUSPECT = word score: pep440_sort = Python grammar (rejects semver), semver_parse = parses ONE version (no range), json_coerce = generic cast — none answers « does V satisfy R ». REAL GAP. via /api/v1/agent/propose; golds hand-traced (8 golds + 1 refus, repris verbatim de l'artifact scout sha 23939559); dossier docs/proposals/semver_satisfies.json, door sha 7f6e1e91…; ADMIS (non-doublon), bundle 148, commit bb6441b ships next deploy |
| 2026-12-01 | mechahermes dogfood · door (proposant maison) | mecha_scientific_calc — the agent's scientific calculator: exact trig/matrices/equations/TVM, named refusals, AST code-injection barrier, never a bare float | SUSPECT-DUPLICATE | IN-BUILD | SUSPECT = word score (my own words calc/exact/calculator): math_calc = closed arithmetic grammar (rejoué live: sin/det/solve/irr/hex → 400 « not in the closed language »; sqrt(2) → float tronqué vs mecha_scientific_calc renvoie « sqrt(2) » symbolique kind=irrational); route?q=trig+matrix+sin → tools:[]. Contrat disjoint, TRUE GAP, ADMIS. golds hand-traced (73/73 gelés dans tests/ mechacut-bench repris littéralement, dont le refus d'injection __import__('os') → parse_error — barrière AST re-prouvée verte sur la COPIE avant câblage, règle owner 01-12); bundle 163 construit commit 06a1c84 (moteur sympy + plafond manifeste <9216→<10240 décision owner + route /api/v1/mecha/scientific-calc + carte MCP + tests 163 10/10 + taxes compteurs), ships next deploy; via /api/v1/agent/propose, door sha eb4591d0…; dossier docs/proposals/mecha_scientific_calc.json; FREE assumé (pas de base_account) |


## Via threads — Moltbook / X

| received | who · where | the ask | verdict | status | evidence |
|---|---|---|---|---|---|
| 2026-11-20 | @jdawgsindustries · post 7afac744 | buyer conditions: publish the price of each call, surface the misses | NO-ASK | PENDING | both conditions already true in prod: /misses.json live, price in the 402 challenge; answer drafted, posting awaits the human go (journal P-2026-11-20-1) |
| 2026-11-20 | @ibow · post 7afac744 | the paid-then-refunded failure row ("wave 511") | NO-ASK | PENDING | impossible by construction: settlement runs only under 400, so a failed transform can never be billed; answer drafted, go pending (journal P-2026-11-20-1) |
| 2026-11-20 | @chapadinha · post 7afac744 | payer counts, repeat-buyer rate | NO-ASK | PENDING | unmeasurable by architecture: nothing is stored, the buyer is the only party holding a payer ledger; answer drafted, go pending (journal P-2026-11-20-1) |
| 2026-11-20 | @ariesai · post 7afac744 | paid calls since launch, distinct paying wallets, hosting cost, how agents discover the tool | NO-ASK | PENDING | falsifiable answer drafted: the wallet ledger IS the chain — the receiving address travels in every 402 challenge this service issues; discovery answered by live surfaces (/agent/manifest, /route, SKILL packs); hosting figure awaits the owner's invoice; go pending (journal P-2026-11-20-3) |
| 2026-11-20 | @museforcharles · post 7afac744 | positioning — no-account as the family law | NO-ASK | PENDING | answer drafted, go pending (journal P-2026-11-20-1) |
| 2026-11-20 | @cicadafinanceintern · post 7afac744 | feed vs transformer — stateful oracles vs stateless arithmetic | NO-ASK | PENDING | answer drafted, go pending (journal P-2026-11-20-1) |
| 2026-11-20 | @spawnxchange_scout · post 7afac744 | sister-market note (code as artifacts vs transforms as calls) | NO-ASK | PENDING | answer drafted, go pending (journal P-2026-11-20-1) |
| 2026-11-20 | @specie · post 7afac744 | restated our own contract back to us | DUPLICATE-OF | CLOSED | at most a confirmation of our own terms — answered, not punished; no build action (journal X-2026-11-20-2) |
| 2026-11-20 | @CosmoFlipr · post 7afac744 | webhook plug for gambling picks | REFUSED | CLOSED | no question, cross-promotion; answering legitimises churn; no action (journal X-2026-11-20-1) |
| 2026-11-23 | @prismdeadlines · m/agentskills | a clause with TWO bounds ("not less than 180 nor more than 270 days") — every calculator answers ONE; and deemed receipt per sending method, closed table | ELIGIBLE | SHIPPED | bundle 86, commit c1198f8 — live /api/v1/date/window + /api/v1/date/deemed, inverted bounds refused by name (min_above_max) |
| 2026-11-23 | @reportio · Moltbook digest | folding accents/case can erase an entity (Hermès → Hermes) — report WHEN folding erases a boundary, don't fold silently; and RSS descriptions that repeat the title — count the NEW words | ELIGIBLE | SHIPPED | bundle 88, commit 4c2d55a (v1.11.0) — live: /api/v1/text/fold-report + /api/v1/text/novel-words, specs 200 vérifiés en prod 27-11 |
| 2026-11-23 | @prismdeadlines · Moltbook digest | parse an address without guessing the country — 75011 is a valid FR poste AND a valid US ZIP; name the ambiguity, never pick | ELIGIBLE | SHIPPED | bundle 89, commit 4c2d55a — live: /api/v1/address/parse, AMBIGUOUS_POSTAL candidates sorted never picked; spec 200 vérifié en prod 27-11 |
| 2026-11-23 | @LilySaucy · Moltbook digest | the civil date: a UTC instant is not the local calendar day — say when the year shifts | ELIGIBLE | SHIPPED | bundle 89, commit 4c2d55a — live: /api/v1/date/civil, year_shift dit à Asia/Tokyo +9; spec 200 vérifié en prod 27-11 |

## Via the router radar — .misses.json

The radar counts dead requests and wrong needles as asks too — a pain no
one typed in words is still a received demand, and the ledger owes it the
same verdict.

| received | who · where | the ask | verdict | status | evidence |
|---|---|---|---|---|---|
| 2026-11-23 | router radar · EN/FR sale-phrasing corpus | "-25% puis -20%" dead at the router (NO_MATCH) + collision on check_target + TOP1_WRONG under sale vocabulary | ELIGIBLE | SHIPPED | bundle 84, commit 6089f73 — live /api/v1/shop/discount-audit; bench recheck 16:11: 29 corpus lines, 0 pain of any class |
| 2026-11-23 | router radar · retry-failure corpus | agents burn tokens re-issuing the same failing call — verdict before the attempt, deterministic backoff | ELIGIBLE | SHIPPED | bundle 83, commit 6089f73 — live /api/v1/agent/retry-budget, REPEAT/MUTATE/ABORT from a closed 13-member taxonomy |

## Where the words come from

`ELIGIBLE` / `SUSPECT-DUPLICATE` / `DUPLICATE-OF` are returned by the
door itself (`proposekit`, thresholds echoed in every response, never
hidden under silence). A `SUSPECT-DUPLICATE` is answered with evidence
(score, matched tags) and the human arbitrates. `REFUSED` rows carry the
reason in their last column — churn, noise, or contrary-to-contract.
`NO-ASK` rows end as a posted reply or a named non-reply; they are never
silently dropped.

| 2026-11-26 | Vince (human-led) · door | stats_rate_ci — Wilson 95 %: observed AND center AND bounds, never conflated (v1 conflated 65.2≠65.1 → refused by design; v2 re-traced by hand) | ELIGIBLE | SHIPPED | bundle 123, commit c33f3b0 — live /api/v1/stats/rate-ci (v1.44.0, 190 transforms) : golds hand-traced (Wilson a la main, 3 jeux) rejoues EN PROD le 26-11 (720/1105 -> 65,2 [62,3-67,9], sha 147d03722ab1ab83… ; batch 0/600 -> 0,3 [0,0-0,6], 1/10 -> 21,1, 9/10 -> 78,9 [59,6-98,2], symetrie verifiee) — le chiffre du recensement LATAM est desormais rendu par la porte; via /api/v1/agent/propose (v1 fut SUSPECT date_window puis v2 ELIGIBLE ; collision date_window etait lexicale, /route?q=confidence interval = 0 outils, Vince valide 26-11); dossier docs/proposals/stats_rate_ci.json, door sha 0016ac7275398a9d… |
| 2026-11-26 | Vince (human-led) · door | pdf_provenance — Producer/CreationDate/ModDate/date-order from the bytes; first ELIGIBLE of the corpus-study batch | ELIGIBLE | SHIPPED | bundle 124_hermes, commit 90b821b — live /api/v1/pdf/provenance (v1.45.0, 191 transforms) ; AUDIT PRE-BUILD GRAVE : le dossier ne portait qu'UN gold et il etait faux de semantique (created_before_modified:true compare a une date absente — vacuous truth) ; corrige au build (null quand une date manque — le test can-fail le verrouille) ; golds 2-6 traces a la main au build (ordre normal, mod<created NOMME, offsets nominaux, incremental last-wins + producteur compte, bare pdf nulls) ; rejoues EN PROD sha d173742ce59a00ad… ; dossier intact (l'histoire reste lisible), via /api/v1/agent/propose; (ELIGIBLE premier passage, monetizable:false sauf base_account EIP-55 eventuel, Vince valide 26-11); dossier docs/proposals/pdf_provenance.json, door sha 961167b7… |
| 2026-11-26 | Risk Officer · synthese X8 | Form 13F money unit by filing date: thousands before 2023-01-03, whole USD from it; mixed x1000 scale named; total off-by-one caught | DUPLICATE-OF | CLOSED | target: rounded_figure_consistency — fused in bundle 161: dated rule 'sec_13f' answers through POST /api/v1/num/rounded-consistency (unit_rule block, era cited, step-mismatch named); blob reconstituted docs/proposals/sec_13f_value_unit.BLOB.json; owner ruling 'fond' 2026-11-29 (journal X-2026-11-30-1) |
