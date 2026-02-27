import re
from datetime import datetime

MIN_NOM = 2
MAX_NOM = 60

MIN_PRENOM = 2
MAX_PRENOM = 60

MIN_NOTE = 0.0
MAX_NOTE = 20.0

MIN_NB_NOTES = 1
MAX_NB_NOTES = 200

NAME_RE = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ' -]{2,60}$")
PHONE_RE = re.compile(r"^(76|77|78|75|70|71)[0-9]{7}$")
EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

# Compteur pour la matricule
compteur_matricule = 0
# Archives globales pour les élèves supprimés
archives_eleves = []


def generer_matricule() -> str:
    """Génère une matricule au format E221-année-000"""
    global compteur_matricule
    compteur_matricule += 1
    annee = datetime.now().year
    return f"E221-{annee}-{compteur_matricule:03d}"


def normaliser_texte(s: str) -> str:
    return " ".join((s or "").strip().split())


def lire_non_vide(prompt: str) -> str:
    while True:
        s = normaliser_texte(input(prompt))
        if s:
            return s
        print("Erreur: saisie vide. Veuillez réessayer.")


def valider_nom(raw: str) -> tuple[str | None, str | None]:
    raw = normaliser_texte(raw)

    if not raw:
        return None, "Nom vide."
    if len(raw) < MIN_NOM or len(raw) > MAX_NOM:
        return None, f"Nom invalide: longueur attendue entre {MIN_NOM} et {MAX_NOM}."
    if not NAME_RE.match(raw):
        return None, "Nom invalide: caractères non autorisés."

    return raw, None


def valider_prenom(raw: str) -> tuple[str | None, str | None]:
    raw = normaliser_texte(raw)

    if not raw:
        return None, "Prénom vide."
    if len(raw) < MIN_PRENOM or len(raw) > MAX_PRENOM:
        return None, f"Prénom invalide: longueur attendue entre {MIN_PRENOM} et {MAX_PRENOM}."
    if not NAME_RE.match(raw):
        return None, "Prénom invalide: caractères non autorisés."

    return raw, None


def valider_telephone(raw: str) -> tuple[str | None, str | None]:
    raw = normaliser_texte(raw)

    if not raw:
        return None, "Téléphone vide."

    # Vérifier si l'utilisateur a entré avec +221 et l'enlever si c'est le cas
    if raw.startswith("+221"):
        raw = raw[4:]

    if not PHONE_RE.match(raw):
        return None, "Téléphone invalide. Le numéro doit commencer par 76/77/78/75/70/71 et avoir 9 chiffres."

    # Ajouter +221 automatiquement
    telephone_complet = f"+221{raw}"
    return telephone_complet, None


def valider_email(raw: str) -> tuple[str | None, str | None]:
    raw = normaliser_texte(raw).lower()

    if not raw:
        return None, "Email vide."
    if not EMAIL_RE.match(raw):
        return None, "Email invalide. Doit contenir @ et un point (ex: nom@domaine.com)."

    return raw, None


def lire_nom(label: str = "Nom") -> str:
    while True:
        raw = lire_non_vide(f"{label} : ")
        v, err = valider_nom(raw)
        if v is not None:
            return v
        print(f"Erreur: {err}")


def lire_prenom(label: str = "Prénom") -> str:
    while True:
        raw = lire_non_vide(f"{label} : ")
        v, err = valider_prenom(raw)
        if v is not None:
            return v
        print(f"Erreur: {err}")


def telephone_existe(eleves: dict, telephone: str, exclure_cle: str = None) -> tuple[bool, str]:
    """Vérifie si un téléphone existe déjà parmi les élèves et leurs tuteurs"""
    for k, e in eleves.items():
        if exclure_cle and k == exclure_cle:
            continue

        # Vérifier le téléphone de l'élève
        if e["telephone"] == telephone:
            return True, f"Ce téléphone est déjà utilisé par l'élève {e['nom']} {e['prenom']}"

        # Vérifier le tuteur de l'élève s'il existe
        if e["tuteur"] and e["tuteur"]["telephone"] == telephone:
            return True, f"Ce téléphone est déjà utilisé par le tuteur de {e['nom']} {e['prenom']}"

    return False, ""


def email_existe(eleves: dict, email: str, exclure_cle: str = None) -> tuple[bool, str]:
    """Vérifie si un email existe déjà parmi les élèves"""
    for k, e in eleves.items():
        if exclure_cle and k == exclure_cle:
            continue

        if e["email"] == email:
            return True, f"Cet email est déjà utilisé par l'élève {e['nom']} {e['prenom']}"

    return False, ""


def lire_telephone_unique(eleves: dict, exclure_cle: str = None) -> str:
    """Lit un téléphone et vérifie son unicité"""
    while True:
        raw = lire_non_vide("Téléphone: ")
        v, err = valider_telephone(raw)
        if v is None:
            print(f"Erreur: {err}")
            continue

        # Vérifier l'unicité du téléphone
        existe, msg = telephone_existe(eleves, v, exclure_cle)
        if existe:
            print(f"Erreur: {msg}")
            continue

        return v


def lire_email_unique(eleves: dict, exclure_cle: str = None) -> str:
    """Lit un email et vérifie son unicité"""
    while True:
        raw = lire_non_vide("Email : ")
        v, err = valider_email(raw)
        if v is None:
            print(f"Erreur: {err}")
            continue

        # Vérifier l'unicité de l'email
        existe, msg = email_existe(eleves, v, exclure_cle)
        if existe:
            print(f"Erreur: {msg}")
            continue

        return v


def lire_telephone_unique_pour_tuteur(eleves: dict, exclure_cle: str = None) -> str:
    """Lit un téléphone pour un tuteur et vérifie son unicité (élèves + autres tuteurs)"""
    while True:
        raw = lire_non_vide("Téléphone du tuteur: ")
        v, err = valider_telephone(raw)
        if v is None:
            print(f"Erreur: {err}")
            continue

        # Vérifier l'unicité du téléphone (élèves + tuteurs)
        existe, msg = telephone_existe(eleves, v, exclure_cle)
        if existe:
            print(f"Erreur: {msg}")
            continue

        return v


def lire_tuteur(eleves: dict, exclure_cle: str = None) -> dict:
    """Lit les informations du tuteur avec vérification d'unicité du téléphone"""
    print("\n--- Informations du tuteur ---")
    nom = lire_nom("Nom du tuteur")
    prenom = lire_prenom("Prénom du tuteur")
    telephone = lire_telephone_unique_pour_tuteur(eleves, exclure_cle)

    return {
        "nom_complet": f"{nom} {prenom}",
        "telephone": telephone
    }


def parse_note(raw: str) -> tuple[float | None, str | None]:
    raw = normaliser_texte(raw).replace(",", ".")

    if not raw:
        return None, "Note vide."
    if raw.count(".") > 1:
        return None, "Note invalide: format numérique incorrect."

    try:
        x = float(raw)
    except ValueError:
        return None, "Note invalide: nombre attendu."
    if x != x:
        return None, "Note invalide: NaN interdit."

    if x < MIN_NOTE:
        return None, f"Note trop petite: minimum {MIN_NOTE}."
    if x > MAX_NOTE:
        return None, f"Note trop grande: maximum {MAX_NOTE}."

    return round(x, 2), None


def lire_note() -> float:
    while True:
        raw = lire_non_vide(f"Note ({MIN_NOTE} à {MAX_NOTE}) : ")
        v, err = parse_note(raw)
        if v is not None:
            return v
        print(f"Erreur: {err}")


def afficher_menu():
    print("\nGestion des notes d'élèves")
    print("1. Ajouter un élève")
    print("2. Ajouter une note à un élève")
    print("3. Ajouter/Modifier le tuteur d'un élève")
    print("4. Afficher tous les élèves avec leur moyenne")
    print("5. Supprimer un élève")
    print("6. Archives")
    print("0. Quitter")


def afficher_sous_menu_archives():
    print("\n--- Gestion des archives ---")
    print("1. Restaurer un élève")
    print("2. Supprimer définitivement un élève")
    print("3. Retour au menu principal")


def trouver_eleve_par_clef(eleves: dict, clef: str) -> tuple[str | None, dict | None]:
    """Trouve un élève par matricule, téléphone ou email"""
    for k, e in eleves.items():
        if e["matricule"] == clef or e["telephone"] == clef or e["email"] == clef:
            return k, e
    return None, None


def trouver_eleve_dans_archives(archives: list, identifiant: str) -> tuple[int | None, dict | None]:
    """Trouve un élève dans les archives par matricule, téléphone ou email"""
    for i, e in enumerate(archives):
        if e["matricule"] == identifiant or e["telephone"] == identifiant or e["email"] == identifiant:
            return i, e
    return None, None


def eleve_existe(eleves: dict, nom: str, prenom: str) -> bool:
    k = f"{normaliser_texte(nom).lower()}|{normaliser_texte(prenom).lower()}"
    return k in eleves


def ajouter_eleve(eleves: dict, nom: str, prenom: str, telephone: str, email: str) -> str:
    k = f"{normaliser_texte(nom).lower()}|{normaliser_texte(prenom).lower()}"
    if k in eleves:
        raise ValueError("Cet élève existe déjà.")

    # Note: Les vérifications de téléphone et email ont déjà été faites dans lire_telephone_unique et lire_email_unique
    matricule = generer_matricule()
    eleves[k] = {
        "nom": nom,
        "prenom": prenom,
        "matricule": matricule,
        "telephone": telephone,
        "email": email,
        "tuteur": None,
        "notes": []
    }
    return matricule


def ajouter_ou_modifier_tuteur(eleves: dict, identifiant: str) -> None:
    """Ajoute ou modifie le tuteur d'un élève"""
    k, eleve = trouver_eleve_par_clef(eleves, identifiant)
    if k is None:
        raise KeyError("Élève introuvable avec cet identifiant.")

    print(f"\nTuteur actuel de {eleve['nom']} {eleve['prenom']}:")
    if eleve["tuteur"]:
        print(f"  {eleve['tuteur']['nom_complet']} ({eleve['tuteur']['telephone']})")
    else:
        print("  Aucun tuteur assigné")

    print("\nNouveau tuteur:")
    # Utiliser exclure_cle pour ne pas vérifier contre l'élève actuel
    tuteur = lire_tuteur(eleves, k)

    eleves[k]["tuteur"] = tuteur
    print("Tuteur ajouté/modifié avec succès.")


def ajouter_note(eleves: dict, identifiant: str, note: float) -> None:
    """Ajoute une note en utilisant n'importe quel identifiant (matricule, téléphone, email)"""
    k, eleve = trouver_eleve_par_clef(eleves, identifiant)
    if k is None:
        raise KeyError("Élève introuvable avec cet identifiant.")

    notes = eleves[k]["notes"]
    if len(notes) >= MAX_NB_NOTES:
        raise ValueError(f"Nombre de notes maximum atteint ({MAX_NB_NOTES}).")
    notes.append(float(note))


def moyenne_notes(notes: list[float]) -> float | None:
    if not notes:
        return None
    return sum(notes) / len(notes)


def supprimer_eleve_archiver(eleves: dict, identifiant: str, archives: list) -> dict | None:
    """Supprime un élève et l'archive avec toutes ses informations"""
    k, eleve = trouver_eleve_par_clef(eleves, identifiant)
    if k is None:
        raise KeyError("Élève introuvable avec cet identifiant.")

    # Créer une copie de l'élève pour l'archive
    eleve_archive = eleve.copy()
    eleve_archive["date_suppression"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    eleve_archive["notes"] = eleve["notes"].copy()  # Copier les notes

    # Supprimer l'élève
    eleves.pop(k)

    # Ajouter aux archives
    archives.append(eleve_archive)
    return eleve_archive


def restaurer_eleve(archives: list, eleves: dict, identifiant: str) -> dict | None:
    """Restaure un élève depuis les archives"""
    index, eleve_archive = trouver_eleve_dans_archives(archives, identifiant)
    if index is None:
        raise KeyError("Élève introuvable dans les archives avec cet identifiant.")

    # Vérifier si l'élève n'existe pas déjà
    k = f"{normaliser_texte(eleve_archive['nom']).lower()}|{normaliser_texte(eleve_archive['prenom']).lower()}"
    if k in eleves:
        raise ValueError("Un élève avec ce nom et prénom existe déjà.")

    # Vérifier si le téléphone n'est pas déjà utilisé
    existe_tel, msg_tel = telephone_existe(eleves, eleve_archive["telephone"])
    if existe_tel:
        raise ValueError(f"Impossible de restaurer: {msg_tel}")

    # Vérifier si l'email n'est pas déjà utilisé
    existe_email, msg_email = email_existe(eleves, eleve_archive["email"])
    if existe_email:
        raise ValueError(f"Impossible de restaurer: {msg_email}")

    # Vérifier aussi le téléphone du tuteur s'il existe
    if eleve_archive["tuteur"]:
        existe_tel_tuteur, msg_tel_tuteur = telephone_existe(eleves, eleve_archive["tuteur"]["telephone"])
        if existe_tel_tuteur:
            raise ValueError(f"Impossible de restaurer: le téléphone du tuteur {msg_tel_tuteur}")

    # Créer une nouvelle entrée sans la date de suppression
    eleve_restaure = eleve_archive.copy()
    del eleve_restaure["date_suppression"]

    # Ajouter l'élève
    eleves[k] = eleve_restaure

    # Supprimer des archives
    archives.pop(index)

    return eleve_restaure


def supprimer_definitivement(archives: list, identifiant: str) -> dict | None:
    """Supprime définitivement un élève des archives"""
    index, eleve_archive = trouver_eleve_dans_archives(archives, identifiant)
    if index is None:
        raise KeyError("Élève introuvable dans les archives avec cet identifiant.")

    eleve_supprime = archives.pop(index)
    return eleve_supprime


def afficher_archives(archives: list) -> None:
    """Affiche tous les élèves archivés"""
    if not archives:
        print("Aucun élève archivé.")
        return

    print("\n=== Élèves archivés ===")
    for i, arch in enumerate(archives, 1):
        m = moyenne_notes(arch["notes"])
        print(f"{i}. {arch['nom']} {arch['prenom']} (Matricule: {arch['matricule']})")
        print(f"   Téléphone: {arch['telephone']}, Email: {arch['email']}")
        if arch["tuteur"]:
            print(f"   Tuteur: {arch['tuteur']['nom_complet']} ({arch['tuteur']['telephone']})")
        else:
            print(f"   Tuteur: Aucun")
        print(f"   Notes: {len(arch['notes'])} | Moyenne: {format_moyenne(m)}")
        if arch['notes']:
            print("   Notes:", ", ".join([f"{n:.2f}" for n in arch['notes']]))
        print(f"   Supprimé le: {arch['date_suppression']}")
        print("-" * 40)


def format_moyenne(m: float | None) -> str:
    if m is None:
        return "Aucune note"
    return f"{m:.2f}"


def afficher_tous(eleves: dict) -> None:
    if not eleves:
        print("Aucun élève.")
        return

    print("\nListe des élèves")
    data = sorted(eleves.values(), key=lambda e: (e["nom"].lower(), e["prenom"].lower()))
    for e in data:
        m = moyenne_notes(e["notes"])
        print(f"Matricule: {e['matricule']}")
        print(f"{e['nom']} {e['prenom']}")
        print(f"Téléphone: {e['telephone']}, Email: {e['email']}")
        if e["tuteur"]:
            print(f"Tuteur: {e['tuteur']['nom_complet']} ({e['tuteur']['telephone']})")
        else:
            print(f"Tuteur: Aucun")
        print(f"Notes: {len(e['notes'])} | Moyenne: {format_moyenne(m)}")

        # Afficher les notes
        if e['notes']:
            print("Notes:", ", ".join([f"{n:.2f}" for n in e['notes']]))
        print("-" * 40)


def main():
    eleves = {}
    archives_eleves = []
    global compteur_matricule

    while True:
        afficher_menu()
        choix = normaliser_texte(input("Choix : "))

        if choix == "1":
            print("\nAjout d'un élève")
            nom = lire_nom("Nom")
            prenom = lire_prenom("Prénom")
            print("\n--- Coordonnées de l'élève ---")
            telephone = lire_telephone_unique(eleves)
            email = lire_email_unique(eleves)

            try:
                matricule = ajouter_eleve(eleves, nom, prenom, telephone, email)
                print(f"Élève ajouté avec la matricule: {matricule}")
                print("(Vous pouvez ajouter un tuteur plus tard via l'option 3)")
            except ValueError as e:
                print(f"Erreur: {e}")

        elif choix == "2":
            print("\nAjout d'une note")
            print("Entrez l'identifiant de l'élève (matricule, téléphone ou email) :")
            identifiant = lire_non_vide("Identifiant : ")

            try:
                # Vérifier que l'élève existe
                k, eleve = trouver_eleve_par_clef(eleves, identifiant)
                if k is None:
                    print("Erreur: élève introuvable avec cet identifiant.")
                    continue

                note = lire_note()
                ajouter_note(eleves, identifiant, note)
                print(f"Note ajoutée à {eleve['nom']} {eleve['prenom']}.")
            except (KeyError, ValueError) as e:
                print(f"Erreur: {e}")

        elif choix == "3":
            print("\nAjout/Modification du tuteur d'un élève")
            print("Entrez l'identifiant de l'élève (matricule, téléphone ou email) :")
            identifiant = lire_non_vide("Identifiant : ")

            try:
                ajouter_ou_modifier_tuteur(eleves, identifiant)
            except KeyError as e:
                print(f"Erreur: {e}")

        elif choix == "4":
            afficher_tous(eleves)

        elif choix == "5":
            print("\nSuppression d'un élève (avec archivage)")
            print("Entrez l'identifiant de l'élève (matricule, téléphone ou email) :")
            identifiant = lire_non_vide("Identifiant : ")

            k, eleve = trouver_eleve_par_clef(eleves, identifiant)
            if k is None:
                print("Erreur: élève introuvable avec cet identifiant.")
                continue

            print(f"Élève trouvé: {eleve['nom']} {eleve['prenom']}")
            print(f"Notes: {len(eleve['notes'])}")

            confirm = normaliser_texte(input("Confirmer la suppression avec archivage (o/n) : ")).lower()
            if confirm not in ("o", "oui"):
                print("Suppression annulée.")
                continue

            try:
                eleve_archive = supprimer_eleve_archiver(eleves, identifiant, archives_eleves)
                print(f"Élève {eleve_archive['nom']} {eleve_archive['prenom']} supprimé et archivé.")
            except KeyError as e:
                print(f"Erreur: {e}")

        elif choix == "6":
            if not archives_eleves:
                print("\nAucun élève archivé.")
                continue

            while True:
                print("\n--- Gestion des archives ---")
                print("\nListe des élèves archivés")
                print("--------------------------")
                afficher_archives(archives_eleves)
                print("\nOptions:")
                print("1. Restaurer un élève")
                print("2. Supprimer définitivement un élève")
                print("3. Retour au menu principal")

                sous_choix = normaliser_texte(input("\nChoix : "))

                if sous_choix == "1":
                    print("\nRestauration d'un élève")

                    # Afficher à nouveau les archives (optionnel)
                    afficher_archives(archives_eleves)

                    print("Entrez l'identifiant de l'élève à restaurer (matricule, téléphone ou email) :")
                    identifiant = lire_non_vide("Identifiant : ")

                    try:
                        eleve_restaure = restaurer_eleve(archives_eleves, eleves, identifiant)
                        print(f"Élève {eleve_restaure['nom']} {eleve_restaure['prenom']} restauré avec succès.")
                    except (KeyError, ValueError) as e:
                        print(f"Erreur: {e}")

                elif sous_choix == "2":
                    print("\nSuppression définitive d'un élève des archives")

                    # Afficher les archives
                    afficher_archives(archives_eleves)

                    print("Entrez l'identifiant de l'élève à supprimer définitivement (matricule, téléphone ou email) :")
                    identifiant = lire_non_vide("Identifiant : ")

                    # Afficher les détails avant confirmation
                    index, eleve = trouver_eleve_dans_archives(archives_eleves, identifiant)
                    if index is None:
                        print("Erreur: élève introuvable dans les archives.")
                        continue

                    print(f"Élève trouvé: {eleve['nom']} {eleve['prenom']}")
                    print(f"Matricule: {eleve['matricule']}")
                    print(f"Date de suppression: {eleve['date_suppression']}")

                    confirm = normaliser_texte(input("Confirmer la suppression définitive (o/n) : ")).lower()
                    if confirm not in ("o", "oui"):
                        print("Suppression annulée.")
                        continue

                    try:
                        eleve_supprime = supprimer_definitivement(archives_eleves, identifiant)
                        print(f"Élève {eleve_supprime['nom']} {eleve_supprime['prenom']} supprimé définitivement des archives.")
                    except KeyError as e:
                        print(f"Erreur: {e}")

                elif sous_choix == "3":
                    print("Retour au menu principal.")
                    break

                else:
                    print("Erreur: choix invalide.")

        elif choix == "0":
            break

        else:
            print("Erreur: choix invalide.")


if __name__ == "__main__":
    main()