# salon_management — Membre 2 (Python / ORM)

Module Odoo 19 Community pour la logique métier du salon.

## Modèles
- `salon.employee` : employés
- `salon.service` : services, durée et prix
- `salon.resource` : salles et équipements
- `salon.appointment` : rendez-vous, client, employé, service, ressources et statut

## Règles métier
- Référence automatique des rendez-vous via la séquence Odoo `salon.appointment`.
- Calcul automatique de l'heure de fin à partir de la durée du service.
- Contrôle des chevauchements pour un même employé.
- Contrôle des chevauchements pour une même salle / un même équipement.
- Actions pour confirmer, annuler et terminer un rendez-vous.

## Installation
1. Copier le dossier `salon_management` dans `custom_addons/`.
2. Vérifier que le chemin `/mnt/extra-addons` est déclaré dans la configuration Odoo.
3. Redémarrer Odoo.
4. Activer le mode développeur, mettre à jour la liste des applications et installer **Salon Management**.

## Limite de périmètre
Ce livrable couvre la partie Python/ORM et les droits d'accès de base (Membre 2).
Les menus, formulaires, listes et vues XML sont à réaliser par le Membre 3.
Le workflow n8n/API est à réaliser par le Membre 4.

## Note technique
Le module utilise les utilisateurs internes Odoo (`base.group_user`) pour les droits CRUD.
Les règles de sécurité fines par rôle (employé, manager, client portail) et l'intégration avec
`res.partner` / `calendar.event` peuvent être ajoutées selon les décisions de l'équipe.

## Tests
The module includes six automated tests covering appointment references, end datetime calculation, employee and resource availability, cancelled appointments, and appointment state actions.
