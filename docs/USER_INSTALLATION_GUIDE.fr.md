# Installation et premiers clips

[简体中文](USER_INSTALLATION_GUIDE.md) · [English](USER_INSTALLATION_GUIDE.en.md) · [README](../README.md) · [Dépannage](FAQ.fr.md)

## Choisir comment exécuter AutoClip

| Environnement | Option recommandée |
| --- | --- |
| macOS · Apple Silicon (série M) | [Téléchargement bureau](https://github.com/zhouxiaoka/autoclip/releases/latest) : choisissez le `.dmg` contenant `aarch64` |
| Windows 10 / 11 · x64 | [Téléchargement bureau](https://github.com/zhouxiaoka/autoclip/releases/latest) : choisissez l'installateur contenant `x64-setup.exe` |
| Mac Intel / Linux / serveur auto-hébergé | Pas encore de version de bureau. Utilisez [Docker](DOCKER.fr.md) ou la [CLI](CLI_AND_MCP.md) (référence CLI en chinois) |

Vérifiez les ressources et les prérequis réels sur la page des versions. Les archives `Source code` ne sont pas des installateurs d'application. Les installateurs de bureau incluent Python et FFmpeg ; les modèles de langage locaux, les composants de reconnaissance vocale et les fichiers de modèle nécessitent une configuration séparée.

Les fichiers volumineux et les modèles locaux nécessitent de la mémoire et de l'espace disque supplémentaires. Prévoyez de la place pour les vidéos sources, les modèles vocaux, les fichiers temporaires, les clips et les exports. La vitesse de traitement dépend de votre matériel, des modèles et de l'entrée.

## Installer l'application de bureau

### macOS

Ouvrez le `.dmg`, glissez AutoClip Desktop dans Applications et lancez-le depuis ce dossier. Sur macOS 15 et versions ultérieures, double-cliquez une fois ; si macOS bloque l'application, ouvrez Réglages Système → Confidentialité et sécurité → Ouvrir quand même ([note d'Apple](https://developer.apple.com/news/?id=saqachfa)). Sur une version antérieure de macOS, faites un clic droit sur l'application et choisissez Ouvrir. Confirmez que l'installateur provient des Releases de ce dépôt. Ne désactivez pas les contrôles de sécurité à l'échelle du système.

### Windows

Exécutez `x64-setup.exe` et suivez l'installateur. L'installation est par utilisateur ; l'utilisation courante ne nécessite pas de privilèges administrateur. Si WebView2 est absent, l'installateur peut avoir besoin d'Internet pour le télécharger. Si SmartScreen apparaît, choisissez Plus d'infos → Exécuter quand même. Confirmez que l'installateur provient des Releases de ce dépôt.

### Installateurs non signés et vérification SHA-256

Les installateurs de bureau ne portent pas encore de certificat de signature de code Windows ni de notarisation Apple (suivi dans [#119](https://github.com/zhouxiaoka/autoclip/issues/119)) et intègrent Python + FFmpeg portables ; de nouvelles versions peuvent donc déclencher SmartScreen, de faux positifs antivirus ou des avertissements Gatekeeper sur macOS. Chaque installateur de version est compilé publiquement sur GitHub Actions (`Desktop Build`) à partir du commit source étiqueté et fournit `build-provenance.json` avec le SHA exact du commit et les empreintes SHA-256 de l'installateur :

- Windows PowerShell : `Get-FileHash AutoClip.Desktop_<version>_x64-setup.exe -Algorithm SHA256`
- Terminal macOS : `shasum -a 256 AutoClip.Desktop_<version>_aarch64.dmg`

Si vous préférez ne pas exécuter de binaires non signés, vous pouvez lancer AutoClip via Docker (`DOCKER.fr.md`), la CLI/MCP (`uvx autoclip-mcp`) ou directement depuis les sources.

## Premier démarrage

1. **Configurer un modèle.** Ouvrez Réglages et choisissez Qwen, OpenAI, Gemini, DeepSeek, Doubao Seed, Kimi, GLM, Grok ou un modèle local. Pour les services cloud, saisissez votre propre clé API et le nom du modèle, testez la connexion et enregistrez. Les points de terminaison compatibles peuvent définir une URL de base. Pour Ollama / LM Studio, démarrez le service de modèle et chargez d'abord un modèle. L'analyse des sous-titres est la valeur par défaut. Depuis la **v1.4.0**, l'analyse visuelle du jeu est facultative : elle nécessite un modèle multimodal et une activation explicite de la sélection visuelle payante. Enregistrer un modèle n'autorise pas chaque appel visuel.
2. **Préparer les sous-titres (voie par défaut).** Importez un `.srt` correctement synchronisé avec votre vidéo lorsqu'il est disponible. Lorsque la source n'a pas de sous-titres, ou que Whisper local ne s'installe pas ou est trop lent, ouvrez Réglages → Modèles par défaut → « Speech to subtitles » et passez à la transcription cloud Bailian (`qwen-audio-3.1-asr-flash`, environ 0,1 yuan par heure d'audio ; la facture Alibaba Cloud constitue le coût réel). L'audio est téléversé dans le cloud. Si l'import est bloqué, cliquez sur « Use cloud transcription instead ». Obtenez la clé API en deux étapes : inscrivez-vous ou réclamez l'offre avec le lien de recommandation de l'auteur (<https://www.aliyun.com/benefit?userCode=qmyj6jch>), puis créez la clé sur <https://bailian.console.aliyun.com/>. Pour rester sur Whisper local : une vidéo sans sous-titres doit télécharger le composant de transcription local la première fois (environ 220 Mo, environ 15 minutes sur un réseau lent).
3. **Importer, puis confirmer.** Utilisez une vidéo courte que vous êtes autorisé à utiliser. Sur l'écran d'accueil, utilisez l'import de fichier pour la vidéo et le SRT facultatif, ou l'import de lien pour un lien que vous êtes autorisé à utiliser. Confirmez le type de production et corrigez-le à la main si nécessaire. Un import non confirmé peut être repris. La compréhension et le découpage ne commencent qu'après confirmation. Voir [Voir l'exemple, puis utiliser votre propre clip](#voir-lexemple-puis-utiliser-votre-propre-clip) ci-dessous.
4. **Vérifier le résultat dans l'éditeur partagé.** Vérifiez les limites, les titres et le texte. Vous devez tout de même contrôler vous-même les limites, les recadrages et le texte. Si le traitement échoue, identifiez si les sous-titres, l'analyse ou l'export ont échoué, puis suivez la [FAQ](FAQ.fr.md).
5. **Exporter.** Utilisez l'action d'export et choisissez un préréglage de plateforme. Les exports verticaux peuvent inclure des sous-titres et des cartons de titre. Lisez le fichier exporté avant de le publier vous-même.

L'analyse des sous-titres est la valeur par défaut et convient aux interviews, podcasts et cours. Depuis la **v1.4.0**, les enregistrements de gameplay peuvent utiliser l'analyse visuelle facultative, qui nécessite un modèle multimodal et une activation explicite de la sélection visuelle payante. Un jeu d'exemple ne représente pas tous les jeux. Vérifiez vous-même la sortie. Aucune promesse n'est faite sur les performances publicitaires. La v1.4.0 n'inclut pas les animations CTA, les cartons de fin de marque génératifs ni les sous-titres karaoké / mot par mot.

## Voir l'exemple, puis utiliser votre propre clip

Après l'installation, lorsque l'écran d'accueil ne contient aucun projet, cliquez sur « 用示例项目看看效果 » (Voir un projet d'exemple). L'exemple est inclus dans l'installateur (`source.mp4` et `source.srt`) et ne nécessite aucune clé API.

Utilisez ensuite une vidéo courte que vous êtes autorisé à utiliser :

- Environ 3 à 5 minutes, avec une parole claire.
- Préférez un `.srt` correctement synchronisé. S'il n'y a pas de sous-titres, ou que Whisper local ne s'installe pas ou est trop lent, passez à la transcription cloud Bailian comme décrit ci-dessus. L'audio est téléversé dans le cloud.
- Utilisez un fichier local ou Bilibili. Confirmez que vous avez le droit d'utiliser le média.

Les points de blocage courants lors d'une première exécution sont dans la [Discussion #128](https://github.com/zhouxiaoka/autoclip/discussions/128).

## Modèles cloud et locaux

| Option | Ce qu'il vous faut |
| --- | --- |
| API cloud | Un compte fournisseur, une clé API valide, l'accès au modèle choisi et un accès réseau ; le fournisseur facture l'usage de l'API |
| Ollama | Démarrez Ollama, exécutez `ollama pull qwen2.5:7b` et sélectionnez Ollama dans AutoClip ; pour les vidéos longues, augmentez le contexte à 16384 ou plus (`OLLAMA_CONTEXT_LENGTH` ou `num_ctx`) |
| LM Studio | Téléchargez et chargez un modèle, démarrez Local Server et sélectionnez un modèle disponible dans AutoClip ; pour les vidéos longues, réglez Context Length à 16384 ou plus lors du chargement du modèle |

Les préréglages locaux ne nécessitent pas de clé API cloud, mais l'inférence utilise votre matériel. Whisper convertit la parole en texte. La voie des sous-titres utilise un modèle de langage sur les sous-titres ou le texte. La voie visuelle nécessite un modèle multimodal et n'envoie des images échantillonnées qu'après votre activation explicite. Configurez chacun séparément.

## Mises à jour et sauvegardes

Terminez ou arrêtez les tâches actives et quittez l'application. Sauvegardez votre répertoire de données, puis téléchargez le nouvel installateur depuis les [Releases](https://github.com/zhouxiaoka/autoclip/releases/latest). Les utilisateurs de la v1.3.0 ou antérieure doivent installer la v1.3.1 manuellement. À partir de la v1.3.1, utilisez Réglages → Application → Vérifier les mises à jour pour les versions suivantes ; l'installation et le redémarrage nécessitent votre confirmation. Les contrôles au démarrage rappellent au plus une fois par jour pour la même version et peuvent être désactivés dans Réglages ou dans le rappel. Les contrôles manuels restent disponibles.

Répertoires de données par défaut de la version de bureau :

| Plateforme | Répertoire |
| --- | --- |
| macOS | `~/Library/Application Support/AutoClip` |
| Windows | `%APPDATA%\AutoClip` |
| Linux / CLI | `~/.local/share/AutoClip` |

Si vous définissez `--data-dir` / `AUTOCLIP_DATA_DIR`, utilisez ce répertoire à la place. Les journaux se trouvent généralement dans son sous-répertoire `logs`. Sauvegardez ensemble les fichiers de projet, la base de données et les réglages. Les réglages peuvent contenir des clés API ; protégez vos sauvegardes. Ne désinstallez pas, ne supprimez pas la base de données et n'effacez pas votre répertoire de données comme étape de dépannage courante. Ne supposez pas qu'une sauvegarde automatique existe. La désinstallation sous Windows conserve le répertoire de données par défaut ; `%APPDATA%\AutoClip` n'est supprimé que si vous cochez « Also delete my AutoClip data (projects, settings, API keys) » dans le désinstalleur, et les mises à niveau ne le suppriment jamais.

## Aide

Consultez d'abord la [FAQ](FAQ.fr.md) et les [problèmes connus](https://github.com/zhouxiaoka/autoclip/issues/96). Si le premier clip est bloqué (modèle, absence de sous-titres ou avertissements du système), poursuivez dans la [Q&R du premier clip](https://github.com/zhouxiaoka/autoclip/discussions/128). Voir [bienvenue et catégories](https://github.com/zhouxiaoka/autoclip/discussions/127). Si le problème persiste, envoyez par e-mail votre système d'exploitation, la version de l'application, le modèle, l'étape en échec, les étapes de reproduction et des journaux nettoyés.

Maintenu par une personne sur son temps libre. Les délais de réponse varient ; aucune assistance en direct ni aide au déploiement individuel n'est fournie.

E-mail : [christine_zhouye@163.com](mailto:christine_zhouye@163.com)
