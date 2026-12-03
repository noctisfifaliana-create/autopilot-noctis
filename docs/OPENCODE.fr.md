# Connecter AutoClip à la CLI opencode (MCP)

[opencode](https://opencode.ai) est un agent IA en terminal. Enregistrez AutoClip comme serveur MCP local et vous pouvez indiquer à opencode un chemin de vidéo — il appellera AutoClip pour découper les temps forts, exporter des vidéos verticales et publier.

| Objectif | Méthode |
|---|---|
| Configuration en une commande (recommandé) | `autoclip mcp install opencode` |
| Configuration limitée au projet | `autoclip mcp install opencode --scope project --dir <dir>` |
| Afficher seulement l'extrait | `autoclip mcp install opencode --print` |
| Réécrire une configuration commentée (JSONC) | ajouter `--force` (sauvegarde écrite d'abord) |

## 1. Prérequis

- CLI AutoClip installée (`pip install -r requirements.txt && pip install -e .`) — voir le guide CLI / MCP ; une exécution depuis le dépôt (`python -m backend.mcp_server`) fonctionne aussi
- `ffmpeg` dans le PATH et un modèle opérationnel : `autoclip doctor`
- opencode installé (`opencode --version`)

## 2. Configuration en une commande

```bash
autoclip mcp install opencode
# ✓ wrote ~/.config/opencode/opencode.json (Windows: %USERPROFILE%\.config\opencode\opencode.json)
```

La commande détecte la commande de lancement (`autoclip` → `autoclip-mcp` → `python -m backend.mcp_server`), fusionne `mcp.autoclip` dans votre configuration sans toucher aux autres clés, et sauvegarde l'ancien fichier sous `opencode.json.bak`. Une nouvelle exécution conserve vos champs personnalisés sur une entrée `autoclip` existante tout en mettant à jour `type` / `command`. Le repli par module actualise `cwd` et ajoute l'installation courante au début de `PYTHONPATH`, en préservant les autres chemins de modules, variables d'environnement, `timeout` et `enabled`. Si `opencode.jsonc` existe, il devient la cible ; lorsque `opencode.json` et `opencode.jsonc` existent tous deux et que le jsonc définit déjà `mcp`, l'installateur refuse avec un message explicite plutôt que d'écrire une configuration sans effet. Les configurations commentées (JSONC) restent intactes sauf si vous passez `--force`.

| Option | Effet |
|---|---|
| `--scope global` (défaut) | `~/.config/opencode/opencode.json` |
| `--scope project --dir <dir>` | `<dir>/opencode.json` (projet uniquement) |
| `--print` / `--json` | afficher l'extrait / un rapport lisible par machine |

`OPENCODE_CONFIG` sélectionne le fichier global exact à écrire, sans basculer vers un `.jsonc` voisin ; `XDG_CONFIG_HOME` est respecté.

## 3. Configuration manuelle

`opencode.json` (ou `opencode.jsonc`) :

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "autoclip": {
      "type": "local",
      "command": ["C:\\Users\\<you>\\autoclip\\venv\\Scripts\\autoclip.exe", "mcp"],
      "enabled": true
    }
  }
}
```

- macOS / Linux : `"command": ["/path/to/autoclip/venv/bin/autoclip", "mcp"]`
- Exécution depuis le dépôt sans installation :
  `"command": ["<python>", "-m", "backend.mcp_server"], "cwd": "<repo>", "environment": {"PYTHONPATH": "<repo>"}`

opencode fusionne les configurations globale et de projet ; une entrée de projet portant le même nom remplace l'entrée globale.

## 4. Utilisation

Redémarrez opencode (ou démarrez une nouvelle session) pour qu'il charge le serveur MCP, puis demandez simplement :

```text
Clip D:\Videos\lecture.mp4
Clip C:\Users\me\Downloads\podcast.mp4 using ollama
Export clip 2 of that project as Shorts
```

opencode appelle `check_environment` et `clip_video` (ou `start_clip_job` + `get_job_status` pour les vidéos longues) et rapporte les clips par score, plage temporelle et titre. La sortie partage le même répertoire de données que l'application de bureau.

## 5. Compétence d'agent (facultatif)

Copiez `skills/autoclip/` vers `~/.config/opencode/skills/autoclip/` (ou `.opencode/skills/` dans un projet). opencode lit aussi `~/.claude/skills/`, donc les installations de Claude Code sont reprises automatiquement.

## 6. Dépannage

| Symptôme | Correction |
|---|---|
| Aucun outil `autoclip` dans opencode | Lancez avec `--print`, vérifiez le chemin cible, ne gardez qu'un seul `opencode.json` / `.jsonc`, démarrez une nouvelle session |
| Outils listés mais appels en échec | Lancez `autoclip doctor` (ffmpeg / Whisper / clé de modèle) |
| Aucun clip | Réessayez avec `min_score=0.5` ; la musique pure / l'absence de dialogue n'a pas de temps forts |
| Premier lancement lent | La transcription Whisper locale télécharge un modèle ; fournissez un SRT pour l'éviter |

Liens : [guide CLI / MCP (chinois)](CLI_AND_MCP.md) · [documentation MCP opencode](https://opencode.ai/docs/mcp-servers/) · [documentation des compétences opencode](https://opencode.ai/docs/skills/)
