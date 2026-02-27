# main.py
import gestionnaire_notes as gn


def main():
    """Fonction principale du programme"""
    print("Bienvenue dans le Gestionnaire de Notes!")

    while True:
        gn.afficher_menu()

        choix = input("\nVotre choix (1-6) : ").strip()

        if choix == "1":
            gn.ajouter_eleve()
        elif choix == "2":
            gn.ajouter_note_eleve()
        elif choix == "3":
            gn.afficher_moyenne_eleve()
        elif choix == "4":
            gn.afficher_tous_eleves()
        elif choix == "5":
            gn.supprimer_eleve()
        elif choix == "6":
            print("\nMerci d'avoir utilisé le Gestionnaire de Notes. Au revoir!")
            break
        else:
            print("Choix invalide. Veuillez entrer un nombre entre 1 et 6.")


# Point d'entrée du programme
if __name__ == "__main__":
    main()