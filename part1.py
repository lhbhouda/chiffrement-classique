#!/usr/bin/env python3
"""
CryptoBox - briques 1 et 2 (codé from scratch, sans bibliothèque de cryptographie)

Brique 1 : César (+ force brute), substitution, transposition par colonnes
Brique 2 : Vigenère (chiffrer / déchiffrer) + casseur de Vigenère
Brique 3 : RSA jouet (codé à la main, sans la fonction pow de Python) + empreintes SHA-256 (hashlib)

Lancer : python3 cryptobox.py
"""

import hashlib   # uniquement pour SHA-256 (partie B de la brique 3)
import time      # uniquement pour mesurer la durée de la recherche du mot de passe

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

# Petit dictionnaire de mots français (à compléter librement).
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
#  BRIQUE 3 - PARTIE A : RSA JOUET (codé à la main)
#
#  Clés :      n = p x q          phi = (p - 1) x (q - 1)
#              e : aucun nombre de 2 à e ne divise à la fois e et phi
#              d : le plus petit d tel que (e x d) mod phi = 1
#  Chiffrer :  c = m^e mod n      Déchiffrer :  m = c^d mod n
#  Pas de fonction pow : la puissance modulaire est faite à la main.
#  Conventions pour les mots : A = 0 ... Z = 25, chaque lettre est chiffrée
#  seule (un mot de 8 lettres donne 8 nombres), et il faut n > 25.
# ======================================================================
def est_premier(x):
    """Un nombre est premier si aucun entier de 2 à sa racine carrée ne le divise."""
    if x < 2:
        return False
    i = 2
    while i * i <= x:
        if x % i == 0:
            return False
        i += 1
    return True


def rsa_verifier_e(e, phi):
    """e est valable si aucun nombre de 2 à e ne divise à la fois e et phi."""
    for i in range(2, e + 1):
        if e % i == 0 and phi % i == 0:
            return False
    return True


def rsa_trouver_d(e, phi):
    """Essaie d = 1, 2, 3... jusqu'à (e x d) mod phi = 1. None si introuvable."""
    d = 1
    while (e * d) % phi != 1:
        d += 1
        if d > phi:
            return None
    return d


def rsa_fabriquer_cles(p, q, e):
    """À partir de p, q et e, renvoie (n, phi, d).
    Lève ValueError avec un message clair si les valeurs ne conviennent pas."""
    if not est_premier(p) or not est_premier(q):
        raise ValueError("p et q doivent être des nombres premiers.")
    if p == q:
        raise ValueError("p et q doivent être différents.")
    n = p * q
    phi = (p - 1) * (q - 1)
    if e < 2 or e >= phi:
        raise ValueError(f"e doit vérifier 2 <= e < phi (phi = {phi}).")
    if not rsa_verifier_e(e, phi):
        raise ValueError(f"e = {e} n'est pas valable : un nombre de 2 à e divise à la fois e et phi.")
    d = rsa_trouver_d(e, phi)
    if d is None:
        raise ValueError("Impossible de trouver d.")
    return n, phi, d


def puissance_mod(m, e, n):
    """Calcule (m ^ e) mod n SANS la fonction pow : r = 1, puis e fois r = (r x m) mod n."""
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def rsa_chiffrer_nombre(m, e, n):
    """c = m^e mod n"""
    return puissance_mod(m, e, n)


def rsa_dechiffrer_nombre(c, d, n):
    """m = c^d mod n"""
    return puissance_mod(c, d, n)


def rsa_chiffrer_mot(mot, e, n):
    """Chaque lettre (A = 0 ... Z = 25) est chiffrée seule : renvoie une liste de nombres."""
    return [puissance_mod(ALPHABET.index(c), e, n) for c in mot]


def rsa_dechiffrer_mot(nombres, d, n):
    """Déchiffre une suite de nombres en lettres ('?' si le résultat n'est pas dans 0..25)."""
    mot = ""
    for c in nombres:
        m = puissance_mod(c, d, n)
        if 0 <= m <= 25:
            mot += ALPHABET[m]
        else:
            mot += "?"
    return mot


def rsa_factoriser(n):
    """Casse RSA : cherche p en essayant les diviseurs 2, 3, 4...
    Renvoie (p, q) avec n = p x q, ou None si n est premier."""
    i = 2
    while i * i <= n:
        if n % i == 0:
            return i, n // i
        i += 1
    return None


def rsa_casser(n, e):
    """À partir de la clé publique seule (n, e), retrouve p, q, phi puis d.
    Renvoie (p, q, phi, d)."""
    facteurs = rsa_factoriser(n)
    if facteurs is None:
        raise ValueError(f"{n} est premier : on ne peut pas le factoriser.")
    p, q = facteurs
    phi = (p - 1) * (q - 1)
    if not rsa_verifier_e(e, phi):
        raise ValueError(f"e = {e} n'est pas valable pour phi = {phi}.")
    d = rsa_trouver_d(e, phi)
    if d is None:
        raise ValueError("Impossible de trouver d.")
    return p, q, phi, d


# ======================================================================
#  BRIQUE 3 - PARTIE B : EMPREINTES SHA-256 (bibliothèque standard hashlib)
# ======================================================================
def sha256_texte(texte):
    """Empreinte SHA-256 d'un texte (en hexadécimal, 64 caractères)."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin):
    """Empreinte SHA-256 d'un fichier, lu par blocs (marche aussi pour les gros fichiers)."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        while True:
            bloc = f.read(65536)
            if not bloc:
                break
            h.update(bloc)
    return h.hexdigest()


def comparer_fichiers(chemin1, chemin2):
    """Renvoie (identiques ?, empreinte 1, empreinte 2)."""
    h1 = sha256_fichier(chemin1)
    h2 = sha256_fichier(chemin2)
    return h1 == h2, h1, h2


def retrouver_mot_de_passe(empreinte):
    """Bonus : essaie AAAA, AAAB... jusqu'à ZZZZ et garde le mot dont l'empreinte
    SHA-256 est la même. Renvoie (mot ou None, nombre d'essais)."""
    empreinte = empreinte.strip().lower()
    essais = 0
    for a in ALPHABET:
        for b in ALPHABET:
            for c in ALPHABET:
                for d in ALPHABET:
                    mot = a + b + c + d
                    essais += 1
                    if sha256_texte(mot) == empreinte:
                        return mot, essais
    return None, essais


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


def demander_nombres(message):
    """Suite de nombres entiers séparés par des espaces (ou des virgules)."""
    while True:
        morceaux = input(message).replace(",", " ").split()
        try:
            nombres = [int(x) for x in morceaux]
        except ValueError:
            print("  -> Uniquement des nombres entiers séparés par des espaces.")
            continue
        if len(nombres) > 0:
            return nombres
        print("  -> Entre au moins un nombre.")


def demander_choix(message, choix_possibles):
    while True:
        choix = input(message).strip().lower()
        if choix in choix_possibles:
            return choix
        print("  -> Choix possibles :", ", ".join(choix_possibles))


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
    resultats = cesar_force_brute(message)
    print("\nLes 3 clés les plus probables :")
    for k, texte, score in resultats[:3]:
        print(f"  k = {k:2d}  (score {score:6.1f}) : {texte}")
    k, texte = resultats[0][0], resultats[0][1]
    print(f"\n>>> Meilleure clé : k = {k}")
    print(f">>> Texte déchiffré : {texte}")
    if resultats[0][2] < 1.5 * resultats[1][2]:
        print("(Résultat peu sûr : message court ? Regarde aussi les autres lignes.)")
    if input("\nAfficher les 25 clés ? (o/n) : ").strip().lower() == "o":
        for k, texte, _ in sorted(resultats):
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


def action_rsa_cles():
    print("--- RSA : fabriquer les clés ---")
    p = demander_entier("p (nombre premier) : ", minimum=2)
    q = demander_entier("q (nombre premier, différent de p) : ", minimum=2)
    e = demander_entier("e : ", minimum=2)
    try:
        n, phi, d = rsa_fabriquer_cles(p, q, e)
    except ValueError as erreur:
        print("  ->", erreur)
        return
    print()
    print(f"n   = p x q = {p} x {q} = {n}")
    print(f"phi = (p - 1) x (q - 1) = {p - 1} x {q - 1} = {phi}")
    print(f"e   = {e} : aucun nombre de 2 à {e} ne divise à la fois {e} et {phi}  -> e est valable")
    print(f"d   : premier d tel que (e x d) mod phi = 1  ->  d = {d}")
    print(f"      vérification : {e} x {d} = {e * d}  et  {e * d} mod {phi} = {(e * d) % phi}")
    print()
    print(f"Clé publique (n, e) = ({n}, {e})")
    print(f"Clé privée   (n, d) = ({n}, {d})")
    if n <= 25:
        print("Attention : n <= 25, on ne pourra pas chiffrer les 26 lettres (il faut n > 25).")


def action_rsa_chiffrer():
    print("--- RSA : chiffrer avec la clé publique (n, e) ---")
    type_message = demander_choix("a. un mot (lettre par lettre)   b. un nombre : ", ("a", "b"))
    n = demander_entier("n : ", minimum=2)
    e = demander_entier("e : ", minimum=2)
    if type_message == "a":
        if n <= 25:
            print("  -> Il faut n > 25 pour chiffrer des lettres.")
            return
        mot = demander_texte_az("Mot : ")
        print("\nLettre  m   c = m^e mod n")
        resultat = []
        for lettre in mot:
            m = ALPHABET.index(lettre)
            c = rsa_chiffrer_nombre(m, e, n)
            resultat.append(c)
            print(f"  {lettre}    {m:2d}   {c}")
        print("\nRésultat :", " ".join(str(c) for c in resultat))
    else:
        m = demander_entier("Nombre m : ", minimum=0)
        if m >= n:
            print("  -> Il faut m < n.")
            return
        print(f"c = {m}^{e} mod {n} = {rsa_chiffrer_nombre(m, e, n)}")


def action_rsa_dechiffrer():
    print("--- RSA : déchiffrer avec la clé privée (n, d) ---")
    type_message = demander_choix("a. une suite de nombres (un par lettre)   b. un seul nombre : ", ("a", "b"))
    n = demander_entier("n : ", minimum=2)
    d = demander_entier("d : ", minimum=1)
    if type_message == "a":
        nombres = demander_nombres("Message chiffré (nombres séparés par des espaces) : ")
        print("\n  c    m = c^d mod n   lettre")
        for c in nombres:
            m = rsa_dechiffrer_nombre(c, d, n)
            lettre = ALPHABET[m] if 0 <= m <= 25 else "?"
            print(f"{c:5d}   {m:5d}           {lettre}")
        print("\nMot déchiffré :", rsa_dechiffrer_mot(nombres, d, n))
    else:
        c = demander_entier("Nombre c : ", minimum=0)
        print(f"m = {c}^{d} mod {n} = {rsa_dechiffrer_nombre(c, d, n)}")


def action_rsa_casser():
    print("--- RSA : casser avec la clé publique seule (n, e) ---")
    n = demander_entier("n : ", minimum=2)
    e = demander_entier("e : ", minimum=2)
    nombres = demander_nombres("Message chiffré (nombres séparés par des espaces) : ")
    try:
        p, q, phi, d = rsa_casser(n, e)
    except ValueError as erreur:
        print("  ->", erreur)
        return
    print()
    print(f"1. Diviseurs essayés : 2, 3, 4... -> premier diviseur trouvé : p = {p}")
    print(f"2. q = n / p = {n} / {p} = {q}")
    print(f"3. phi = (p - 1) x (q - 1) = {p - 1} x {q - 1} = {phi}")
    print(f"4. d : premier d tel que ({e} x d) mod {phi} = 1  ->  d = {d}")
    print(f"5. Clé privée retrouvée : (n, d) = ({n}, {d})")
    print("\nMot déchiffré :", rsa_dechiffrer_mot(nombres, d, n))


def action_sha_texte():
    print("--- SHA-256 d'un texte ---")
    texte = input("Texte (peut être vide) : ")
    print("Empreinte :", sha256_texte(texte))


def action_sha_fichier():
    print("--- SHA-256 d'un fichier ---")
    chemin = input("Chemin du fichier : ").strip()
    try:
        print("Empreinte :", sha256_fichier(chemin))
    except OSError:
        print("  -> Fichier introuvable ou illisible.")


def action_comparer_fichiers():
    print("--- Comparer deux fichiers ---")
    chemin1 = input("Premier fichier : ").strip()
    chemin2 = input("Deuxième fichier : ").strip()
    try:
        identiques, h1, h2 = comparer_fichiers(chemin1, chemin2)
    except OSError:
        print("  -> Un des fichiers est introuvable ou illisible.")
        return
    print("Empreinte 1 :", h1)
    print("Empreinte 2 :", h2)
    if identiques:
        print("Résultat : les deux fichiers sont IDENTIQUES.")
    else:
        print("Résultat : les fichiers sont DIFFÉRENTS (l'un a été modifié).")


def action_mot_de_passe():
    print("--- Retrouver un mot de passe de 4 lettres majuscules (bonus) ---")
    empreinte = input("Empreinte SHA-256 (64 caractères hexadécimaux) : ").strip().lower()
    chiffres_hexa = "0123456789abcdef"
    valide = len(empreinte) == 64
    for c in empreinte:
        if c not in chiffres_hexa:
            valide = False
    if not valide:
        print("  -> Une empreinte SHA-256 fait 64 caractères hexadécimaux (0-9, a-f).")
        return
    print("Recherche de AAAA à ZZZZ (456 976 essais)...")
    debut = time.time()
    mot, essais = retrouver_mot_de_passe(empreinte)
    duree = time.time() - debut
    if mot is None:
        print(f"Aucun mot de 4 lettres majuscules ne correspond ({essais} essais, {duree:.2f} s).")
    else:
        print(f"Mot de passe trouvé : {mot}   ({essais} essais, {duree:.2f} s)")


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
 Brique 3 - RSA jouet
  8. RSA : fabriquer les clés (p, q, e -> n, phi, d)
  9. RSA : chiffrer (clé publique)
 10. RSA : déchiffrer (clé privée)
 11. RSA : casser (clé publique seule)
 Brique 3 - SHA-256
 12. Empreinte d'un texte
 13. Empreinte d'un fichier
 14. Comparer deux fichiers
 15. Retrouver un mot de passe de 4 lettres (bonus)
  0. Quitter"""

ACTIONS = {
    "1": action_cesar,
    "2": action_force_brute,
    "3": action_substitution,
    "4": action_transposition,
    "5": action_vigenere,
    "6": action_casseur_connu,
    "7": action_casseur_inconnu,
    "8": action_rsa_cles,
    "9": action_rsa_chiffrer,
    "10": action_rsa_dechiffrer,
    "11": action_rsa_casser,
    "12": action_sha_texte,
    "13": action_sha_fichier,
    "14": action_comparer_fichiers,
    "15": action_mot_de_passe,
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
