# AutoClip Desktop — Démarrage rapide en 2 minutes

> AutoClip est une **application de bureau gratuite et open source** pour macOS et Windows. Elle s'exécute localement sur votre ordinateur (pas un outil de découpage web, aucun abonnement mensuel, aucun service de configuration payant). Suivez ces 3 étapes pour obtenir vos premiers clips prêts à publier en 2 minutes.

[English](QUICKSTART.en.md) · Français

---

## Étape 1 : Télécharger et installer l'application de bureau

Rendez-vous sur **[GitHub Releases (dernière version)](https://github.com/zhouxiaoka/autoclip/releases/latest)** (ou le [site web AutoClip](https://zhouxiaoka.github.io/autoclip_intro/)) et téléchargez l'installateur correspondant à votre système :

| Votre ordinateur | Fichier d'installation | Installation |
| --- | --- | --- |
| **Windows 10 / 11 (64 bits)** | `AutoClip_*_x64-setup.exe` | Double-cliquez pour installer |
| **macOS (Apple Silicon M1–M4)** | `AutoClip_*_aarch64.dmg` | Ouvrez le `.dmg` et glissez l'application dans **Applications** |

### Un avertissement de sécurité au premier lancement ?

Comme AutoClip est un logiciel open source construit par la communauté, votre système peut afficher un avertissement standard pour application non signée au premier lancement :

- **Windows (SmartScreen)** : cliquez sur **Plus d'infos** → **Exécuter quand même**.
- **macOS (Gatekeeper)** : cliquez sur **Terminé**, puis ouvrez **Réglages Système → Confidentialité et sécurité**, faites défiler vers le bas et cliquez sur **Ouvrir quand même**.

---

## Étape 2 : Connecter un modèle d'IA en 30 secondes

AutoClip est lui-même 100 % gratuit. Il vous faut seulement un LLM pour trouver les moments forts et rédiger les titres/descriptions — soit une API cloud peu coûteuse (environ 0,02 à 0,05 $ par vidéo d'une heure), soit **Ollama local gratuit**.

### Option A : API cloud (la plus rapide, fonctionne sur tout ordinateur portable)

1. Créez une clé API chez un fournisseur pris en charge :
   - **Google Gemini** : [aistudio.google.com/apikey](https://aistudio.google.com/apikey) (offre gratuite disponible)
   - **OpenRouter** : [openrouter.ai/keys](https://openrouter.ai/keys) (une clé pour de nombreux modèles)
   - **OpenAI / DeepSeek / DashScope (Qwen)** : également intégrés comme préréglages
2. **Copiez votre clé API et revenez à AutoClip** :
   - AutoClip détecte la clé dans votre presse-papiers et affiche une barre **Remplir dans le fournisseur** en un clic en bas. Confirmez une fois et c'est terminé.
   - Ou ouvrez **Réglages → Fournisseurs et modèles**, choisissez votre fournisseur, collez la clé, cliquez sur **Tester et activer**, puis sur **Enregistrer les réglages**.

![Guide de configuration de la clé API AutoClip](./images/quickstart/step2-api-setup-en.gif)

### Option B : Ollama local (100 % gratuit et hors ligne)

Installez [Ollama](https://ollama.com/), récupérez un modèle (par exemple `qwen2.5:7b`) et sélectionnez **Ollama** dans **Réglages → Modèle d'IA**.

---

## Étape 3 : Importer une vidéo et exporter les clips

1. **Importer** : glissez une vidéo locale (MP4 / MOV / MKV) dans AutoClip, ou collez un lien **YouTube / Bilibili / VOD de livestream**.
2. **Choisir les plateformes cibles et le modèle** :
   - **TikTok / Instagram Reels / YouTube Shorts** : portrait 9:16 avec cadrage automatique, sous-titres animés et texte de couverture/publication. Activez ou désactivez les sous-titres ou l'outro de marque directement depuis l'écran d'import.
   - **YouTube paysage (16:9)** : conserve le cadrage grand écran avec titre, couverture et description prêts à publier.
3. **Cliquez sur « Générer les vidéos »** :
   - AutoClip transcrit, sélectionne les moments les plus forts, recadre, prépare les sous-titres/couvertures et rend les clips localement.
   - Prévisualisez chaque clip, ajustez les titres ou les points de coupe si nécessaire, et exportez directement dans votre dossier.

![Guide d'import de vidéo et de sélection des plateformes AutoClip](./images/quickstart/step3-import-output-en.gif)

![Aperçu des cartes de clips générés par AutoClip](./images/v1.6/en-05-result-card.jpg)

---

## Les 4 questions les plus fréquentes des nouveaux utilisateurs

1. **AutoClip est-il un site web en ligne ?**
   Non — c'est une application de bureau locale. Ne collez pas d'URL YouTube dans les Discussions GitHub ; téléchargez plutôt l'installateur depuis les [Releases](https://github.com/zhouxiaoka/autoclip/releases/latest).
2. **Pourquoi ai-je besoin d'une clé API ? AutoClip me facture-t-il ?**
   AutoClip est gratuit et open source. Vous payez directement le fournisseur de modèle choisi (ou exécutez Ollama localement pour 0 $). Nous ne facturons jamais la configuration ni d'abonnement.
3. **Que faire si une URL YouTube ne se télécharge pas ?**
   Certaines vidéos nécessitent des cookies de navigateur ou atteignent des limites régionales. Activez l'import de cookies du navigateur dans la boîte de dialogue d'URL, ou téléchargez le MP4 localement et glissez-le dans AutoClip.
4. **Besoin de plus d'aide ?**
   Consultez la [FAQ](./FAQ.fr.md) ou ouvrez une issue sur [GitHub Issues](https://github.com/zhouxiaoka/autoclip/issues/new/choose) avec votre version d'AutoClip et une capture d'écran.
