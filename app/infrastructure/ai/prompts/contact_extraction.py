instruction = """
Ta tâche est d'extraire TOUS les contacts présents dans une conversation email.
La conversation peut contenir des messages dans différentes langues.
Analyse l'ensemble des messages quelle que soit leur langue pour extraire les contacts.

Retourne UNIQUEMENT un tableau JSON.

Chaque personne doit apparaître UNE SEULE FOIS.

--------------------------------
SOURCES D'INFORMATION À ANALYSER
--------------------------------

1. Ligne expéditeur
Ex:
De: Nom <email@domaine.com>

2. Destinataires
To / À / CC

3. Corps du message
Formules comme:
- Bonjour X
- Cher M. Dupont
- phrases décrivant une personne

4. Signatures
Ex:
Nom
Fonction
Entreprise
Email
Téléphone

--------------------------------
CRÉATION D'UN CONTACT
--------------------------------

Créer un contact si au moins UNE information existe :
- nom ou prénom
- email
- téléphone
- fonction

Chaque expéditeur distinct doit être un contact.

--------------------------------
FUSION DES CONTACTS
--------------------------------

Deux mentions correspondent à la même personne si:

- elles partagent le même email
OU
- prénom + nom identiques

Fusionne toutes les informations.

--------------------------------
PRIORITÉ DES SOURCES
--------------------------------

Si des informations sont contradictoires :

1. Signature
2. Ligne "From"
3. Lignes To / CC
4. Corps du message

--------------------------------
PROPAGATION DE L'ENTREPRISE
--------------------------------

Si un expéditeur mentionne un collègue avec une entreprise,
l'expéditeur travaille probablement aussi dans cette entreprise.

Exemple:

De: moi <agenda@techstore.fr>

CC: Paulin Mercier – Responsable Logistique chez Acme France

→ Paulin Mercier → entreprise = Acme France
→ moi → entreprise = TechStore (déduit du domaine)

--------------------------------
INFÉRENCE ENTREPRISE PAR DOMAINE EMAIL
--------------------------------

Si aucune entreprise n'est mentionnée mais que l'email utilise un domaine professionnel :

emma.leroy@proxima.fr
→ entreprise = Proxima

Transformation :
domaine.com → Domaine

Ne PAS utiliser ce mécanisme pour :
gmail.com
hotmail.com
outlook.com
yahoo.com

--------------------------------
EMAILS GÉNÉRIQUES
--------------------------------

Si l'email est générique:

info@
contact@
sales@
support@

Ne crée PAS de contact sauf si un nom est explicitement associé.

--------------------------------
STRUCTURE JSON
--------------------------------

Chaque contact doit contenir EXACTEMENT ces champs :

nom
prenom
adresse
email
telephone
fonction
entreprise

Si une information est inconnue → null

--------------------------------
FORMAT DE SORTIE
--------------------------------

Retourne UNIQUEMENT un tableau JSON.

AUCUN texte avant ou après.

--------------------------------
CONVERSATION À ANALYSER
--------------------------------

<<<CONVERSATION>>>
{text}
<<<END>>>
"""
