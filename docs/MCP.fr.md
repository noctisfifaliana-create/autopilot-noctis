# Guide AutoClip MCP et agents IA

[English](MCP.en.md) · [简体中文](CLI_AND_MCP.md) · [日本語](MCP.ja.md) · [한국어](MCP.ko.md) · [Español](MCP.es.md) · [Deutsch](MCP.de.md)

Transformez Claude Code, Cursor, Windsurf, OpenCode ou tout agent IA compatible MCP en monteur autonome de vidéos courtes. Le serveur MCP d'AutoClip réutilise exactement le même pipeline local-first, le même moteur de rendu et les mêmes réglages de modèles que l'application de bureau — aucun abonnement, aucun paywall, rendu 100 % local.

---

## Configuration en une ligne

### Claude Code
```bash
claude mcp add autoclip -- uvx autoclip-mcp
```

### Compétence d'agent (Claude Code / Cursor / Codex / OpenCode)
```bash
npx skills add zhouxiaoka/autoclip
```

Le dépôt fournit aussi une [place de marché de plugins](../.agents/plugins/marketplace.json) indépendante de l'agent, qui enregistre les compétences `autoclip` et `template-cloner`, ainsi qu'un [`.mcp.json`](../.mcp.json) qui lance `uvx autoclip-mcp` et transmet `AUTOCLIP_API_KEY`. Codex : `codex plugin marketplace add zhouxiaoka/autoclip`, puis `codex plugin add autoclip@autoclip` (la configuration fournie règle `startup_timeout_sec` à 120 pour le premier téléchargement `uvx`). Claude Code : `/plugin marketplace add zhouxiaoka/autoclip`, puis installez le plugin `autoclip`.

### Cursor / Windsurf / client MCP générique (`mcp.json`)
```json
{
  "mcpServers": {
    "autoclip": {
      "command": "uvx",
      "args": ["autoclip-mcp"]
    }
  }
}
```

> **Prérequis :** Python 3.10+ (3.11 recommandé), `uv` (`uvx`) et `ffmpeg` dans votre `PATH`. Lancez `autoclip --version` ou appelez l'outil MCP `get_version` pour vérifier la version installée.

---

## Exemples de prompts pour votre agent IA

Une fois connecté, demandez simplement à votre agent en langage naturel :

- *« Découpe `/path/to/podcast.mp4` en TikTok vertical et YouTube Shorts avec le style `editorial`, et exporte des kits prêts à publier. »*
- *« Télécharge l'URL de cette interview YouTube, génère des Reels 9:16 avec sous-titres anglais incrustés, et donne-moi le dossier de sortie. »*
- *« Liste tous les styles de montage AutoClip disponibles (`list_styles`) et refais le rendu du clip n°2 en style `street`. »*

---

## Outils MCP principaux

| Outil | Rôle |
| :--- | :--- |
| `get_version` | Renvoie la version du paquet AutoClip installé |
| `list_styles` | Liste les styles d'habillage disponibles (`editorial`, `street`, `news`, `cinema`, `classic`, plus les modèles cloud) |
| `start_quick_output` | Démarre une tâche asynchrone de découpage + habillage (accepte un chemin local ou une URL HTTPS YouTube/Bilibili) |
| `list_recordings` | Analyse en lecture seule des dossiers d'enregistrement OBS / locaux (`directory`, `limit`, `since_hours`), triés du plus récent au plus ancien |
| `get_quick_output_status` | Interroge `progress`, `stage`, `eta`, `poll_after_sec`, et récupère les `video_path`, `cover_path`, `post` et `kit_path` finaux |
| `cancel_job` | Arrête proprement les processus FFmpeg d'une tâche active et conserve les clips déjà terminés |

### Installation en un clic dans Cursor et recettes de prompts MCP intégrées
- **Installation MCP en un clic dans Cursor** : [Ajouter AutoClip à Cursor](cursor://anysphere.cursor-deeplink/mcp/install?name=autoclip&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyJhdXRvY2xpcC1tY3AiXX0=) (fournit aussi `.cursor/rules/autoclip.mdc` pour les workflows conscients du dépôt).
- **Prompts MCP intégrés** (disponibles via `/` dans Claude Code, Cursor, Codex et Antigravity) :
  - `clip_obs_gaming_highlights` — analyse l'enregistrement OBS de la nuit dernière (`list_recordings`) → détecte les wipes/cris (`goal: "highlight"`, `replay_source: "obs"`) → exporte `N` Shorts verticaux avec des sous-titres percutants
  - `clip_podcast_to_shorts` — transforme un lien ou fichier de podcast/interview en kits de publication multiplateforme
  - `clip_zero_api_key` — workflow sans clé API (`prepare_media` → l'agent hôte planifie les clips → `render_from_plan`)
  - `clone_viral_style` — clone le modèle visuel d'un clip de référence et effectue le rendu avec
  - `batch_repurpose_folder` — transforme en série un dossier d'enregistrements en tableau récapitulatif
- Recettes complètes en une phrase : [`skills/autoclip/references/recipes.md`](../skills/autoclip/references/recipes.md).

### Exemple de charge utile `start_quick_output` (highlights de jeu OBS)
```json
{
  "source": "/absolute/path/obs_3h_stream.mkv",
  "platforms": ["youtube_shorts"],
  "goal": "highlight",
  "replay_source": "obs",
  "max_clips": 5,
  "portrait_layout": "crop",
  "template": "street",
  "instruction": "Find all team wipes and screaming reactions with punchy highlight captions"
}
```

Identifiants de plateforme pris en charge : `tiktok`, `youtube_shorts`, `instagram_reels`, `youtube_long` (≥180 s), `douyin`, `xiaohongshu`, `bilibili`.

---

## Clés, confidentialité et modèles locaux

- **Les clés API ne sont jamais transmises dans les arguments des outils MCP.** AutoClip lit vos réglages de bureau enregistrés ou la variable d'environnement `AUTOCLIP_API_KEY`.
- **Mode 100 % hors ligne :** configurez **Ollama** ou **LM Studio** ainsi que **Whisper / SenseVoice** local dans les Réglages AutoClip — aucune clé cloud requise.
- **Répertoire de données isolé :** définissez `AUTOCLIP_DATA_DIR=/path/to/demo-data` pour séparer les exécutions d'agent de votre bibliothèque de bureau principale.

Pour tous les indicateurs CLI et les détails d'architecture, voir la [référence CLI et MCP (ZH)](CLI_AND_MCP.md) et le [guide OpenCode](OPENCODE.fr.md).
