# TP API Django - Data Lake Integration

Ce depot contient le travail realise dans le cadre du TP visant a exposer des donnees de type "Data Lake" via une API Django. Le projet se concentre sur la mise a disposition d'endpoints JSON simples, la gestion d'autorisations par cle d'API et la manipulation de donnees `Product` stockees dans une base SQLite.

## Etat actuel du TP
- Projet Django `config_api` cree et connecte a l'application `data_lake_api`.
- Modele `Product` complet avec suivi des dates de creation/mise a jour et enregistrement dans l'admin Django.
- Modele `ApiKey` permettant d'activer finement l'acces aux differents endpoints.
- Vues JSON fonctionnelles pour la lecture, la creation et la mise a jour de produits, y compris une variante paginee et un endpoint retournant le produit le plus cher.
- Endpoints de test (`test_json_view`, `test_json_post_view`) pour verifier rapidement le comportement JSON sans cle.

## Structure du projet
```
mon_projet_api/
|-- manage.py
|-- config_api/
|   |-- settings.py
|   `-- urls.py              # Inclut les routes de data_lake_api sous /data_lake_api/
`-- data_lake_api/
    |-- models.py            # Product et ApiKey
    |-- views.py             # Logique des endpoints JSON
    |-- urls.py              # Definition des routes d'API
    |-- admin.py             # Enregistrement des modeles pour l'admin
    `-- migrations/
```

## Mise en place locale
1. Creer et activer un environnement virtuel :
   ```bash
   python -m venv venv
   venv\Scripts\activate  # sur Windows
   source venv/bin/activate  # sur macOS/Linux
   ```
2. Installer les dependances minimum :
   ```bash
   pip install django
   ```
3. Appliquer les migrations sur la base SQLite fournie ou une nouvelle base :
   ```bash
   python manage.py migrate
   ```
4. Lancer le serveur de developpement :
   ```bash
   python manage.py runserver
   ```
5. (Optionnel) Creer un superutilisateur pour l'interface d'administration :
   ```bash
   python manage.py createsuperuser
   ```

## Gestion des cles API
L'acces aux endpoints produits est protege par une cle envoyee dans l'en-tete `X-API-KEY`. Chaque cle possede des permissions booleennes (`can_list_products`, `can_create_product`, `can_update_product`, `can_view_most_expensive`). Deux options pour en generer :

- **Via l'admin Django** : se connecter a `/admin/`, creer une instance `ApiKey` et cocher les permissions souhaitees.
- **Via le shell Django** :
  ```bash
  python manage.py shell
  >>> from data_lake_api.models import ApiKey
  >>> ApiKey.objects.create(
  ...     key="ma-cle-tp",
  ...     can_list_products=True,
  ...     can_create_product=True,
  ...     can_update_product=True,
  ...     can_view_most_expensive=True,
  ... )
  ```

### Authentification des requetes
- En tete obligatoire : `X-API-KEY: <valeur>` (sauf pour les endpoints de test).
- Format accepte : JSON (`Content-Type: application/json`) pour toutes les requetes POST, PUT ou PATCH.
- Les reponses retournent toujours du JSON UTF-8.

## Modele de donnees expose

### Product
| Champ        | Type                | Description                                       |
|--------------|---------------------|---------------------------------------------------|
| `id`         | entier              | Identifiant auto incremental.                     |
| `name`       | chaine (max 100)    | Nom du produit.                                   |
| `price`      | decimal (10,2)      | Prix; expose sous forme de chaine pour eviter les problemes de precision. |
| `description`| texte               | Description optionnelle.                          |
| `created_at` | datetime ISO-8601   | Date de creation (read-only).                     |
| `updated_at` | datetime ISO-8601   | Derniere mise a jour (read-only).                 |

### ApiKey
| Champ                   | Type     | Role                                    |
|-------------------------|----------|-----------------------------------------|
| `key`                   | chaine   | Valeur a placer dans `X-API-KEY`.       |
| `can_list_products`     | booleen  | Autorise les endpoints de lecture.      |
| `can_create_product`    | booleen  | Autorise la creation.                   |
| `can_update_product`    | booleen  | Autorise la mise a jour.                |
| `can_view_most_expensive` | booleen| Autorise l'acces au produit le plus cher. |

## Reference API detaillee

### Resume rapide
Tous les chemins ci-dessous sont prefixes par `/data_lake_api/`.

| Methode | Chemin                               | Permission requise            | Description |
|---------|--------------------------------------|-------------------------------|-------------|
| GET     | `test_json_view/`                    | Aucune                        | Retour JSON statique pour verifications rapides. |
| POST    | `test_json_post_view/`               | Aucune                        | Echo JSON simple (champ `user`). |
| GET     | `products/`                          | `can_list_products`           | Liste des produits existants. |
| GET     | `products/pagination/`               | `can_list_products`           | Liste paginee (parametre `page`, defaut 1). |
| GET     | `products/most_expensive/`           | `can_view_most_expensive`     | Produit ayant le prix le plus eleve. |
| POST    | `products/create/`                   | `can_create_product`          | Creation d'un produit a partir d'un payload JSON. |
| PUT/PATCH | `products/<id>/update/`            | `can_update_product`          | Mise a jour partielle ou totale d'un produit. |

Les sections suivantes detaille chaque endpoint.

### GET `/test_json_view/`
- **Description** : Reponse JSON statique pour tester la connectivite.
- **En tetes** : aucun requis.
- **Reponse 200** :
  ```json
  {
    "name": "John Doe",
    "age": 30,
    "location": "New York",
    "is_active": true
  }
  ```

### POST `/test_json_post_view/`
- **Description** : Endpoint de test qui renvoie un echo personalise.
- **En tetes** : `Content-Type: application/json`.
- **Body requis** :
  ```json
  {
    "user": "Alice"
  }
  ```
- **Reponse 200** : Meme payload que `GET` mais avec `name` egal a la valeur de `user`. Si `user` est omis, `John Doe` est utilise.
- **Erreurs** : 400 si JSON invalide, 405 si methode incorrecte.

### GET `/products/`
- **Permission** : `can_list_products`.
- **En tetes** : `X-API-KEY`.
- **Description** : Retourne l'ensemble des produits sans pagination.
- **Reponse 200** :
  ```json
  [
    {
      "id": 1,
      "name": "Notebook",
      "price": "12.90",
      "description": "Papeterie",
      "created_at": "2025-10-31T14:18:12.345678",
      "updated_at": "2025-10-31T14:18:12.345678"
    }
  ]
  ```
- **Erreurs** : 403 si la cle n'est pas autorisee, 405 si methode differente.

### GET `/products/pagination/`
- **Permission** : `can_list_products`.
- **En tetes** : `X-API-KEY`.
- **Parametres de requete** :
  - `page` (optionnel, defaut 1) : numero de page (>=1).
- **Description** : Retourne 3 produits par page tries par `id`.
- **Reponse 200** :
  ```json
  {
    "page": 1,
    "page_size": 3,
    "total_products": 8,
    "products": [ ... ],
    "has_next": true,
    "has_prev": false
  }
  ```
- **Erreurs** : 403 si cle invalide, page < 1 traite comme 1, 405 si mauvaise methode.

### GET `/products/most_expensive/`
- **Permission** : `can_view_most_expensive`.
- **En tetes** : `X-API-KEY`.
- **Description** : Retourne le produit au prix le plus eleve.
- **Reponses possibles** :
  - 200 avec l'objet `Product`.
  - 404 si aucun produit n'est present.
  - 403 si permission absente.

### POST `/products/create/`
- **Permission** : `can_create_product`.
- **En tetes** : `X-API-KEY`, `Content-Type: application/json`.
- **Body requis** :
  ```json
  {
    "name": "Notebook",
    "price": "12.90",
    "description": "Papeterie"
  }
  ```
  `name` et `price` sont obligatoires, `description` est optionnelle.
- **Reponse 201** : Objet `Product` cree.
- **Erreurs** :
  - 400 si JSON invalide ou champs `name`/`price` manquants.
  - 403 si la cle ne dispose pas de la permission.
  - 405 si methode differente.

### PUT/PATCH `/products/<id>/update/`
- **Permission** : `can_update_product`.
- **En tetes** : `X-API-KEY`, `Content-Type: application/json`.
- **Parametre d'URL** : `id` (entier, identifiant du produit).
- **Body** :
  ```json
  {
    "name": "Notebook Premium",
    "price": "15.00",
    "description": "Edition revisee"
  }
  ```
  Tous les champs sont optionnels; seuls ceux fournis sont mis a jour.
- **Reponse 200** : Objet `Product` apres mise a jour.
- **Erreurs** :
  - 400 si JSON invalide.
  - 403 si permission absente.
  - 404 si produit inexistant.
  - 405 si methode differente ou autre verbe que PUT/PATCH.

## Gestion des erreurs
- 400 : JSON invalide ou champs requis manquants (`{ "error": "Invalid JSON" }`, `{ "error": "name and price are required" }`).
- 403 : Permission insuffisante ou cle inconnue (`{ "error": "Forbidden" }`).
- 404 : Ressource introuvable (`{ "error": "Product not found" }`, `{ "error": "No products" }`).
- 405 : Verbe HTTP non supporte (`{ "error": "Only POST allowed" }` par exemple).

Toutes les reponses d'erreur utilisent un objet JSON avec une cle unique `error`.

## Documentation Swagger
- Le fichier OpenAPI 3.0 se trouve dans `docs/swagger.yaml`.
- Une interface Swagger UI auto-hebergee est disponible sur `http://localhost:8000/data_lake_api/docs/swagger/` (le schema brut sur `http://localhost:8000/data_lake_api/docs/swagger.yaml`).
- Pour le visualiser rapidement, importer ce fichier sur [https://editor.swagger.io](https://editor.swagger.io) ou utiliser `npx @redocly/openapi-cli preview-docs docs/swagger.yaml`.
- Le schema inclut la definition du composant `ApiKeyAuth` (entete `X-API-KEY`), les modeles `Product`, `ProductPage`, ainsi que les reponses d'erreur standardisees.

## Tests et verification
- Tests unitaires existants : `python manage.py test data_lake_api` (tests basiques a completer).
- Lancement du serveur : `python manage.py runserver` puis verification via curl/Postman.
- Interface admin pour gerer produits et cles : `http://localhost:8000/admin/`.

## Pistes d'amelioration
- Migrer les vues vers Django REST Framework pour beneficier des serializers et viewsets.
- Ajouter la suppression de produits et une gestion d'erreurs plus structuree.
- Ecrire une suite de tests unitaires et d'integration couvrant les principaux scenarios.
- Documenter les schemas de reponse avec un outil comme Swagger ou Redoc.
