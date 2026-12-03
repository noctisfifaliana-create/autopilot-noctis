# Déploiement et dépannage Docker

[简体中文](DOCKER.md) · [English](DOCKER.en.md) · [README](../README.md) · [FAQ](FAQ.fr.md)

Utilisez Docker pour Linux, Mac Intel, les serveurs ou une interface web. Installez Docker et Docker Compose v2 ; les commandes utilisent `docker compose`. Prévoyez de l'espace disque supplémentaire pour les images, les modèles, les caches et les exports.

## Premier démarrage

```bash
git clone https://github.com/zhouxiaoka/autoclip.git
cd autoclip
cp env.example .env
```

Modifiez `.env` pour définir `LLM_PROVIDER`, `API_MODEL_NAME` et la clé API du fournisseur. Vous pouvez aussi les configurer dans les Réglages web après le démarrage. Exemple :

```dotenv
LLM_PROVIDER=dashscope
API_MODEL_NAME=qwen-plus
API_DASHSCOPE_API_KEY=your_api_key
```

La disponibilité des modèles dépend de votre fournisseur et de votre compte. Les réglages de modèle enregistrés dans l'application peuvent primer sur les variables d'environnement. Testez la connexion et enregistrez après avoir changé de fournisseur.

```bash
mkdir -p data logs uploads
docker compose build
docker compose run --rm --no-deps --user root --entrypoint sh autoclip -c 'chown -R autoclip:autoclip /app/data /app/logs /app/uploads'
docker compose up -d
docker compose ps
```

La commande de propriété rend les trois montages bind du projet inscriptibles par l'utilisateur `autoclip` de l'image, en particulier sous Linux. Elle modifie la propriété de ces répertoires et de leur contenu ; utilisez des répertoires vides pour un nouveau déploiement. Des permissions `777` accessibles à tous ne sont pas nécessaires.

| Point d'entrée | Adresse par défaut |
| --- | --- |
| Interface web | [http://localhost:3000](http://localhost:3000) |
| Documentation de l'API | [http://localhost:8000/docs](http://localhost:8000/docs) |
| Contrôle de santé | [http://localhost:8000/api/v1/health/](http://localhost:8000/api/v1/health/) |
| Moniteur de tâches Flower | [http://localhost:5555](http://localhost:5555) |

La pile par défaut démarre l'application, Redis, Celery Worker, Celery Beat et Flower. Elle est destinée à un usage local ou sur un réseau de confiance. Un hébergement public nécessite des contrôles d'accès et un isolement réseau ; n'exposez pas Redis ou Flower directement à Internet.

## Modèles et sous-titres

Voir [env.example](../env.example) et [docker-compose.yml](../docker-compose.yml) pour les variables de fournisseur prises en charge. La configuration des modèles peut être enregistrée via les Réglages web ; les variables d'environnement ne sont pas la seule option.

Démarrez les services de modèles locaux sur l'hôte. Exemple pour Ollama sur l'hôte avec Docker Desktop :

```dotenv
LLM_PROVIDER=ollama
OPENAI_BASE_URL=http://host.docker.internal:11434/v1
API_MODEL_NAME=qwen2.5:7b
```

Linux Docker Engine peut nécessiter ceci sous les services `autoclip` et `celery-worker` :

```yaml
extra_hosts:
  - "host.docker.internal:host-gateway"
```

Résoudre le nom d'hôte ne suffit pas : le service de modèle doit écouter sur une interface joignable depuis le conteneur, et le pare-feu doit autoriser la connexion. Le `localhost` du conteneur ne désigne pas votre hôte. Après une modification de l'environnement ou de Compose, exécutez `docker compose up -d` pour recréer les conteneurs concernés. Mettez également à jour toute ancienne adresse enregistrée dans les Réglages.

Les vidéos sans sous-titres nécessitent des composants vocaux et des fichiers de modèle. La configuration initiale peut prendre du temps ; commencez par une vidéo locale avec un SRT pour vérifier le pipeline. Voir le [guide d'installation](USER_INSTALLATION_GUIDE.fr.md).

## Dépannage

```bash
docker compose ps
docker compose logs --tail=100 autoclip celery-worker
curl -f http://localhost:8000/api/v1/health/
```

| Symptôme | À vérifier |
| --- | --- |
| Page web indisponible | État du conteneur de l'application et conflits de ports sur 3000 / 8000 |
| Tâches restant en file | Santé du worker et de Redis ; conservez les arguments de file dédiée du fichier Compose fourni |
| Permission refusée / base de données en lecture seule | Droit d'écriture du conteneur sur `data/`, `logs/` et `uploads/` |
| Test de modèle en échec | Fournisseur, modèle, clé, URL de base enregistrée et accès du conteneur aux services de modèles locaux |
| Aucun clip généré | Vérifications des sous-titres, de l'analyse, du scoring et de l'export dans la [FAQ](FAQ.fr.md) |

Pour changer un port hôte, modifiez uniquement la partie gauche du mappage, par exemple `"3001:3000"`, puis visitez le nouveau port hôte. Ne supprimez pas la base de données pour corriger un problème de démarrage.

## Données et sauvegardes

Le fichier Compose fourni utilise des montages bind, et non un volume de données vidéo nommé `autoclip_data` :

| Hôte | Conteneur | Contenu |
| --- | --- | --- |
| `./data` | `/app/data` | Base de données, projets, réglages et données associées |
| `./logs` | `/app/logs` | Journaux |
| `./uploads` | `/app/uploads` | Fichiers téléversés |

`redis_data` stocke les données Redis ; ce n'est pas une sauvegarde de projet. Attendez la fin des tâches actives, arrêtez les services et sauvegardez les trois répertoires ainsi que `.env` :

```bash
docker compose stop
tar -czf "../autoclip-backup-$(date +%Y%m%d-%H%M%S).tar.gz" data logs uploads .env
docker compose start
```

Les sauvegardes contiennent des vidéos et des réglages pouvant inclure des clés. Stockez-les en lieu sûr. Avant une restauration, arrêtez les services et conservez une copie des répertoires actuels, puis restaurez et vérifiez la propriété. N'écrasez jamais votre seule copie.

## Mise à jour et arrêt

Sauvegardez, mettez à jour les sources et reconstruisez. Vérifiez `git status` et résolvez d'abord les modifications locales ; ne les écrasez pas de force.

```bash
git pull --ff-only
docker compose up -d --build
```

Utilisez `docker compose stop` pour mettre les services en pause ou `docker compose down` pour supprimer les conteneurs tout en conservant les données des montages bind. Les redémarrages courants n'ont pas besoin de `--volumes`.

## Mode développement

La [pile de développement](../docker/docker-compose.dev.yml) est destinée au développement des sources et peut utiliser les mêmes ports que la production. Ne lancez pas les deux en même temps :

```bash
docker compose -f docker-compose.dev.yml up -d --build
docker compose -f docker-compose.dev.yml logs -f
```

Voir la [FAQ](FAQ.fr.md) pour plus de dépannage et les [Releases](https://github.com/zhouxiaoka/autoclip/releases) pour les changements de version.
