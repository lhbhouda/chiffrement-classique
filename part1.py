#!/usr/bin/env python3
"""
CryptoBox - briques 1 et 2

Brique 1 : César (+ force brute), substitution, transposition par colonnes
Brique 2 : Vigenère (chiffrer / déchiffrer) + casseur de Vigenère

"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

ACCENTS = {
    "É": "E", "È": "E", "Ê": "E", "Ë": "E",
    "À": "A", "Â": "A", "Ä": "A",
    "Î": "I", "Ï": "I",
    "Ô": "O", "Ö": "O", "Œ": "OE",
    "Ù": "U", "Û": "U", "Ü": "U",
    "Ç": "C", "Æ": "AE",
}

# Mots très fréquents en français : sert à repérer un texte "lisible"
MOTS_COURANTS = {
    "LE", "LA", "LES", "DE", "DES", "DU", "ET", "UN", "UNE", "EN", "QUE",
    "EST", "DANS", "POUR", "QUI", "PAS", "SUR", "AU", "AUX", "CE", "SE",
    "SA", "SON", "SES", "IL", "ELLE", "NE", "PLUS", "OU", "MAIS", "A",
}

# Fréquence (en %) de chaque lettre dans un texte français
FREQ_FR = {
    "A": 7.64, "B": 0.90, "C": 3.26, "D": 3.67, "E": 14.72, "F": 1.07,
    "G": 0.87, "H": 0.74, "I": 7.53, "J": 0.61, "K": 0.07, "L": 5.46,
    "M": 2.97, "N": 7.10, "O": 5.80, "P": 2.52, "Q": 1.36, "R": 6.69,
    "S": 7.95, "T": 7.24, "U": 6.31, "V": 1.84, "W": 0.05, "X": 0.43,
    "Y": 0.13, "Z": 0.33,
}

# Petit dictionnaire de mots français 
# Il sert à reconnaître un texte lisible même sans espaces (convention A-Z).
DICTIONNAIRE = [
    "BONJOUR", "SALUT", "MERCI", "MESSAGE", "SECRET", "ATTAQUE", "DEMAIN",
    "AUBE", "MIDI", "RENDEZVOUS", "CAFE", "ECOLE", "CHIFFREMENT", "CLE",
    "MAISON", "PROJET", "TRAVAIL", "COURS", "DONNEES", "SECURITE", "MOT",
    "PASSE", "APPELLE", "NOM", "MON", "TON", "NOTRE", "VOTRE", "ALLER",
    "VENIR", "PARTIR", "FAIRE", "ETRE", "AVOIR", "COMME", "BIEN", "TRES",
    "LES", "DES", "UNE", "EST", "QUE", "QUI", "POUR", "DANS", "AVEC", "PAS",
    "SUR", "TOUS", "NOUS", "VOUS", "ILS", "ELLE", "MAIS", "AIME", "FAIT",
    "TOUT", "PLUS", "SONT", "CETTE", "AUSSI", "ALORS", "AVANT", "APRES",
]



# ======================================================================
#  OUTILS : mise en forme du texte
# ======================================================================
def majuscules_sans_accents(texte):
    """Tout en majuscules, accents retirés. Le reste est recopié tel quel
    (espaces, chiffres, ponctuation). Ex : "Clé à l'école" -> "CLE A L'ECOLE"."""
    resultat = ""
    for c in texte.upper():
        resultat += ACCENTS.get(c, c)
    return resultat


def nettoyer(texte):
    """Ne garde que les lettres A-Z (majuscules, sans accents)."""
    resultat = ""
    for c in majuscules_sans_accents(texte):
        if c in ALPHABET:
            resultat += c
    return resultat


def decouper_mots(texte):
    """Découpe un texte en mots (suites de lettres A-Z)."""
    mots = []
    mot = ""
    for c in texte:
        if c in ALPHABET:
            mot += c
        elif mot != "":
            mots.append(mot)
            mot = ""
    if mot != "":
        mots.append(mot)
    return mots


# ======================================================================
#  BRIQUE 1 - CÉSAR : C = (M + k) mod 26
# ======================================================================
def cesar_chiffrer(message, k):
    resultat = ""
    for c in message:
        m = ALPHABET.index(c)
        resultat += ALPHABET[(m + k) % 26]
    return resultat


def cesar_dechiffrer(message, k):
    return cesar_chiffrer(message, -k)



def score_lisibilite(texte):
    """Note un texte A-Z (sans espaces) : plus c'est haut, plus il ressemble à du français.
    1) points pour chaque mot du dictionnaire trouvé dans le texte
       (un mot long rapporte plus : longueur au carré) ;
    2) + moyenne des fréquences françaises des lettres (utile sur les longs textes)."""
    points = 0
    for mot in DICTIONNAIRE:
        points += texte.count(mot) * len(mot) ** 2
    somme = 0.0
    for c in texte:
        somme += FREQ_FR[c]
    return points + somme / len(texte)


def cesar_force_brute(message):
    """Teste les 25 clés (1 à 25).
    Renvoie la liste des (k, texte, score), du plus lisible au moins lisible :
    le premier élément est donc la meilleure clé."""
    resultats = []
    for k in range(1, 26):
        texte = cesar_dechiffrer(message, k)
        resultats.append((k, texte, score_lisibilite(texte)))
    resultats.sort(key=lambda r: r[2], reverse=True)
    return resultats


def cesar_meilleure_cle(message):
    """Renvoie (k, texte déchiffré) pour la clé la plus probable."""
    k, texte, _ = cesar_force_brute(message)[0]
    return k, texte

# ======================================================================
#  BRIQUE 1 - SUBSTITUTION : A -> 1re lettre de la clé, B -> 2e, etc.
# ======================================================================
def cle_substitution_valide(cle):
    return len(cle) == 26 and sorted(cle) == list(ALPHABET)


def substitution_chiffrer(message, cle):
    resultat = ""
    for c in message:
        resultat += cle[ALPHABET.index(c)]
    return resultat


def substitution_dechiffrer(message, cle):
    resultat = ""
    for c in message:
        resultat += ALPHABET[cle.index(c)]
    return resultat


# ======================================================================
#  BRIQUE 1 - TRANSPOSITION PAR COLONNES (mot-clé)
#  Message écrit en lignes sous le mot-clé (dernière ligne complétée par X),
#  colonnes numérotées dans l'ordre alphabétique du mot-clé, lues de haut en bas.
# ======================================================================
def ordre_colonnes(mot_cle):
    """Indices des colonnes dans l'ordre alphabétique du mot-clé
    (si une lettre est répétée, la plus à gauche passe d'abord)."""
    return sorted(range(len(mot_cle)), key=lambda i: (mot_cle[i], i))


def transposition_chiffrer(message, mot_cle):
    n_col = len(mot_cle)
    while len(message) % n_col != 0:
        message += "X"
    resultat = ""
    for col in ordre_colonnes(mot_cle):
        resultat += message[col::n_col]
    return resultat


def transposition_dechiffrer(message, mot_cle):
    n_col = len(mot_cle)
    n_lig = len(message) // n_col
    colonnes = [""] * n_col
    pos = 0
    for col in ordre_colonnes(mot_cle):
        colonnes[col] = message[pos:pos + n_lig]
        pos += n_lig
    resultat = ""
    for i in range(n_lig):
        for col in range(n_col):
            resultat += colonnes[col][i]
    return resultat


# ======================================================================
#  BRIQUE 2 - VIGENÈRE : un César dont le décalage suit un mot-clé
#  Chiffrer : C = (M + K) mod 26      Déchiffrer : M = (C - K) mod 26
#  Conventions : majuscules sans accents ; espaces, chiffres et ponctuation
#  recopiés ; la clé n'avance que sur les lettres.
# ======================================================================
def vigenere(message, cle, sens):
    """sens = +1 pour chiffrer, -1 pour déchiffrer."""
    message = majuscules_sans_accents(message)
    cle = nettoyer(cle)
    resultat = ""
    i = 0  # position dans la clé (n'avance que sur les lettres)
    for c in message:
        if c in ALPHABET:
            k = ALPHABET.index(cle[i % len(cle)])
            m = ALPHABET.index(c)
            resultat += ALPHABET[(m + sens * k) % 26]
            i += 1
        else:
            resultat += c
    return resultat


def vigenere_chiffrer(message, cle):
    return vigenere(message, cle, +1)


def vigenere_dechiffrer(message, cle):
    return vigenere(message, cle, -1)


# ======================================================================
#  BRIQUE 2 - CASSEUR DE VIGENÈRE (longueur de clé L connue)
#  1. garder seulement les lettres
#  2. découper en L colonnes (lettres 1, 1+L, 1+2L... puis 2, 2+L...)
#  3. dans chaque colonne, la lettre la plus fréquente est un E chiffré
#  4. décalage = lettre - E (mod 26) = lettre de clé
# ======================================================================
def lettre_la_plus_frequente(colonne):
    compteurs = [0] * 26
    for c in colonne:
        compteurs[ALPHABET.index(c)] += 1
    meilleur = 0
    for i in range(26):
        if compteurs[i] > compteurs[meilleur]:
            meilleur = i
    return ALPHABET[meilleur]


def vigenere_casser(texte, longueur):
    lettres = nettoyer(texte)
    cle = ""
    for i in range(longueur):
        colonne = lettres[i::longueur]
        frequente = lettre_la_plus_frequente(colonne)
        decalage = (ALPHABET.index(frequente) - ALPHABET.index("E")) % 26
        cle += ALPHABET[decalage]
    return cle


# ----------------------------------------------------------------------
#  Bonus : longueur de clé inconnue -> on essaie L = 2 à 10
# ----------------------------------------------------------------------
def score_francais(texte):
    """Pourcentage de mots du texte qui sont des mots français très courants."""
    mots = decouper_mots(texte)
    if len(mots) == 0:
        return 0.0
    bons = 0
    for mot in mots:
        if mot in MOTS_COURANTS:
            bons += 1
    return 100.0 * bons / len(mots)


def vigenere_casser_longueur_inconnue(texte, l_min=2, l_max=10):
    """Renvoie une liste de (L, clé, score, texte déchiffré) pour chaque L."""
    resultats = []
    for longueur in range(l_min, l_max + 1):
        cle = vigenere_casser(texte, longueur)
        clair = vigenere_dechiffrer(texte, cle)
        resultats.append((longueur, cle, score_francais(clair), clair))
    return resultats


def longueur_probable(resultats):
    """La plus petite longueur dont le texte est (presque) aussi lisible
    que le meilleur : un multiple de la vraie longueur marche aussi."""
    meilleur = 0.0
    for _, _, score, _ in resultats:
        if score > meilleur:
            meilleur = score
    for longueur, cle, score, _ in resultats:
        if score >= 0.6 * meilleur:
            return longueur, cle
    return resultats[0][0], resultats[0][1]


# ======================================================================
#  INTERFACE TERMINAL (tout est saisi à la main)
# ======================================================================
def demander_entier(message, minimum=None):
    while True:
        try:
            valeur = int(input(message))
            if minimum is not None and valeur < minimum:
                print(f"  -> La valeur doit être >= {minimum}.")
            else:
                return valeur
        except ValueError:
            print("  -> Entre un nombre entier.")


def demander_action():
    while True:
        action = input("a. Chiffrer   b. Déchiffrer : ").strip().lower()
        if action in ("a", "b"):
            return action
        print("  -> Réponds a ou b.")


def demander_texte_az(message):
    """Texte ramené à A-Z (pour César, substitution, transposition)."""
    while True:
        texte = nettoyer(input(message))
        if texte != "":
            return texte
        print("  -> Texte vide (seules les lettres A-Z sont gardées).")


def demander_mot_cle(message):
    return demander_texte_az(message)


def demander_cle_substitution():
    while True:
        cle = nettoyer(input("Clé (26 lettres, toutes différentes) : "))
        if cle_substitution_valide(cle):
            return cle
        print("  -> Il faut les 26 lettres de l'alphabet, chacune une seule fois.")


def demander_texte_brut(message):
    """Texte gardé tel quel (Vigenère recopie espaces et ponctuation)."""
    while True:
        texte = input(message)
        if nettoyer(texte) != "":
            return texte
        print("  -> Il faut au moins une lettre.")


def lire_texte_long():
    """Pour les longs textes : on colle le texte, puis une ligne vide pour finir.
    Variante : taper @fichier.txt pour lire un fichier."""
    print("Colle le texte, puis appuie sur Entrée sur une ligne vide pour finir.")
    print("(ou tape @nom_du_fichier.txt pour lire un fichier)")
    lignes = []
    while True:
        try:
            ligne = input()
        except EOFError:
            break
        if ligne.strip() == "":
            if lignes:
                break
            continue
        if ligne.startswith("@") and not lignes:
            try:
                with open(ligne[1:].strip(), encoding="utf-8") as f:
                    return f.read()
            except OSError:
                print("  -> Fichier introuvable, colle le texte à la place.")
                continue
        lignes.append(ligne)
    return "\n".join(lignes)


# ----------------------------------------------------------------------
#  Actions du menu
# ----------------------------------------------------------------------
def action_cesar():
    action = demander_action()
    message = demander_texte_az("Message : ")
    k = demander_entier("Clé k (0 à 25) : ")
    if action == "a":
        print("Résultat :", cesar_chiffrer(message, k))
    else:
        print("Résultat :", cesar_dechiffrer(message, k))


def action_force_brute():
    message = demander_texte_az("Texte chiffré : ")
    for k, texte in cesar_force_brute(message):
        print(f"k = {k:2d} : {texte}")


def action_substitution():
    action = demander_action()
    message = demander_texte_az("Message : ")
    cle = demander_cle_substitution()
    if action == "a":
        print("Résultat :", substitution_chiffrer(message, cle))
    else:
        print("Résultat :", substitution_dechiffrer(message, cle))


def action_transposition():
    action = demander_action()
    message = demander_texte_az("Message : ")
    mot_cle = demander_mot_cle("Mot-clé : ")
    if action == "a":
        print("Résultat :", transposition_chiffrer(message, mot_cle))
    else:
        print("Résultat :", transposition_dechiffrer(message, mot_cle))


def action_vigenere():
    action = demander_action()
    message = demander_texte_brut("Message : ")
    cle = demander_mot_cle("Clé (lettres) : ")
    if action == "a":
        print("Résultat :", vigenere_chiffrer(message, cle))
    else:
        print("Résultat :", vigenere_dechiffrer(message, cle))


def proposer_texte_dechiffre(texte, cle):
    reponse = input("Afficher le texte déchiffré pour vérifier ? (o/n) : ").strip().lower()
    if reponse == "o":
        print()
        print(vigenere_dechiffrer(texte, cle))


def action_casseur_connu():
    texte = lire_texte_long()
    if nettoyer(texte) == "":
        print("  -> Aucune lettre dans le texte.")
        return
    longueur = demander_entier("Longueur de la clé : ", minimum=1)
    cle = vigenere_casser(texte, longueur)
    print("Clé trouvée :", cle)
    proposer_texte_dechiffre(texte, cle)


def action_casseur_inconnu():
    texte = lire_texte_long()
    if nettoyer(texte) == "":
        print("  -> Aucune lettre dans le texte.")
        return
    resultats = vigenere_casser_longueur_inconnue(texte, 2, 10)
    print()
    print(" L  Clé         Score  Début du texte déchiffré")
    for longueur, cle, score, clair in resultats:
        debut = clair[:45].replace("\n", " ")
        print(f"{longueur:2d}  {cle:<10} {score:5.1f}%  {debut}")
    longueur, cle = longueur_probable(resultats)
    print(f"\nLongueur probable : {longueur}  (clé : {cle})")
    print("Vérifie que le texte est bien lisible : la bonne longueur est la plus")
    print("petite qui donne un texte lisible.")
    proposer_texte_dechiffre(texte, cle)


MENU = """
===== CRYPTOBOX =====
 Brique 1
  1. César (chiffrer / déchiffrer)
  2. Force brute sur César (25 clés)
  3. Substitution
  4. Transposition (mot-clé)
 Brique 2
  5. Vigenère (chiffrer / déchiffrer)
  6. Casseur de Vigenère (longueur de clé connue)
  7. Casseur de Vigenère (longueur inconnue, L = 2 à 10)
  0. Quitter"""

ACTIONS = {
    "1": action_cesar,
    "2": action_force_brute,
    "3": action_substitution,
    "4": action_transposition,
    "5": action_vigenere,
    "6": action_casseur_connu,
    "7": action_casseur_inconnu,
}


def main():
    while True:
        print(MENU)
        choix = input("Ton choix : ").strip()
        if choix == "0":
            print("Au revoir !")
            break
        if choix in ACTIONS:
            ACTIONS[choix]()
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    main()
