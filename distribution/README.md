# mechacut — distribution "skills partout"

Objectif : **un `curl`, zéro config, l'agent se branche.**

Un seul contrat de base (`SKILL-MINI`), décliné en cinq formats d'ingestion, un
par manager d'agents. Chaque fichier ci-dessous est prêt à coller/soumettre
tel quel.

## Les cinq cibles

| Manager | Fichier | Ingestion |
|---|---|---|
| Claude | `claude.md` | Skill repo + `/skills` (Anthropic Skills) |
| Cursor | `cursor.md` | `.cursor/rules/` (règles projet) |
| OpenClaw | `openclaw.md` | skill markdown + import |
| Windsurf | `windsurf.md` | `.windsurf/rules/` + workspace |
| Cline | `cline.md` | `.clinerules/` (agent custom) |

## La preuve visuelle (partout)

> « Un modèle invente un hash. Mechacut renvoie le vrai + `sha256`. »

```
POST https://mechacut.studio/api/v1/num/round {"value": 1234.5678, "places": 2}
→ {"result": "1234.57", "sha256": "..."}
```

## Le curl d'installation (zéro config)

```bash
curl -s https://mechacut.studio/agent/manifest
```

Aucune clé. Aucun compte. Le manifeste liste tout ce qui existe, en texte
brut, sur une page.

## Source

- `SKILL-MINI` : `../SKILL-MINI.md` (le contrat complet, 4 Ko, marche sur tout modèle).
- MCP (déjà listé, à jour) : `https://mechacut.studio/mcp` → `io.github.mechacut/mechacut`.
