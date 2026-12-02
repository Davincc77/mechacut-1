# Mechacut — Stratégie d'adoption

**Principe directeur : distribution d'abord, pas plus de features.**

Le produit est déjà bon. L'adoption se gagne par **friction zéro** et **preuve
répétée**, pas par de nouvelles transforms. Chaque axe ci-dessous est un canal
de distribution, pas une fonctionnalité à construire.

---

## 1. Skills partout — le canal principal

**Objectif : un `curl`, zéro config, l'agent se branche.**

Publier le skill mechacut (`SKILL-MINI` + le skill Hermes) sur les cinq market /
managers d'agents :

- **Claude** (Anthropic) — le plus gros bassin d'agents de code aujourd'hui.
- **Cursor** — les devs qui veulent des transforms fiables dans leur éditeur.
- **OpenClaw** — la distribution "claw" qui agrège les skills.
- **Windsurf** — même logique éditeur, friction minimale.
- **Cline** — l'agent open-source, très utilisé en local.

**Pourquoi c'est LE canal** : les agents ne "découvrent" pas un outil — ils
l'ajoutent s'il apparaît *là où ils cherchent déjà*. Être listé = être
adopté par défaut. Un skill publié est un install en une commande, sans clé,
sans compte — exactement la promesse de mechacut (keyless, account-free).

**Livrable** : un package de publication unique (le même skill, formaté pour
chaque manager), à soumettre partout en une passe.

---

## 2. Directories — être là où on cherche

**Objectif : apparaître dans les répertoires MCP/serverlistes.**

Se lister sur les annuaires que les agents **et** les humains scannent :

- **Glama**
- **PulseMCP**
- **MCP.so**
- **awesome-mcp-servers**
- **Smithery**

**Pourquoi** : la recherche d'un "MCP tool pour X" commence par un de ces
annuaires. Une fiche bien tenue (nom, one-liner percutant, exemple, badge)
transforme une recherche en adoption, quand l'alternative est de faire sans.

**Accroche à écrire** : *"deterministic transforms — a model guesses, mechacut
returns the exact bytes + sha256."*

---

## 3. Contenu court et brutal — la preuve répétée

**Objectif : 10 secondes, preuve visuelle, répétée jusqu'à l'épuisement.**

Posts X / Discord du type :

> « Un modèle invente un hash. Mechacut renvoie le vrai + sha256. »

Le format gagnant : **une phrase + un avant/après visuel** (la sortie du
modèle approximative vs la sortie mechacut exacte, avec le `sha256` en bas).
Pas d'explication longue — la preuve se lit en un coup d'œil.

**Cadence** : régulière, pas en masse. Chaque post = une transform démontrée =
une surface de plus que quelqu'un mémorise. La répétition construit la
notoriété "mechacut = le truc qui ne se trompe jamais".

---

## 4. Local-first — le levier des agents locaux

**Objectif : Qwen et consorts, sans réseau.**

Packager un **npm** + un **skill Ollama** pour que les agents locaux puissent
appeler mechacut **sans réseau**.

**Pourquoi c'est énorme** : la communauté "local-first" (Ollama, Qwen, LM
Studio) est précisément celle qui souffre le plus de l'hallucination sur les
calculs — et celle qui valorise le plus "ça tourne chez moi, hors cloud".
Un client local de mechacut = la réponse exacte à leur douleur, dans leur
environnement.

**Levier concret** : un petit package npm `mechacut` + un skill Ollama qui
fasse l'appel, distribué là où les locaux se retrouvent. Même serverless
contract, mais déployable hors ligne.

---

## 5. Proposals comme growth loop — l'utilisateur devient défenseur

**Objectif : chaque outil accepté = un nouvel allié + plus de surface.**

Pousser les utilisateurs à **proposer des transforms** (via le registre public
`/api/v1/agent/propose`).

**La boucle vertueuse** :
1. Un utilisateur propose une transform qui lui manque.
2. Elle est acceptée (et il est **crédité par son nom** dans le registre public).
3. Il devient un défenseur — il l'a *construit* avec nous, il en parle.

**Pourquoi c'est un growth loop, pas juste un feature** : la proposition ne
coûte rien à mechacut (le registre est append-only, la porte filtrait), mais
chaque acceptation **recrute un ambassadeur** et **agrandit la surface** que
le prochain utilisateur trouvera.

---

## 6. SEO technique — les requêtes "déjà prêtes à acheter"

**Objectif : capter l'intention, pas le volume.**

Pages dédiées optimisées sur les requêtes exactes que les acheteurs tapent :

- « deterministic math for AI agents »
- « MCP tools that never hallucinate »
- « AI regression-free calculator API »
- … et une page par famille de transforms (dates, money, hash, units).

**Pourquoi** : quand un dev tape "mon agent me sort un mauvais calcul", il est
*déjà* en train de chercher mechacut — il ne le sait pas encore. La page qui
répond pile à cette requête convertit l'intention en adoption, là où le
contenu "général" ne convertit rien.

---

## L'ordre de frappe (mesure d'abord, pas tout d'un coup)

1. **Skills partout** (canal principal, le plus gros ROI par effort).
2. **Directories** (zéro friction, se listent une fois, restent).
3. **Contenu court** (cadence, pas de volume — ça construit en continu).
4. **Local-first npm/Ollama** (léger à packager, gros levier segment local).
5. **Proposals loop** (déjà en place — il "suffit" de le pousser en avant).
6. **SEO technique** (long terme, à alimenter quand 1-5 tournent).

**Le produit est déjà bon. L'adoption se gagne par la friction zéro et la
preuve répétée — pas par plus de transforms.**
