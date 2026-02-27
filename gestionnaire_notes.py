# gestionnaire_notes.py

# Liste pour stocker les élèves
# Chaque élève est un dictionnaire avec clés: nom, prenom, notes
eleves = []


def afficher_menu():
    """Affiche le menu principal"""
    print("\n" + "=" * 40)
    print("     GESTIONNAIRE DE NOTES")
    print("=" * 40)
    print("1. Ajouter un élève")
    print("2. Ajouter une note à un élève")
    print("3. Calculer la moyenne d'un élève")
    print("4. Afficher tous les élèves avec leur moyenne")
    print("5. Supprimer un élève")
    print("6. Quitter")
    print("=" * 40)


def trouver_eleve(nom, prenom):
    """Recherche un élève par son nom et prénom"""
    for eleve in eleves:
        if eleve["nom"].lower() == nom.lower() and eleve["prenom"].lower() == prenom.lower():
            return eleve
    return None


def ajouter_eleve():
    """Ajoute un nouvel élève"""
    print("\n--- Ajouter un élève ---")
    nom = input("Nom de l'élève : ").strip()
    prenom = input("Prénom de l'élève : ").strip()

    if nom and prenom:
        # Créer un nouveau dictionnaire pour l'élève
        nouvel_eleve = {
            "nom": nom,
            "prenom": prenom,
            "notes": []  # Liste vide pour les notes
        }
        eleves.append(nouvel_eleve)
        print(f"Élève {prenom} {nom} ajouté avec succès!")
        return True
    else:
        print("Erreur : le nom et le prénom ne peuvent pas être vides")
        return False


def ajouter_note_eleve():
    """Ajoute une note à un élève existant"""
    print("\n--- Ajouter une note ---")
    if not eleves:
        print("Aucun élève enregistré. Veuillez d'abord ajouter un élève.")
        return False

    afficher_liste_eleves_simple()

    nom = input("\nNom de l'élève : ").strip()
    prenom = input("Prénom de l'élève : ").strip()

    eleve = trouver_eleve(nom, prenom)

    if eleve:
        try:
            note = float(input("Note (0-20) : "))
            if 0 <= note <= 20:
                eleve["notes"].append(note)
                print(f"Note {note}/20 ajoutée pour {eleve['prenom']} {eleve['nom']}")
                return True
            else:
                print("Erreur : la note doit être comprise entre 0 et 20")
                return False
        except ValueError:
            print("Erreur : veuillez entrer un nombre valide")
            return False
    else:
        print(f"Erreur : élève {prenom} {nom} non trouvé")
        return False


def calculer_moyenne_eleve(eleve):
    """Calcule la moyenne d'un élève"""
    notes = eleve["notes"]
    if not notes:
        return 0
    return sum(notes) / len(notes)


def afficher_moyenne_eleve():
    """Affiche la moyenne d'un élève spécifique"""
    print("\n--- Moyenne d'un élève ---")
    if not eleves:
        print("Aucun élève enregistré.")
        return False

    nom = input("Nom de l'élève : ").strip()
    prenom = input("Prénom de l'élève : ").strip()

    eleve = trouver_eleve(nom, prenom)

    if eleve:
        moyenne = calculer_moyenne_eleve(eleve)
        if eleve["notes"]:
            print(f"\nMoyenne de {eleve['prenom']} {eleve['nom']} : {moyenne:.2f}/20")
            print(f"Notes : {', '.join(str(n) for n in eleve['notes'])}")
        else:
            print(f"{eleve['prenom']} {eleve['nom']} n'a aucune note.")
        return True
    else:
        print(f"Erreur : élève {prenom} {nom} non trouvé")
        return False


def afficher_tous_eleves():
    """Affiche tous les élèves avec leurs moyennes"""
    print("\n--- Liste de tous les élèves ---")
    if not eleves:
        print("Aucun élève enregistré.")
        return False

    for i, eleve in enumerate(eleves, 1):
        moyenne = calculer_moyenne_eleve(eleve)
        notes_str = ", ".join(str(note) for note in eleve["notes"]) if eleve["notes"] else "Aucune note"
        print(f"{i}. {eleve['prenom']} {eleve['nom']} - Notes: {notes_str} - Moyenne: {moyenne:.2f}/20")
    return True


def supprimer_eleve():
    """Supprime un élève de la liste"""
    print("\n--- Supprimer un élève ---")
    if not eleves:
        print("Aucun élève enregistré.")
        return False

    afficher_liste_eleves_simple()

    nom = input("\nNom de l'élève à supprimer : ").strip()
    prenom = input("Prénom de l'élève à supprimer : ").strip()

    eleve = trouver_eleve(nom, prenom)

    if eleve:
        eleves.remove(eleve)
        print(f"Élève {prenom} {nom} supprimé avec succès!")
        return True
    else:
        print(f"Erreur : élève {prenom} {nom} non trouvé")
        return False


def afficher_liste_eleves_simple():
    """Affiche la liste des élèves (version simplifiée)"""
    if not eleves:
        print("Aucun élève enregistré.")
        return False

    print("\nListe des élèves :")
    for i, eleve in enumerate(eleves, 1):
        print(f"{i}. {eleve['prenom']} {eleve['nom']}")
    return True


def get_nombre_eleves():
    """Retourne le nombre d'élèves enregistrés"""
    return len(eleves)


def get_eleves():
    """Retourne la liste des élèves (pour usage externe)"""
    return eleves.copy()  # Retourne une copie pour éviter la modification directe