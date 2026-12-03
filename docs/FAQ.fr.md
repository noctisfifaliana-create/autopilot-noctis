# FAQ et dépannage

[简体中文](FAQ.md) · [English](FAQ.en.md) · [Installation](USER_INSTALLATION_GUIDE.fr.md) · [README](../README.md)

## Coût, modèles et données

### AutoClip est-il gratuit ? Ai-je besoin d'une clé API ?

AutoClip reste gratuit et open source sous licence MIT. Les fournisseurs de modèles cloud facturent leur propre usage ; consultez votre fournisseur pour les tarifs, les quotas et la disponibilité des modèles. Les préréglages Ollama / LM Studio ne nécessitent aucune clé API cloud, mais demandent des modèles téléchargés et du matériel adapté. Whisper local nécessite des composants vocaux et des fichiers de modèle distincts.

Depuis la **v1.3.2**, la publication à l'étranger nécessite votre propre compte [Upload-Post](https://www.upload-post.com). Les offres gratuites et payantes, ainsi que les plafonds quotidiens pour TikTok, YouTube, Instagram et les autres plateformes, suivent les pages d'Upload-Post. Ce ne sont pas des promesses d'AutoClip.

### Les vidéos sont-elles téléversées ? Puis-je travailler hors ligne ?

Le découpage et le rendu restent sur votre appareil, et la vidéo y reste aussi. La voie des sous-titres envoie les sous-titres ou le texte concernés au fournisseur cloud que vous avez choisi. Un modèle visuel cloud envoie également des images échantillonnées et le texte nécessaire. Les frais dépendent de ce fournisseur. Le clip final ne quitte la machine qu'après un clic sur Publier, et uniquement vers les plateformes que vous avez connectées. Vous pouvez aussi le télécharger sans publier. Les statistiques d'utilisation et le signalement d'erreurs dépendent de la version, de la configuration de compilation et des réglages ; voir les [notes de confidentialité](PRIVACY.fr.md). La page Publier est disponible dans la **v1.3.2**.

Une fois que vous disposez d'images locales, d'un modèle de langage local et du modèle vocal requis, le traitement local de base n'a pas besoin d'un service de modèle cloud. Le téléchargement des vidéos, l'installation des composants, le téléchargement des modèles et les mises à jour nécessitent toujours Internet. Traitement local ne signifie pas que toutes les fonctionnalités sont hors ligne.

### Quelles images fonctionnent le mieux ?

L'analyse des sous-titres est la valeur par défaut : les interviews, podcasts, cours, commentaires parlés et enregistrements de livestream avec une parole claire sont adaptés. Le gameplay peut être découpé à partir de l'image : dans Réglages → Fournisseurs et modèles, passez à un modèle compatible vision. Les images échantillonnées sont envoyées à ce modèle et facturées par le fournisseur. Un jeu d'exemple ne représente pas tous les jeux. Vérifiez vous-même les limites, les recadrages et le texte. Aucune promesse n'est faite sur les performances publicitaires. La musique ou d'autres images sans modèle compatible vision peuvent ne pas contenir assez d'informations de sous-titres pour identifier les moments forts. Aucun nombre de clips ni niveau de qualité n'est garanti.

Pour voir un résultat avant de configurer quoi que ce soit : lorsque l'écran d'accueil ne contient aucun projet, cliquez sur « 用示例项目看看效果 » (Voir un projet d'exemple). L'exemple est fourni dans l'installateur (`source.mp4` et `source.srt`) et ne nécessite aucune clé API. Ce n'est pas un téléchargement d'exemple séparé.

Ensuite, utilisez votre propre clip de 3 à 5 minutes avec une parole claire, de préférence avec un `.srt` correctement synchronisé. Utilisez un fichier local ou Bilibili, et confirmez que vous avez le droit de l'utiliser.

Les étapes de configuration se trouvent dans le [guide d'installation](USER_INSTALLATION_GUIDE.fr.md#voir-lexemple-puis-utiliser-votre-propre-clip) ; les points de blocage sont dans la [Discussion #128](https://github.com/zhouxiaoka/autoclip/discussions/128).

## Installation et démarrage

### Quel fichier dois-je télécharger ?

Dans les [Releases](https://github.com/zhouxiaoka/autoclip/releases/latest), choisissez `aarch64.dmg` pour un Mac Apple Silicon ou `x64-setup.exe` pour Windows x64. Il n'existe pas de version de bureau pour Mac Intel ; utilisez Docker ou la CLI, comme sous Linux. Vérifiez les ressources réellement publiées ; `Source code` n'est pas un installateur de bureau. Pour un premier aperçu, utilisez « 用示例项目看看效果 » dans l'application. L'exemple est inclus dans l'installateur.

Sur macOS 15 et versions ultérieures, double-cliquez une fois. Si macOS bloque l'application, ouvrez Réglages Système → Confidentialité et sécurité → Ouvrir quand même ([note d'Apple](https://developer.apple.com/news/?id=saqachfa)). Sur une version antérieure de macOS, faites un clic droit sur l'application et choisissez Ouvrir. Si Windows SmartScreen apparaît, choisissez Plus d'infos → Exécuter quand même. L'utilisation courante ne nécessite pas de privilèges administrateur. Les détails sont dans le [guide d'installation](USER_INSTALLATION_GUIDE.fr.md).

### Que faire si l'application est vide ou ne peut pas se connecter au backend ?

1. Quittez complètement et redémarrez une fois, en conservant votre répertoire de données.
2. Vérifiez l'espace disque libre et notez l'erreur exacte et l'étape en échec.
3. Les ports du backend de bureau sont gérés par le lanceur ; consultez les journaux de démarrage au lieu de supposer le port 8000. Docker utilise par défaut le port 3000 pour l'interface web et 8000 pour l'API.
4. En mode web, désactivez la traduction de page du navigateur et actualisez si elle était activée.
5. Pour Docker, exécutez `docker compose ps` et `docker compose logs --tail=100 autoclip celery-worker` ; voir le [guide Docker](DOCKER.fr.md).

### Pourquoi le test de connexion au modèle échoue-t-il ?

Vérifiez que le fournisseur, le nom du modèle, la clé API, l'URL de base et la région correspondent, et que votre compte a accès au modèle. Démarrez Ollama / LM Studio et chargez d'abord le modèle. Les points de terminaison par défaut sont respectivement `http://localhost:11434/v1` et `http://localhost:1234/v1`.

Dans Docker, `localhost` désigne le conteneur. Voir le [guide Docker](DOCKER.fr.md) pour accéder aux modèles de l'hôte. Pour les erreurs de proxy, TLS ou délai d'attente, vérifiez la destination réelle et la configuration réseau. N'incluez jamais une clé API complète dans un rapport.

## Sous-titres, analyse et export

### Comment choisir l'analyse des sous-titres ou l'analyse visuelle du jeu ?

Depuis la **v1.4.0**, il existe deux voies. L'analyse des sous-titres reste la valeur par défaut, y compris pour les réglages existants. Pour découper à partir de l'image, choisissez un modèle compatible vision dans Réglages → Fournisseurs et modèles. Après confirmation, la voie visuelle détecte des événements distincts dans un enregistrement de gameplay, produit des moments forts modifiables et des brouillons promo, que vous modifiez dans l'éditeur partagé. Un import non confirmé peut être repris. La compréhension et le découpage ne commencent qu'après confirmation.

Un jeu d'exemple ne représente pas tous les jeux. Vérifiez vous-même les limites, les recadrages et le texte. Aucune promesse n'est faite sur les performances publicitaires. La v1.4.0 n'inclut pas les animations CTA, les cartons de fin de marque génératifs ni les sous-titres karaoké / mot par mot.

### Comment l'analyse visuelle est-elle facturée ? Des images sont-elles envoyées ?

Le découpage et le rendu restent sur votre machine. La voie des sous-titres envoie les sous-titres ou le texte concernés. Un modèle visuel cloud envoie des images échantillonnées et le texte nécessaire. Les frais dépendent du fournisseur choisi ; il n'y a pas de prix unique. Les préréglages Ollama / LM Studio locaux ne sont pas facturés par un fournisseur cloud, mais nécessitent vos propres modèles et matériel. Un import non confirmé ne lance ni compréhension ni découpage.

### Et si je n'ai pas de sous-titres ? Quel format puis-je importer ?

L'import de fichier local accepte un `.srt` facultatif. Lorsque la source n'a pas de sous-titres, ou que Whisper local ne s'installe pas ou est trop lent, passez à la transcription cloud Bailian (`qwen-audio-3.1-asr-flash`, environ 0,1 yuan par heure d'audio ; la facture Alibaba Cloud constitue le coût réel). L'audio est téléversé dans le cloud.

Ouvrez Réglages → Modèles par défaut → « Speech to subtitles » et choisissez ce modèle. Si l'import est bloqué, cliquez sur « Use cloud transcription instead ».

Créez une clé API Bailian en deux étapes :

1. Inscrivez-vous ou réclamez l'offre avec le lien de recommandation de l'auteur : <https://www.aliyun.com/benefit?userCode=qmyj6jch>
2. Créez ensuite la clé API sur <https://bailian.console.aliyun.com/> et collez-la dans Réglages.

Vous pouvez toujours utiliser Whisper local. Une vidéo sans sous-titres doit télécharger le composant de transcription local la première fois (environ 220 Mo, environ 15 minutes sur un réseau lent). Si vous ne voulez pas attendre, passez à la transcription cloud. Les utilisateurs de la CLI peuvent installer `faster-whisper`. Convertissez les autres formats de sous-titres en SRT correctement synchronisé plutôt que de supposer que tous les formats sont acceptés.

### Que faire si installer Whisper sous Windows indique encore que mlx-whisper ne prend en charge qu'Apple Silicon ?

Si l'installation de Whisper local depuis Réglages → Modèles par défaut → « Speech to subtitles » affiche encore l'erreur rouge 「mlx-whisper 仅支持 Apple Silicon (macOS)」 sous Windows ou tout autre système non Mac, mettez à jour vers la **v1.3.3** ou une version ultérieure (inclut [#145](https://github.com/zhouxiaoka/autoclip/pull/145)). Sur ordinateur de bureau, utilisez Réglages → Application → Vérifier les mises à jour, ou téléchargez-la depuis les [Releases](https://github.com/zhouxiaoka/autoclip/releases). Les anciennes versions affichaient ce message et bloquaient l'installation par erreur. Après la mise à jour, installez à nouveau. Voir [#141](https://github.com/zhouxiaoka/autoclip/issues/141).

### Pourquoi aucun clip n'a-t-il été généré ?

Lisez d'abord l'erreur du projet, puis vérifiez l'étape en échec :

| Étape | À vérifier en premier |
| --- | --- |
| SUBTITLE | Sous-titres vides, synchronisation incorrecte ou composants/modèle Whisper manquants |
| ANALYZE | Connectivité du modèle, sortie analysable et contenu de sous-titres suffisant. Une timeline vide nécessite tout de même de vérifier les sous-titres et la réponse du modèle. Depuis la **v1.3.5**, ce cas ne vous renvoie plus uniquement vers les réglages du modèle |
| Scoring | Si des candidats existent et si le seuil est trop élevé ; essayez de le réduire de 0,7 à 0,5 et relancez le traitement |
| EXPORT | Disponibilité de FFmpeg, espace disque libre et droit d'écriture sur le répertoire de sortie |

Vérifiez l'environnement de la CLI, puis essayez un seuil plus bas :

```bash
autoclip doctor --provider ollama
autoclip run talk.mp4 --provider ollama --srt talk.srt --min-score 0.5 --json
```

Remplacez les noms de fichiers et le fournisseur par votre configuration réelle. Sans SRT, supprimez `--srt talk.srt` et préparez d'abord la transcription. Baisser le seuil modifie la sélection ; cela ne garantit pas des clips. Pour un premier contrôle, utilisez « 用示例项目看看效果 » sur l'écran d'accueil, ou un clip que vous fournissez. Si l'utilisation reste floue, poursuivez dans la [Q&R du premier clip](https://github.com/zhouxiaoka/autoclip/discussions/128). Les bogues reproductibles vont toujours dans Issues.

### Pourquoi le traitement est-il lent ou consomme-t-il trop de mémoire ?

Identifiez si le téléchargement, la transcription, l'analyse du modèle ou l'export FFmpeg est lent. Essayez une vidéo courte, réduisez les tâches simultanées, essayez un modèle local plus petit et vérifiez la mémoire et l'espace disque libres. Les téléchargements initiaux de modèles vocaux peuvent prendre du temps. Avant de réessayer, vérifiez si la tâche précédente est toujours en cours. Il n'existe pas de durée de traitement fixe par heure de vidéo.

### Pourquoi un téléchargement YouTube / Bilibili échoue-t-il ?

Vérifiez que le lien s'ouvre dans votre navigateur et que votre compte y a accès. Configurez les identifiants de connexion à la plateforme si nécessaire. Les utilisateurs de la CLI / des sources peuvent vérifier leur version de yt-dlp ; les utilisateurs de bureau doivent vérifier s'il existe une version plus récente. Vous pouvez aussi importer un fichier local que vous êtes autorisé à obtenir. N'envoyez pas de Cookies dans les issues ou par e-mail.

### En quoi les clips sources diffèrent-ils des exports de publication ?

Les clips sont des segments découpés dans la vidéo source à l'aide de plages temporelles. L'export de publication applique un préréglage, par exemple une disposition verticale, des sous-titres incrustés et des cartons de titre. Après avoir généré les clips, lancez l'export et lisez le résultat pour le vérifier.

```bash
autoclip export PROJECT_ID --preset shorts
```

Remplacez `PROJECT_ID` par l'identifiant réel du projet. Les autres préréglages incluent `douyin`, `xiaohongshu`, `bilibili` et `original` ; voir la [référence CLI / MCP](CLI_AND_MCP.md) (en chinois).

### Comment fonctionne la page Publier de la v1.3.2 ?

Disponible dans la **v1.3.2**.

Une fois les clips prêts, ouvrez Publier sur un clip. Les plateformes étrangères et Bilibili partagent cette page :

- Les plateformes étrangères utilisent votre propre compte Upload-Post et les plateformes que vous y avez connectées : TikTok, Instagram, YouTube, Facebook, LinkedIn, X, Threads, Pinterest, Bluesky, Discord, Telegram et Google Business, selon ce qui est disponible sur ce compte.
- Bilibili est un seul compte. Collez un Cookie une fois dans Réglages. Il doit inclure `SESSDATA`, `bili_jct` et `DedeUserID`.

Publiez maintenant ou planifiez. Une planification Bilibili doit être à plus de deux heures. Le titre et la description sont facultatifs et utilisent par défaut le titre du clip. Les sous-titres incrustés sont activés par défaut. Le carton de titre, environ quatre secondes au début, est activé par défaut. La visibilité est par défaut privée / soi-même lorsque la plateforme le permet. AutoClip ne le garantit que pour TikTok, YouTube et Bilibili. Vous pouvez télécharger le fichier sans publier.

La page du projet affiche l'historique des publications et un calendrier, et permet d'annuler une planification qui n'est pas encore partie. « Planifier cette semaine » concerne uniquement l'étranger : elle place les clips non publiés le lundi, mercredi et vendredi à 09:00. Elle n'inclut pas Bilibili.

Le format suit les comptes vers lesquels vous envoyez. Les comptes verticaux rendent en 9:16 sans coupe à 60 secondes. Bilibili seul rend en paysage. LinkedIn ou X seul conserve le cadre d'origine. Vertical et Bilibili dans le même lot sont rendus séparément.

Lors de la publication, une couverture peut être générée automatiquement afin que Bilibili ne rejette pas une couverture vide. Les détails de la couverture par défaut et du carton de titre suivent les notes d'installation de cette version. Disponible dans la **v1.3.2**.

## Mises à jour, sauvegardes et assistance

### Où sont mes données ? Comment les sauvegarder ?

Voir le [guide d'installation](USER_INSTALLATION_GUIDE.fr.md) pour les emplacements par défaut de la version de bureau. Docker utilise les montages bind `data/`, `logs/` et `uploads/` du dépôt. Quittez l'application ou arrêtez les services avant de sauvegarder la base de données, les fichiers de projet et les réglages ; ne copiez pas uniquement le fichier SQLite principal pendant que des tâches sont en cours. Ne supposez pas que des sauvegardes automatiques existent, et ne supprimez pas de données sources pour dépanner.

### La liste des projets échoue après une mise à niveau

La version de bureau et Docker stockent le statut et le type des projets dans des colonnes texte SQLite. Le service lit les **noms** d'énumération (`PENDING`, `KNOWLEDGE`). Une valeur inconnue de la version actuelle fait échouer toute la liste. Un résidu connu est `cancelled` / `CANCELLED`, supprimé du code plus tôt. Les valeurs en minuscules comme `pending` font aussi échouer cette lecture.

Depuis la **v1.3.3**, le démarrage réécrit ces deux colonnes. Les lignes de projet restent en place :

- Une valeur correspondante devient le nom d'énumération, par exemple `pending` → `PENDING`
- Un statut non reconnu, y compris `cancelled`, devient `FAILED`
- Un type de projet non reconnu devient `DEFAULT`

Rouvrez l'application après la mise à niveau et la liste des projets devrait se charger. Les projets réécrits apparaissent comme échoués ou avec le type par défaut. Pour inspecter avant la mise à niveau :

```sql
SELECT status, COUNT(*) FROM projects GROUP BY status;
SELECT project_type, COUNT(*) FROM projects GROUP BY project_type;
```

### Où sont les problèmes connus ? Comment obtenir de l'aide ?

Consultez d'abord les [problèmes connus](https://github.com/zhouxiaoka/autoclip/issues/96) et les [notes de version](https://github.com/zhouxiaoka/autoclip/releases). Les idées de fonctionnalités et la façon dont vous utilisez AutoClip vont dans les [Discussions](https://github.com/zhouxiaoka/autoclip/discussions) : [bienvenue et catégories](https://github.com/zhouxiaoka/autoclip/discussions/127), [Q&R du premier clip](https://github.com/zhouxiaoka/autoclip/discussions/128) et [idées](https://github.com/zhouxiaoka/autoclip/discussions/129). Les bogues reproductibles vont dans Issues. Les règles du tableau sont dans le [tableau communautaire](COMMUNITY_BOARD.md) (en chinois). Si nécessaire, envoyez un e-mail à [christine_zhouye@163.com](mailto:christine_zhouye@163.com) avec :

- Le système d'exploitation et l'architecture du processeur, la version d'AutoClip et le mode bureau / Docker / CLI.
- Le fournisseur et le nom du modèle, la source de la vidéo et sa durée approximative, et si des sous-titres ont été fournis.
- Les étapes de reproduction, l'étape en échec et une capture d'écran de l'erreur ou les journaux récents pertinents.
- Les clés API, Cookies, chemins privés et textes de transcription privés retirés des journaux.

Maintenu par une personne sur son temps libre. Les délais de réponse varient ; aucune assistance en direct ni aide au déploiement individuel n'est fournie.
