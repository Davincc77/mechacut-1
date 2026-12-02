# mechacut — soumission "skills partout" (step-by-step)

Le contenu est prêt et poussé sur
`github.com/mechacut/mechacut/tree/master/distribution`. Il ne reste que la
**soumission à chaque manager** — manuelle par nature (il faut tes comptes).
Voici la marche exacte, une cible après l'autre.

Les fichiers source : dans le repo, dossier `distribution/` (chacun est
auto-porteur, prêt à coller).

---

## 1. Claude (Anthropic Skills) — le plus gros bassin

**Deux chemins, faites les deux :**

### a) Skill pour claude-code (recommandé, automatisable ensuite)
1. Installer claude-code : `npm install -g @anthropic-ai/claude-code` puis `claude`.
2. Créer le dossier : `mkdir -p ~/.claude/skills/mechacut`.
3. Copier le contenu : `curl -s https://raw.githubusercontent.com/mechacut/mechacut/master/distribution/claude.md -o ~/.claude/skills/mechacut/SKILL.md`.
4. Tester : `claude` puis « what transforms can mechacut do? ».

### b) Anthropic Skills marketplace (portail, manuel)
1. Aller sur le portail Anthropic « Skills » (console.anthropic.com).
2. Soumettre un nouveau skill, titre « mechacut ».
3. Coller `distribution/claude.md`, description ≤ 100 caractères :
   « Deterministic transforms for agents — exact math, money, dates, hashes, sha256 on every answer. »
4. Vérifier que le curl d'install pointe bien `mechacut.studio/agent/manifest`.

---

## 2. Cursor — règles projet (à coller dans chaque projet)

Cursor ingère par **fichier de règles dans le projet**, pas par un store global.
Le levier : documenter l'installation dans le repo, et livrer le `.mdc` prêt.

1. Le fichier est `distribution/cursor.md`.
2. Pour ton propre usage : ajouter ce fichier dans `.cursor/rules/mechacut.mdc`
   de chaque projet.
3. Pour les autres : documenter dans le README du repo la ligne :
   `curl -s https://raw.githubusercontent.com/mechacut/mechacut/master/distribution/cursor.md -o .cursor/rules/mechacut.mdc`.

---

## 3. Windsurf — règles workspace (idem Cursor)

1. Fichier : `distribution/windsurf.md`.
2. Déposer dans `.windsurf/rules/mechacut.md` de chaque workspace.
3. Documenter la commande d'install dans le README, pareil que Cursor.

---

## 4. Cline — clinerules (agent custom)

Cline lit `.clinerules/` dans le projet, ou un agent custom dans les
paramètres de l'extension.

1. Fichier : `distribution/cline.md`.
2. Déposer dans `.clinerules/mechacut.md` du projet.
3. Ou : VSCode → extension Cline → créer un « custom instruction » et coller
   le contenu.
4. Documenter la commande dans le README.

---

## 5. OpenClaw — skill markdown

1. Fichier : `distribution/openclaw.md`.
2. Importer ce fichier comme skill dans le manager OpenClaw (via son UI
   d'import de skill markdown — le frontmatter `name`/`description` est déjà
   présent pour être reconnu).

---

## 6. Le registre MCP (déjà fait, à vérifier périodiquement)

- Déjà listé : `io.github.mechacut/mechacut` (v1.1.2 latest, actif).
- Le remote pointe `mechacut.studio/mcp`, version 1.79.0 live → à jour.
- Rien à faire, mais à re-vérifier à chaque bump de version (le piège
  `serverInfo.version` doit égaler le manifest live).

---

## L'ordre de frappe recommandé

1. **Claude** (a) le skill local + (b) le portail — le plus de développeurs.
2. **Cursor + Windsurf + Cline** en une passe — ce sont trois dépôts de fichier,
   documente les trois commandes dans le README d'un coup.
3. **OpenClaw** — import simple.
4. **Directories** (Glama, PulseMCP, MCP.so, awesome-mcp-servers, Smithery) —
   étape suivante, une fois le registre MCP confirmé à jour (déjà fait).

---

## Ce que tu ne peux PAS déléguer

- Tes comptes/CLI sur chaque portail (Claude, Windsurf, Cline). L'automatisation
  s'arrête là où commencent tes identifiants — c'est voulu (privacy).
- Le **contenu court** (posts X/Discord) et le **local-first** (npm/Ollama) sont
  des lots séparés à venir.
