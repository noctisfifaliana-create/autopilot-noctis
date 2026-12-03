# Politique de confidentialité AutoClip

*[English version →](./PRIVACY.en.md) · [中文版 →](./PRIVACY.md)*

**Date d'entrée en vigueur : 3 juin 2026**
**Dernière mise à jour : 9 octobre 2026**

> ⚠️ Ceci est un modèle de projet. Faites relire le document par un conseil juridique avant publication (voir « Clauses nécessitant une revue juridique » à la fin).

AutoClip (« le Logiciel », « nous ») est un outil de découpage vidéo de bureau **local-first**. Nous prenons votre vie privée au sérieux. Cette politique explique quelles informations nous collectons, comment nous les utilisons, les stockons et les protégeons, ainsi que les droits dont vous disposez.

Cette politique est rédigée en référence à la loi chinoise sur la protection des informations personnelles (PIPL), à la loi sur la cybersécurité et à la loi sur la sécurité des données. Pour les utilisateurs d'autres régions, voir « Transferts internationaux » et les notes de conformité ci-dessous.

---

## 1. Principe fondamental : local-first

- **Le découpage et le rendu restent sur votre appareil.** Les vidéos, l'audio et les fichiers de projet restent sur votre machine et ne sont pas téléversés sur nos serveurs.
- Lorsque vous choisissez un modèle cloud, ces données vont directement au fournisseur, sans passer par nos serveurs. La voie des sous-titres envoie les sous-titres ou le texte concernés. Si vous activez explicitement un modèle visuel cloud, des images échantillonnées et le texte nécessaire sont également envoyés. Les frais dépendent de ce fournisseur.
- **Les clés API tierces que vous configurez** (Qwen, OpenAI, Gemini, DeepSeek, Doubao Seed, Kimi, GLM, Grok) **sont stockées uniquement sur votre appareil**, jamais téléversées, et n'apparaissent jamais dans les données d'analyse. Ollama / LM Studio s'exécutent comme services locaux.
- Nous **ne collectons pas** votre nom, votre numéro de téléphone ni vos pièces d'identité. Une adresse e-mail n'est reçue que si vous en saisissez une dans un retour, et elle n'est pas publiée sur la publication GitHub publique.

---

## 2. Informations que nous collectons

### 2.1 Analyse d'usage anonyme (actuellement activée)

Pour comprendre comment les fonctionnalités sont utilisées, détecter et corriger les problèmes, et améliorer le produit, le Logiciel collecte des données d'usage **anonymes** via **PostHog**. Ces données **n'incluent pas** le contenu de vos vidéos, le texte des sous-titres/transcriptions, le contenu des fichiers ni les clés API.

| Catégorie | Détails | Finalité |
|----------|---------|---------|
| Appareil et environnement | Type de système d'exploitation, architecture du processeur, version de l'application, langue du système | Compatibilité et dépannage |
| Comportement d'usage | Événements tels que le lancement de l'application, les vues de page, l'import de vidéo, l'export de clip, l'enregistrement des réglages | Mesurer l'usage des fonctionnalités et la conversion |
| Résultats | Succès/échec du traitement, étape en échec et code d'erreur | Améliorer la stabilité |
| Identifiant anonyme | Un ID d'appareil généré aléatoirement (stocké localement, non lié à votre identité réelle) | Distinguer les appareils, calculer la rétention |

| Corrélation de workflow | Jetons aléatoires générés indépendamment pour le flux, l'opération, la tentative et l'artefact ; catégorie d'échantillon/de média utilisateur ; résultats et comptes énumérés de configuration, de test de connexion, de section de réglages et de cadrage | Relier les étapes et les résultats et distinguer l'usage d'échantillons ; les ID de projet/tâche internes, noms de modèles, adresses et contenus ne sont pas envoyés |

Les correspondances de corrélation locales conservent jusqu'à 500 projets actifs sur 35 jours et 100 jetons d'artefact par projet ; la désactivation de l'analyse les efface. Les fichiers de projet du Studio conservent aussi jusqu'à 100 reçus d'exécution compacts pour la récupération d'état, sans contenu vidéo ni prompt. Ce sont des données de projet locales, non supprimées par la désactivation de l'analyse.

- **Anonymat** : nous utilisons un identifiant d'appareil généré aléatoirement et ne construisons pas de profils utilisateurs identifiables.
- **Destinataire** : PostHog Inc., avec des données stockées sur ses serveurs aux **États-Unis** (voir section 6, « Transferts internationaux »).
- **Mise en mémoire tampon locale** : les événements sont regroupés localement avant envoi ; les problèmes réseau n'affectent pas l'usage normal du Logiciel.
- **Indicateurs de fonctionnalité** : le Logiciel ne demande des valeurs d'indicateur booléennes ou énumérées à PostHog que lorsque l'analyse d'usage anonyme est active, afin de décider si une interface non entièrement déployée doit être affichée. La désactivation de l'analyse n'envoie aucune demande d'indicateur, et chaque nouvelle fonctionnalité reste désactivée par défaut dans sa compilation. Les valeurs d'indicateur n'incluent ni vidéo, ni sous-titres, ni clés. Les remplacements d'expérience restent sur cet ordinateur et n'apparaissent que dans les réglages d'une compilation de développement. Les compilations de version n'affichent pas cette section.

### 2.2 Rapports de plantage (facultatif, activé par défaut)

Pour corriger les plantages, le Logiciel peut envoyer des traces de pile via **Sentry** lorsqu'un DSN est configuré à la compilation et que vous n'avez pas désactivé **Rapports de plantage** dans Réglages → Application. Cela **n'inclut pas** le contenu vidéo, les transcriptions ni les clés API. `send_default_pii` est désactivé. Le client ne définit pas explicitement d'identifiant utilisateur ni de champ IP ; le destinataire peut toutefois obtenir des informations sur la source de connexion et en déduire une région approximative.

### 2.3 Informations que vous fournissez

- **Retour dans l'application** : lorsque vous appuyez sur Envoyer, la note, sa catégorie, le contact facultatif, ainsi que la version de l'application, le système d'exploitation, l'architecture, le nom du modèle, l'étape en échec et un court résumé d'erreur vont d'abord à **PostHog**, puis nous publions la note sur GitHub : les problèmes deviennent des Issues, les idées ou autres notes deviennent des Discussions. Une adresse e-mail facultative reste dans la boîte de réception des mainteneurs et n'est pas placée sur la publication publique. Il s'agit d'un envoi que vous effectuez volontairement, non d'une collecte silencieuse ; l'envoi ne dépend pas de l'interrupteur d'analyse anonyme. Le contenu vidéo, les sous-titres et les clés API ne sont pas inclus ; tout texte ressemblant à une clé dans un résumé d'erreur est masqué avant l'envoi.
- **Comptes/cookies de plateformes tierces** : si vous utilisez les fonctions de téléchargement ou de téléversement pour des plateformes comme Bilibili ou YouTube, les identifiants concernés (cookies, etc.) sont **stockés uniquement sur votre appareil** pour exécuter les actions que vous initiez. Nous ne les collectons ni ne les téléversons.

### 2.4 Informations que nous ne collectons pas

- Le contenu vidéo/audio d'origine (nos serveurs ne le reçoivent pas ; un modèle visuel cloud que vous activez reçoit des images échantillonnées)
- Le texte des sous-titres ou transcriptions (nos serveurs ne le reçoivent pas ; la voie des sous-titres envoie les sous-titres ou le texte concernés au fournisseur choisi)
- Les clés API tierces en clair
- Le nom, le numéro de téléphone, la géolocalisation, les pièces d'identité ou autres informations personnellement identifiantes. Une adresse e-mail n'est collectée que si vous la saisissez dans un retour, et elle n'est pas publiée sur GitHub

« Nous ne collectons pas » désigne AutoClip et nos serveurs. Le fournisseur cloud que vous configurez reçoit les sous-titres ou le texte nécessaires à cette voie, ou des images échantillonnées et le texte nécessaire.

---

## 3. Comment nous utilisons les informations

Nous utilisons les données anonymes ci-dessus uniquement pour :

1. Mesurer l'usage des fonctionnalités et les entonnoirs produit (par exemple la conversion import-vers-export) ;
2. Détecter et corriger les défauts, et améliorer la stabilité et les performances ;
3. Évaluer l'impact des changements et planifier la direction du produit.

Nous **n'utilisons pas** ces données à des fins publicitaires et nous **ne vendons** aucune de vos informations.

---

## 4. Vos choix et vos droits

### 4.1 Désactiver l'analyse d'usage

Vous pouvez désactiver « Analyse d'usage anonyme » à tout moment dans **Réglages → Application**. Une fois désactivée, le Logiciel **cesse immédiatement d'envoyer l'analyse d'usage** et cesse aussi de demander des indicateurs de fonctionnalité. Ce réglage persiste entre les redémarrages. La désactivation de l'analyse ne bloque pas un envoi explicite de retour.

### 4.2 Vos droits légaux

Le cas échéant (par exemple au titre de la PIPL), vous avez le droit de :

- Être informé, accéder et obtenir une copie ;
- Corriger et compléter ;
- Supprimer ;
- Retirer votre consentement (c'est-à-dire désactiver l'interrupteur d'analyse) ;
- Vous désinscrire (applicable une fois les fonctionnalités de compte lancées).

Pour exercer ces droits ou déposer une réclamation, contactez-nous avec les coordonnées ci-dessous.

---

## 5. Stockage et conservation des données

- **Données locales** (projets, vidéos, sous-titres, réglages, clés) : stockées sur votre appareil et entièrement sous votre contrôle ; la suppression d'un projet supprime ses données. La désinstallation conserve ces données par défaut afin qu'une réinstallation puisse les reprendre :
  - Windows : cochez « Also delete my AutoClip data (projects, settings, API keys) » dans le désinstalleur pour supprimer aussi `%APPDATA%\AutoClip` et les données WebView de l'application (`%APPDATA%\com.autoclip.desktop`, `%LOCALAPPDATA%\com.autoclip.desktop`) ; la case est décochée par défaut. Une désinstallation silencieuse ne supprime ces répertoires que si `/DELETEAPPDATA` est explicitement passé ; les mises à niveau ne les suppriment jamais.
  - macOS / Linux : supprimez manuellement le répertoire de données `~/Library/Application Support/AutoClip` ou `~/.local/share/AutoClip`.
- **Données d'analyse anonymes** : stockées par PostHog, conservées selon notre politique de rétention (par défaut pas plus de **12 mois**), après quoi elles sont automatiquement supprimées ou anonymisées.

---

## 6. Transferts internationaux

Les données d'analyse d'usage anonymes sont stockées par PostHog sur des serveurs aux **États-Unis**, ce qui peut impliquer un transfert de données hors de Chine continentale. Nous limitons les données transférées à des informations anonymes et non identifiantes. **[Point de revue juridique : la base légale du transfert transfrontalier (consentement séparé / contrat standard / évaluation de sécurité) doit être confirmée au titre du chapitre III de la PIPL. Pour les utilisateurs de l'UE/du Royaume-Uni, un mécanisme de transfert RGPD approprié doit être évalué.]**

---

## 7. Services tiers

| Service | Fournisseur | Finalité | Politique de confidentialité |
|---------|----------|---------|----------------|
| Analyse produit | PostHog Inc. | Analyse d'usage anonyme | https://posthog.com/privacy |
| Modèles IA tiers (que vous configurez) | Qwen, OpenAI, Gemini, DeepSeek, Doubao Seed, Kimi, GLM, Grok ; Ollama / LM Studio en local | La voie cloud des sous-titres envoie les sous-titres ou le texte. La voie visuelle cloud envoie des images échantillonnées et le texte nécessaire. Les préréglages locaux restent sur l'appareil. Les clés restent sur votre appareil ; vous appelez le fournisseur directement | Voir la politique de chaque fournisseur |
| Plateformes vidéo (que vous utilisez) | Bilibili / YouTube, etc. | Téléchargements/téléversements que vous initiez | Voir la politique de chaque plateforme |

Lorsque vous appelez directement des services IA tiers dans le Logiciel, les flux de données et les règles de confidentialité résultants sont régis par la politique de confidentialité de ce fournisseur. Nous ne relayons ni ne conservons ces sous-titres, ce texte ou ces images échantillonnées. Notre propre proxy de modèles cloud n'est toujours pas activé ; voir section 10.

---

## 8. Confidentialité des enfants

Le Logiciel est destiné à des utilisateurs professionnels adultes et **ne s'adresse pas aux enfants de moins de 14 ans**. Nous ne collectons pas sciemment d'informations personnelles concernant des enfants.

---

## 9. Mesures de sécurité

Nous appliquons des mesures techniques et organisationnelles raisonnables pour protéger les données, notamment le chiffrement du transport (HTTPS), la minimisation des données, l'anonymisation et la conservation des clés sur l'appareil. Cependant, comprenez qu'aucune méthode de transmission sur Internet n'est totalement sûre.

---

## 10. Fonctionnalités prévues (pas encore activées)

Les éléments suivants figurent sur notre feuille de route produit et **ne sont pas actuellement actifs et ne collectent aucune donnée associée**. Avant leur mise en service, nous mettrons à jour cette politique, vous en informerons clairement et **obtiendrons votre consentement séparé** lorsque des informations personnelles sont concernées :

- **Comptes** : inscription/connexion facultative à l'avenir pour synchroniser les réglages, les quotas d'usage, etc. Cela collecterait les informations de compte nécessaires.
- **Proxy LLM cloud** : à l'avenir, si vous choisissez d'utiliser notre proxy de modèles hébergé, **le texte de vos sous-titres/transcriptions serait transmis via nos serveurs proxy** pour le traitement IA. C'est facultatif ; tant qu'il n'est pas activé, le texte ne quitte jamais votre appareil.
- **Paiements et mesure** : nous pourrions introduire des rechargements, des abonnements, etc., en traitant les informations de transaction via des canaux de paiement conformes.

---

## 11. Mises à jour de la politique

Lorsque nos pratiques en matière de données changent, nous mettrons à jour cette politique et réviserons la date de « Dernière mise à jour ». Les changements importants seront communiqués par des moyens tels que des notifications dans l'application.

---

## 12. Nous contacter

Pour toute question, commentaire ou réclamation concernant cette politique de confidentialité ou notre traitement des informations personnelles, contactez :

- E-mail : **christine95zhouye@gmail.com**
- Site web : **https://zhouxiaoka.github.io/autoclip_intro/**

---

---

## Liste de contrôle de conformité

| Réglementation | Statut | Notes |
|-----------|--------|-------|
| PIPL (Chine) | ⚠️ Partiel | Données actuellement anonymes ; voie transfrontalière et consentement séparé en attente de revue juridique |
| Loi sur la sécurité des données / loi sur la cybersécurité | ✅ Largement conforme | Local-first, minimisation des données |
| RGPD (si des utilisateurs de l'UE sont servis) | ⚠️ À évaluer | Actuellement région PostHog États-Unis ; l'expansion UE nécessite une base légale et une région UE |
| CCPA (si des utilisateurs de Californie sont servis) | ⚠️ À évaluer | À évaluer avant une version à l'étranger |
| COPPA / enfants | ✅ N/A | Ne s'adresse pas aux enfants |

## Clauses nécessitant une revue juridique

| Clause | Pourquoi | Priorité |
|--------|-----|----------|
| Section 6 — Transfert transfrontalier (PostHog États-Unis) | La PIPL exige une base légale claire (consentement séparé / contrat standard / évaluation de sécurité) | Élevée |
| Qualification « anonyme » | La question de savoir si l'ID d'appareil + les données comportementales constituent des informations personnelles identifiables détermine si un consentement séparé est requis | Élevée |
| Section 5 — Durée de conservation | Confirmer la durée de conservation précise | Moyenne |
| Section 10 — Fonctionnalités prévues (proxy cloud traitant le texte utilisateur) | Doit être réécrite en conditions formelles avec consentement séparé avant le lancement | Moyenne (avant activation) |
| Version à l'étranger (RGPD/CCPA) | Ajouter les sections correspondantes avant de s'étendre aux marchés étrangers | Faible (selon la phase 3 de la feuille de route) |

## Liste de contrôle de mise en œuvre

- [x] Renseigner l'e-mail de contact, le site web et la durée de conservation
- [ ] Revue juridique du transfert transfrontalier et de la voie du « consentement séparé »
- [ ] Afficher l'entrée de la politique de confidentialité / l'invite de consentement au premier lancement
- [ ] Publier la même politique sur le site web et maintenir les versions cohérentes
- [ ] Ajouter un lien vers cette politique à côté de l'interrupteur « Confidentialité et données » dans les Réglages
- [ ] Configurer la politique de rétention de données PostHog pour correspondre à la section 5
- [ ] Mettre à jour cette politique et relancer le consentement avant de lancer les comptes / le proxy cloud / les paiements
