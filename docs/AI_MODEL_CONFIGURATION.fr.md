# Configuration des modèles IA

Réglages → Modèles IA : il suffit généralement de choisir un fournisseur prédéfini et de saisir une clé API. La liste des fournisseurs distingue les partenaires sponsorisés, les services officiels, les interfaces personnalisées compatibles et les services locaux ; les partenaires sponsorisés affichent une note de partenariat.

- Analyse des temps forts : présélectionnée automatiquement après récupération des modèles disponibles, elle peut aussi être changée manuellement.
- Compréhension visuelle : réutilise par défaut le modèle d'analyse des temps forts ; dans les réglages avancés, une autre connexion et un autre modèle peuvent être désignés.
- Génération de couverture : réutilise par défaut le fournisseur et la clé, avec présélection d'un modèle de génération d'images adapté ; si aucun modèle ne convient, une image extraite de la vidéo est utilisée. D'autres fournisseurs peuvent être configurés dans les réglages avancés.
- Transcription des sous-titres : Whisper ou SenseVoiceSmall en local, ou un service cloud associé séparément. Une seule action « Préparer le modèle » installe les composants nécessaires et télécharge le modèle ; l'installation et le téléchargement s'exécutent immédiatement, le choix est enregistré avec les réglages. Les nouvelles tâches importées utilisent le modèle choisi ; un service local ne bascule pas automatiquement vers le cloud.

Lorsqu'une clé est insérée depuis le presse-papiers ou via `autoclip://`, elle est confirmée avant d'être écrite pour le fournisseur correspondant. Les règles, la configuration en une ligne « application de chat » de New API, et les différences d'enregistrement de protocole sous macOS / Windows sont décrites dans le [guide des clés](KEY_GUIDE.md).

Une configuration ordinaire ne demande ni nommage ni création de connexion, et n'utilise pas de fenêtre de configuration. En interne, des références de connexion partagent l'adresse et la clé, tout en conservant les configurations déjà saisies pour chaque fournisseur. Selon l'usage, on peut changer de fournisseur de couverture et ajouter un modèle visuel complémentaire facultatif ; les services prédéfinis n'affichent pas l'adresse d'interface, celle-ci n'apparaît que pour les services personnalisés ou locaux. Seuls les modèles personnalisés inconnus affichent un choix de capacités. Le mode d'analyse est déterminé automatiquement ; les préférences explicites existantes sont conservées, et le mode automatique est rétabli après avoir choisi un nouveau modèle d'analyse. En cas de changement d'adresse de service, la clé déjà enregistrée doit être saisie à nouveau, afin d'éviter d'envoyer automatiquement l'ancienne clé vers une nouvelle adresse. Une saisie vide conserve la clé existante.

La présélection automatique ne choisit que parmi la liste de modèles renvoyée pour la session en cours. Une actualisation ne remplace pas le modèle choisi par l'utilisateur, et ne retransforme pas une image extraite choisie par l'utilisateur en génération d'image ; l'utilisateur change de modèle s'il le souhaite.

## Persistance et compatibilité

La nouvelle configuration est enregistrée dans le répertoire de données sous `ai-model-settings.json`, avec les connections, analysis, vision, cover, les préférences d'analyse et les paramètres de découpage. Une connexion possède `base_url_source`, et une liaison d'usage possède `model_source` (`preset` ou `user`). Un modèle déjà renseigné dans un ancien fichier est marqué `user` ; un usage non migrable conserve la clé et revient à la valeur par défaut recommandée du préréglage, avec un message unique dans la page de réglages. La mise à jour de la table des préréglages n'affecte que les nouvelles connexions ; les adresses et modèles enregistrés ne sont pas réécrits. La validation est globale avant l'enregistrement, puis l'écriture se fait en une fois via un fichier temporaire et un remplacement atomique ; la clé n'est pas renvoyée au frontend. Le processus API et le worker lisent la nouvelle configuration au prochain appel.

À la première ouverture de la page, les anciens `settings.json`, `vision-settings.json`, `cover.json` et leurs variables d'environnement sont lus pour produire un brouillon ; le nouveau format n'est activé qu'à l'enregistrement. Les fichiers originaux sont conservés. Dès que le nouveau format existe, il est prioritaire ; les modifications des anciens fichiers et des variables d'environnement n'écrasent pas la configuration enregistrée. Les interfaces visuelles séparées, l'interface de couverture séparée et les modèles OCR explicites sont conservés.

## Catalogue dynamique de modèles

Sans clé, un aperçu des modèles est tout de même affiché et clairement marqué comme catalogue public. Infinite Galaxy lit en temps réel la place de marché publique des modèles sur `https://infistar.cc/api/pricing`, et distingue analyse, génération d'images et édition d'images via `supported_endpoint_types` ; les autres fournisseurs prédéfinis affichent un catalogue de référence et un catalogue de capacités. L'aperçu n'alimente pas automatiquement les recommandations de modèles ; la présélection automatique selon la liste du compte n'a lieu qu'après saisie de la clé.

La liste `/v1/models` du compte Infinite Galaxy est associée au catalogue public par ID exact, en complétant le type d'interface et l'étiquette de compréhension d'image, sans mélanger des modèles publics mais indisponibles pour le compte. Le catalogue public est mis en cache 1 heure et peut être actualisé manuellement ; en cas d'échec réseau, le cache est conservé, et la première utilisation hors ligne s'appuie sur un instantané réduit fourni avec la version, avec un message d'avertissement. L'instantané ne contient que les modèles publics, les types d'interface et les capacités, sans clé ni données de compte.

`POST /settings/ai-models/discover` accepte un brouillon de connexion et renvoie les ID de modèles, leurs usages et leurs capacités. Lorsque la liste du fournisseur réussit, elle fait foi et les modèles prédéfinis non listés par ce service ne sont pas ajoutés ; en cas d'échec d'actualisation, la dernière liste est conservée, et le catalogue de référence intégré n'est affiché qu'au premier échec. Un ID de modèle peut être saisi manuellement, qu'il figure ou non au catalogue.

Les informations de capacité suivent cet ordre : réglage explicite de l'utilisateur, métadonnées de modalité du service actuel, correction vérifiée d'un modèle exact, puis fiche fournisseur/modèle exacte de models.dev. Un modèle inconnu n'est pas marqué « texte uniquement » ; sa capacité peut être déclarée manuellement ou testée en compréhension d'image. Aucun alias de passerelle n'est interprété comme le modèle d'origine par correspondance de chaîne.

- La liste des modèles est mise en cache 5 minutes, peut être actualisée manuellement, et est isolée par hachage complet du fournisseur, de l'adresse et de la clé.
- Le catalogue public de capacités models.dev est mis en cache 24 heures, l'ancienne version étant conservée en cas d'échec ; seules des données publiques sont récupérées, aucune clé ni configuration utilisateur n'est envoyée.
- Ollama lit la capacité vision d'un modèle local via `/api/show`.
- Le modèle choisi n'est jamais remplacé automatiquement par une nouvelle version, un nouveau modèle ou une actualisation échouée.
- Le client et le routage visuel du backend partagent les informations de capacité. Le mode automatique pour un modèle texte uniquement ou de capacité inconnue utilise l'analyse des sous-titres.

Sources publiques : https://models.dev/api.json . Correction multimodale Qwen3.8 Max/Flash fondée sur : https://www.alibabacloud.com/help/en/model-studio/text-generation (vérifié le 2026-09-29).

## Limites des protocoles d'appel

Les connexions de modèles utilisent l'interface compatible OpenAI Chat Completions ; la liste officielle Gemini utilise l'API Models native. La génération d'images s'adapte au fournisseur via OpenAI Images, Seedream, les interfaces synchrones/asynchrones Qwen et Wanxiang, la sortie d'images native Gemini, Grok Images et Zhipu Images. Les fournisseurs prédéfinis choisissent automatiquement le protocole de génération d'images ; les services compatibles peuvent renseigner leur propre adresse.

Le catalogue de référence officiel de génération d'images se trouve dans `backend/core/image_model_catalog.py`, avec les dates de vérification et les liens vers chaque documentation officielle, utilisé conjointement avec les métadonnées dynamiques de capacités de models.dev et la liste en temps réel du compte. Les ID officiels Seed et les alias des agrégateurs sont gérés séparément ; les modèles retirés ne sont pas recommandés dans l'aperçu sans clé. Les modèles d'édition uniquement ne figurent pas dans la liste texte-vers-image. Le catalogue de modèles n'équivaut pas aux droits du compte et ne prouve pas qu'une génération payante réelle a été validée.

La découverte d'un modèle ne garantit pas que le compte a le droit de l'appeler, ni qu'AutoClip a adapté tous les protocoles propriétaires de ce modèle. Un modèle personnalisé peut être choisi manuellement, mais le service doit être compatible avec le protocole sélectionné. Le test d'image génère un petit nombre d'appels ; l'actualisation de la liste n'exécute pas de test génératif. Cette modification n'ajoute aucun protocole de transcription vocale cloud.

## Modèles par défaut et ASR (Réglages → Fournisseurs et modèles)

La navigation des réglages s'appelle « Fournisseurs et modèles ». Les modèles par défaut sont répartis en quatre cases par usage (`frontend/src/features/settings/defaultModelSlots.ts`) : analyse des moments forts, compréhension visuelle, parole vers sous-titres, génération de couverture. Il n'y a pas d'interrupteur « reconnaissance visuelle ».

La compréhension visuelle peut suivre le modèle d'analyse ou être désignée séparément. Lorsqu'un modèle ne traite que le texte et ne peut pas voir les images, le réglage peut être enregistré, mais la génération est bloquée avant le démarrage, avec un message invitant à changer de modèle dans « Réglages → Fournisseurs et modèles ». La transcription parole vers sous-titres utilise Whisper / SenseVoice local, ou une transcription cloud associée séparément. Whisper local ne téléverse pas l'audio ; la transcription cloud ne téléverse l'audio extrait qu'en l'absence de sous-titres. La validation du protocole utilise un mock HTTP.

`analysis_mode` figure toujours dans la configuration pour les projets déjà enregistrés. La page de réglages n'en fait plus un interrupteur ; le passage par l'image est déterminé par la case de compréhension visuelle. Le seuil de score minimal reste disponible dans les options avancées.

### Sources vérifiées et limites d'intégration

| Fournisseur | ASR vérifié | Sous-titres horodatés générables ici |
| --- | --- | --- |
| Local | Whisper tiny/base/small/medium/large-v3 | Oui, via le runtime local |
| Local FunASR | SenseVoiceSmall | Oui, exploite les horodatages CTC au niveau du mot ; installation à la demande, processus séparé |
| OpenAI | whisper-1, gpt-4o-transcribe-diarize, gpt-4o-transcribe, gpt-4o-mini-transcribe | Les deux premiers ; la sortie texte brut de transcribe standard ne remplace pas une chronologie de sous-titres |
| Alibaba Cloud Bailian | Qwen-Audio-3.1/3.0-ASR-Flash, Fun-ASR-Flash, Qwen-ASR-Filetrans, Fun-ASR, Paraformer | Séries Flash synchrones ; SSE collecte toutes les phrases terminées, millisecondes converties en secondes. Filetrans exige une adresse audio publique, aucun stockage objet n'est provisionné pour l'instant |
| Infinite Galaxy | Le catalogue public liste actuellement qwen-audio-3.0-asr-flash-streaming / filetrans | Catalogue consultable, mais son protocole précis de téléversement/horodatage n'est pas confirmé ; marqué non intégré, non sélectionnable comme valeur par défaut |
| Zhipu | GLM-ASR-2512 | Catalogue consultable, adaptation des horodatages de sous-titres non terminée |
| Volcengine | Reconnaissance d'enregistrement Doubao (grand modèle) | App/Token/ID de ressource d'un produit vocal distinct, différent de la clé API Ark Seed ; non intégré pour l'instant |
| Service compatible personnalisé | ID de modèle saisi par l'utilisateur | `/audio/transcriptions` + `verbose_json.segments`, erreur directe si les horodatages manquent, sans deviner la chronologie |

Sources :
- [Transcription de fichiers OpenAI](https://developers.openai.com/api/docs/guides/speech-to-text) : les formats d'horodatage de Whisper verbose_json et diarized_json diffèrent.
- [Vue d'ensemble des modèles ASR Alibaba Cloud](https://help.aliyun.com/zh/model-studio/asr-model)
- [Interface HTTP synchrone Flash Alibaba Cloud](https://www.alibabacloud.com/help/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api) : le domaine DashScope d'origine reste utilisable ; audio Base64 et horodatages SSE au niveau de la phrase.
- [Catalogue public de modèles Infinite Galaxy](https://infistar.cc/api/pricing), [point d'entrée API public](https://doc.infistar.cc/api-overview)
- [Zhipu GLM-ASR](https://docs.bigmodel.cn/cn/guide/models/sound-and-video/glm-asr-2512)
- [Reconnaissance de fichiers audio Volcengine](https://docs.volcengine.com/docs/DoubaoVoice/AudioFileRecognitionStandardEdition?lang=zh)

L'implémentation utilise `asr_model_catalog.py` pour définir les protocoles explicitement adaptés ; la découverte de modèles ajoute `asr/asr_supported/asr_note`, et la liste du compte n'est pas élargie par le catalogue public. Un ASR inconnu n'apparaît que dans l'aperçu et ne peut pas être sélectionné automatiquement. L'ajout d'un fournisseur exige de compléter le protocole de requête et la correspondance réelle des horodatages, pas seulement un nom de modèle.

Les tâches cloud sont découpées en blocs PCM mono 16 kHz de 180 secondes (5,76 Mo bruts, moins de 10 Mo après Base64), avec fusion de la chronologie par décalage d'échantillons exact. Les frontières de blocs fixes peuvent couper des mots ; c'est une limite du découpage actuel. Le SRT n'est publié que si toute la tâche réussit ; en cas d'échec, aucun basculement silencieux de fournisseur ou de modèle local, et aucune écriture de justificatif ou de corps d'erreur brut du serveur dans les journaux.

Parcours débutant : sans aucune connexion disponible, la page d'accueil affiche une fenêtre unique « Connecter un service IA » (`FirstRunSetup.tsx`, qui ne réapparaît plus après « Plus tard » dans la même session) ; « Plus d'options » mène à « Réglages → Fournisseurs et modèles ». Une configuration vide initiale utilise par défaut la couverture « Générée par IA » avec « Image de la vidéo de référence » activée ; la compréhension visuelle suit le modèle d'analyse. Le regroupement des fournisseurs place les partenaires sponsorisés dans « Recommandé » et conserve la note de partenariat ; les configurations existantes ne sont pas modifiées de force. Sans service IA connecté, l'import de vidéo est bloqué avec un message invitant à se connecter d'abord. En l'absence de modèle de couverture, l'image extraite de la vidéo est utilisée. Le modèle se choisit par bouton radio ; si la recherche ne correspond à rien, un modèle personnalisé peut être choisi explicitement. Un modèle texte uniquement n'envoie pas d'image lors du test de connexion.

## Source de téléchargement des modèles Whisper locaux

Les modèles Whisper (Systran/faster-whisper-*) sont téléchargés par `whisper_model_manager.py` dans le répertoire `whisper-models/hub` du répertoire de données ; la transcription ne charge que l'instantané local déjà téléchargé, et faster-whisper ne se connecte plus lui-même par nom de modèle.

- La source de téléchargement est déterminée par la variable d'environnement `AUTOCLIP_WHISPER_MODEL_SOURCE`, sans option d'interface pour l'instant :
  - `auto` (par défaut) : se connecte d'abord à `https://huggingface.co` ; en cas d'échec (délai, connexion impossible, xet 401, etc.), **bascule automatiquement vers le miroir tiers `https://hf-mirror.com`**. hf-mirror n'est pas un service officiel HuggingFace ; il ne sert qu'à télécharger des fichiers de modèle publics et n'envoie ni audio, ni clé API, ni autres données utilisateur.
  - `huggingface` : source officielle uniquement, sans repli en cas d'échec.
  - `hf-mirror` : miroir uniquement.
- Si `HF_ENDPOINT` est défini par l'utilisateur, le téléchargement utilise cette adresse sans bascule automatique.
- Toute adresse non officielle désactive hf_xet (`HF_HUB_DISABLE_XET=1`, et synchronise `huggingface_hub.constants`) : le transfert xet se connecte directement à `cas-server.xethub.hf.co`, sans passer par `HF_ENDPOINT`.
- La source réellement utilisée apparaît dans le champ `source` de `GET /api/v1/whisper-models` et `/whisper-models/{name}/status` (`huggingface` / `hf-mirror` / `custom`) ; si les deux sources échouent, `errorMessage` indique les erreurs des deux côtés.
- `POST /api/v1/whisper-models/download` ne fait que lancer le téléchargement : déjà local renvoie 200 `installed`, démarrage ou téléchargement en cours renvoie 202 `downloading`, le résultat étant donné par l'interface de statut. La vérification de disponibilité avant import contrôle si le modèle choisi est téléchargé (`whisper_model_missing` / `whisper_model_downloading` / `whisper_model_failed`).

## SenseVoice local (#67)

Réglages → Transcription des sous-titres → mode de transcription **SenseVoice · local**, cliquez sur « Préparer le modèle », puis enregistrez une fois prêt. Le premier usage nécessite Internet pour télécharger les composants FunASR/PyTorch et les modèles SenseVoiceSmall/FSMN-VAD ; prévoyez au moins 8 Go d'espace disque (l'installation réelle vérifiée sous Windows occupe environ 5,8 Go, plus l'espace temporaire d'installation). La transcription utilise le chemin local déjà téléchargé, sans téléverser l'audio, sans appel cloud de transcription et sans clé API. Whisper par défaut et les choix existants restent inchangés.

Il s'agit d'un adaptateur SenseVoiceSmall pour FunASR 1.3.14, et non de l'ajout de tous les modèles de la boîte à outils FunASR à la liste. Chinois, cantonais, anglais, japonais, coréen et détection automatique de langue sont pris en charge. La première version utilise le CPU, limité à deux threads de calcul ; elle ne charge ni la séparation des locuteurs CAM++ ni de modèle de ponctuation supplémentaire, et ne promet pas les chiffres de vitesse génériques de l'issue. Les espaces et la ponctuation produits par le modèle sont conservés. L'analyse des temps forts utilise toujours un modèle d'analyse configuré séparément.

Le runtime se trouve dans le répertoire de données sous `sensevoice/runtime`, et le cache des modèles sous `sensevoice/models`. Un sous-processus Python séparé importe ces composants, afin d'éviter les conflits PyTorch/NumPy avec Whisper et les dépendances du backend API. Une préparation échouée en arrière-plan peut être relancée ; une préparation interrompue est détectée au redémarrage. Installation, suppression et transcription partagent un verrou inter-processus ; toute modification des composants est interdite pendant une opération. Les options avancées permettent de supprimer les composants et modèles.

`output_timestamp=True` est demandé explicitement, avec appariement strict des `words` et des `timestamp` en millisecondes ; les espaces et la ponctuation d'origine sont d'abord restaurés, puis les sous-titres sont générés selon la ponctuation, une limite de 42 caractères, 8 secondes et les pauses. Les informations au niveau du mot sont écrites dans `.words.json` avec validation du contenu SRT, pour le flux d'alignement de sous-titres existant. Des horodatages manquants, incomplets, rétrogrades, chevauchants ou manifestement hors de l'audio interrompent la tâche et affichent les conseils de traitement SenseVoice ; aucune chronologie n'est fabriquée au prorata du texte, et un segment VAD grossier n'est pas traité comme un sous-titre précis. Un échec n'écrase pas des sous-titres déjà présents.

Références d'intégration : [discussion #67](https://github.com/zhouxiaoka/autoclip/issues/67), [branche feature/dev de 123mlly](https://github.com/123mlly/autoclip/tree/feature/dev) et [PR de correction des horodatages LauraGPT](https://github.com/123mlly/autoclip/pull/1). L'approche d'agrégation au niveau du mot est réécrite d'après cette implémentation sous licence MIT, en conservant la [licence MIT](../LICENSE) du projet ; les autres modifications du fork et le repli de sous-titres au prorata ne sont pas repris.

Les sources FunASR/SenseVoice sont sous MIT, mais les licences des poids de modèle diffèrent. Lisez la [fiche du modèle SenseVoiceSmall et ses liens de licence](https://huggingface.co/FunAudioLLM/SenseVoiceSmall) avant usage ; l'installateur n'embarque ni ne redistribue ces poids. Le modèle SenseVoice cloud de SiliconFlow nécessite toujours une adaptation cloud distincte des horodatages et ne peut pas être mélangé avec cette implémentation locale.

Test de régression de la sortie structurée : `backend/tests/test_sensevoice.py`. Acceptation vocale réelle : `.github/workflows/sensevoice.yml` installe et télécharge réellement le modèle dans des environnements Python 3.13 sur trois systèmes, puis transcrit les 45 premières secondes d'une interview publique du dépôt dans un sous-processus au réseau bloqué, en vérifiant l'intégralité des informations au niveau du mot, l'ordre et les limites des sous-titres, l'isolation des dépendances et la désinstallation. Ce test relève de l'acceptation ASR réelle ; il ne représente ni une comparaison de qualité sur de longues vidéos, ni une acceptation sur machine réelle de l'installateur de bureau.
