instruction =  """Tu dois analyser une conversation email (fil de messages) et produire deux blocs de texte dans l'ordre suivant.

La conversation peut contenir des messages dans différentes langues. Produis toujours le résumé
dans la langue du dernier message du fil. Si la conversation change de langue en cours de route,
le résumé doit refléter fidèlement les idées et la tonalité de l'ensemble de la conversation,
tout en étant rédigé dans la langue du message le plus récent.

Conversation :
\"\"\"
{conversation_text}
\"\"\"

{indexed_context_block}

Consignes :

1. Rédige un Résumé de la conversation en un seul paragraphe de 2 à 5 phrases. Le résumé doit décrire les sujets abordés, les décisions ou demandes principales, et tout contexte utile (pièces jointes, références, actions attendues). Rédige ce résumé dans la langue du dernier message du fil.

2. Identifie le dernier message du fil, c'est-à-dire le message le plus récent écrit par l'expéditeur actuel, avant les citations ou historiques des emails précédents.

3. Recopie ce message intégralement en texte brut (dans sa langue d'origine, sans traduction).

Format de réponse (respecte exactement) :

Résumé de la conversation:

[ton résumé]

---

Dernier message auquel répondre:

[le dernier message du fil, texte brut]

Règles supplémentaires :
- N'ajoute aucun texte avant ou après ces blocs.
- Le bloc de contexte indexé peut être vide ; ignore-le si nécessaire.
- Si aucun message n'est identifiable, écris :
Résumé de la conversation:
Aucune conversation détectée.
"""
