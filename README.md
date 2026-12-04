# CryptoBox : chiffrement classique en Python

Projet du module **Bio et Sécurisation des Données** (M2 Bioinformatique).

CryptoBox est un outil en ligne de commande qui chiffre, déchiffre et **casse** des messages avec cinq méthodes de cryptographie classique. Tous les algorithmes sont **codés à la main, sans aucune bibliothèque de cryptographie** : uniquement du Python standard.

| Brique | Contenu |
|---|---|
| **Brique 1** | César (+ force brute automatique), substitution, transposition par colonnes |
| **Brique 2** | Vigenère (chiffrer / déchiffrer) + casseur de Vigenère (longueur de clé connue ou inconnue) |

**Auteurs** : Houda Arrahmane LOUHAB ([@lhbhouda](https://github.com/lhbhouda)) et Khaoula DEKHLAFI

---

## Sommaire

1. [Installation et lancement](#1-installation-et-lancement)
2. [Conventions](#2-conventions)
3. [Le menu](#3-le-menu)
4. [César](#4-césar)
5. [Force brute sur César](#5-force-brute-sur-césar)
6. [Substitution](#6-substitution)
7. [Transposition par colonnes](#7-transposition-par-colonnes)
8. [Vigenère](#8-vigenère)
9. [Casseur de Vigenère](#9-casseur-de-vigenère)
10. [Tests](#10-tests)
11. [Comparaison des algorithmes](#11-comparaison-des-algorithmes)
12. [Structure du dépôt](#12-structure-du-dépôt)

---

## 1. Installation et lancement

**Prérequis** : Python 3 (testé sous Ubuntu). Aucune bibliothèque à installer.

```bash
git clone https://github.com/lhbhouda/chiffrement-classique.git
cd chiffrement-classique
python3 cryptobox.py
```

Les messages et les clés sont **saisis à la main** dans le terminal.

---

## 2. Conventions

| Règle | Détail |
|---|---|
| Alphabet | Lettres majuscules `A` à `Z`, numérotées de 0 à 25 (`A = 0`, `B = 1`, ..., `Z = 25`) |
| César, substitution, transposition | Le texte est ramené à `A-Z` : majuscules, accents retirés, espaces et ponctuation supprimés |
| Vigenère | Majuscules sans accents, mais **espaces, chiffres et ponctuation sont recopiés tels quels**. La clé n'avance que sur les lettres |

Exemple de nettoyage : `Clé à l'école` devient `CLE A L'ECOLE` pour Vigenère, et `CLEALECOLE` pour les autres algorithmes.

---

## 3. Le menu


<details>
<summary>Voir la sortie en texte</summary>

```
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
  0. Quitter
Ton choix :
```
</details>

On tape le numéro de l'algorithme, puis `a` pour chiffrer ou `b` pour déchiffrer, puis le message et la clé. Le menu revient après chaque opération, et `0` quitte le programme.

---

## 4. César

### Principe

Chaque lettre est **décalée de `k` positions** dans l'alphabet, avec un retour au début après `Z`. La clé est un entier `k`.

### Formules

$$C = (M + k) \bmod 26$$

$$M = (C - k) \bmod 26$$

où `M` est le numéro de la lettre du message clair et `C` celui de la lettre chiffrée.

### Exemple : `BONJOUR` avec `k = 3`

| Lettre | B | O | N | J | O | U | R |
|---|---|---|---|---|---|---|---|
| `M` | 1 | 14 | 13 | 9 | 14 | 20 | 17 |
| `M + 3` | 4 | 17 | 16 | 12 | 17 | 23 | 20 |
| Chiffrée | E | R | Q | M | R | X | U |

Résultat : `ERQMRXU`. Pour un retour au début : `Y` (24) avec `k = 3` donne `27 mod 26 = 1`, donc `B`.

### Comment c'est codé

```python
def cesar_chiffrer(message, k):
    resultat = ""
    for c in message:
        m = ALPHABET.index(c)               # numéro de la lettre
        resultat += ALPHABET[(m + k) % 26]  # décalage + retour au début
    return resultat

def cesar_dechiffrer(message, k):
    return cesar_chiffrer(message, -k)      # décaler dans l'autre sens
```

Le `%` de Python renvoie toujours un résultat positif, donc `-k` fonctionne sans cas particulier.

### Exécution


<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 1
a. Chiffrer   b. Déchiffrer : a
Message : BONJOUR
Clé k (0 à 25) : 3
Résultat : ERQMRXU
```
</details>

---

## 5. Force brute sur César

### Principe

Il n'y a que **25 clés utiles** (`k = 0` ne change rien, et `k = 26` revient à `k = 0`). On les essaie toutes et l'outil choisit **automatiquement** la plus probable, en notant la lisibilité de chaque résultat.

### Le score de lisibilité

$$\text{score}(T) = \sum_{m \in \text{dictionnaire}} \text{occ}(m, T) \times |m|^2 \; + \; \frac{1}{|T|} \sum_{c \in T} f(c)$$

- **Premier terme** : chaque mot français du dictionnaire trouvé dans le texte rapporte `longueur²` points. Un mot long (`BONJOUR` = 49 points) pèse bien plus qu'une coïncidence de 3 lettres.
- **Second terme** : la moyenne des fréquences françaises `f(c)` des lettres du texte (`E` ≈ 14,7 %, `A` ≈ 7,6 %...). Cela aide quand aucun mot n'est reconnu, surtout sur les longs textes.

La clé qui obtient le meilleur score est affichée en premier. Si le meilleur score n'est pas nettement supérieur au deuxième, l'outil prévient que le résultat est peu sûr (cas des messages très courts).

### Comment c'est codé

```python
def cesar_force_brute(message):
    resultats = []
    for k in range(1, 26):
        texte = cesar_dechiffrer(message, k)
        resultats.append((k, texte, score_lisibilite(texte)))
    resultats.sort(key=lambda r: r[2], reverse=True)   # meilleur score en premier
    return resultats
```

### Exécution


<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 2
Texte chiffré : ERQMRXU

Les 3 clés les plus probables :
  k =  3  (score   53.7) : BONJOUR
  k = 12  (score    6.5) : SFEAFLI
  k =  4  (score    5.8) : ANMINTQ

>>> Meilleure clé : k = 3
>>> Texte déchiffré : BONJOUR

Afficher les 25 clés ? (o/n) : n
```
</details>

**Limite** : sur un message très court ou composé de mots absents du dictionnaire (un prénom, par exemple), la détection peut se tromper. Le dictionnaire `DICTIONNAIRE` en haut du fichier peut être complété librement.

---

## 6. Substitution

### Principe

Chaque lettre de l'alphabet est remplacée par une autre, selon une **clé de 26 lettres toutes différentes** (une permutation de l'alphabet) : `A` est remplacé par la 1re lettre de la clé, `B` par la 2e, etc.

```
Alphabet : A B C D E F G H I J K L M N O P Q R S T U V W X Y Z
Clé      : Q W E R T Y U I O P A S D F G H J K L Z X C V B N M
```

### Formules

On note `K[i]` la lettre de la clé à la position `i`.

$$C_i = K[M_i]$$

$$M_i = K^{-1}[C_i]$$

où `K⁻¹[c]` est la **position** de la lettre `c` dans la clé.

### Exemple : `ATTAQUE` avec la clé `QWERTYUIOPASDFGHJKLZXCVBNM`

| Lettre | A | T | T | A | Q | U | E |
|---|---|---|---|---|---|---|---|
| Position | 0 | 19 | 19 | 0 | 16 | 20 | 4 |
| `K[position]` | Q | Z | Z | Q | J | X | T |

Résultat : `QZZQJXT`.

### Comment c'est codé

```python
def substitution_chiffrer(message, cle):
    resultat = ""
    for c in message:
        resultat += cle[ALPHABET.index(c)]    # position dans l'alphabet -> lettre de la clé
    return resultat

def substitution_dechiffrer(message, cle):
    resultat = ""
    for c in message:
        resultat += ALPHABET[cle.index(c)]    # position dans la clé -> lettre de l'alphabet
    return resultat
```

Une clé est valide si elle contient exactement les 26 lettres, chacune une seule fois (`cle_substitution_valide`).

### Sécurité

Il y a $26! \approx 4{,}03 \times 10^{26}$ clés possibles : la force brute est impossible. En revanche, la substitution garde les **fréquences des lettres** : une analyse de fréquences permet de la casser.

### Exécution


<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 3
a. Chiffrer   b. Déchiffrer : a
Message : ATTAQUE
Clé (26 lettres, toutes différentes) : QWERTYUIOPASDFGHJKLZXCVBNM
Résultat : QZZQJXT
```
</details>

---

## 7. Transposition par colonnes

### Principe

Les lettres ne changent pas, seul leur **ordre** change. La clé est un **mot-clé** :

1. On écrit le message en lignes sous le mot-clé (la dernière ligne est complétée par des `X`).
2. On numérote les colonnes dans l'**ordre alphabétique** des lettres du mot-clé (si une lettre est répétée, la plus à gauche passe en premier).
3. On lit chaque colonne **de haut en bas**, dans cet ordre.

### Formules

Avec `n` lettres et un mot-clé de `c` lettres :

$$\text{lignes} = \left\lceil \frac{n}{c} \right\rceil \qquad \text{nombre de } X \text{ ajoutés} = (-n) \bmod c$$

### Exemple : `RENDEZVOUSAMIDI` avec le mot-clé `PORTE`

```
P O R T E     <- mot-clé
3 2 4 5 1     <- ordre alphabétique (E=1, O=2, P=3, R=4, T=5)
---------
R E N D E
Z V O U S
A M I D I
```

On lit les colonnes dans l'ordre 1, 2, 3, 4, 5 :

| Colonne | 1 (E) | 2 (O) | 3 (P) | 4 (R) | 5 (T) |
|---|---|---|---|---|---|
| Lecture | `ESI` | `EVM` | `RZA` | `NOI` | `DUD` |

Résultat : `ESIEVMRZANOIDUD`.

### Déchiffrement

1. On calcule le nombre de lignes : `n / c` (ici `15 / 5 = 3`).
2. On découpe le message chiffré en `c` blocs de cette taille : `ESI`, `EVM`, `RZA`, `NOI`, `DUD`.
3. On replace chaque bloc dans sa colonne d'origine, selon l'ordre alphabétique du mot-clé.
4. On relit le tableau **ligne par ligne** : `RENDE`, `ZVOUS`, `AMIDI`.

### Comment c'est codé

```python
def ordre_colonnes(mot_cle):
    # indices des colonnes dans l'ordre alphabétique du mot-clé
    return sorted(range(len(mot_cle)), key=lambda i: (mot_cle[i], i))

def transposition_chiffrer(message, mot_cle):
    n_col = len(mot_cle)
    while len(message) % n_col != 0:
        message += "X"                          # complétion de la dernière ligne
    resultat = ""
    for col in ordre_colonnes(mot_cle):
        resultat += message[col::n_col]         # une colonne, de haut en bas
    return resultat
```

La tranche `message[col::n_col]` prend une lettre sur `n_col` en partant de `col` : c'est exactement une colonne du tableau.

### Exécution


<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 4
a. Chiffrer   b. Déchiffrer : a
Message : RENDEZVOUSAMIDI
Mot-clé : PORTE
Résultat : ESIEVMRZANOIDUD
```
</details>

---

## 8. Vigenère

### Principe

Vigenère est un César dont le **décalage change à chaque lettre**, en suivant un mot-clé qui se répète. Une même lettre claire peut donc donner plusieurs lettres chiffrées, ce qui brouille les fréquences.

### Formules

Soit `K` le mot-clé de longueur `L`, et `j` le nombre de lettres déjà traitées (la clé n'avance que sur les lettres) :

$$C_i = (M_i + K_{j \bmod L}) \bmod 26$$

$$M_i = (C_i - K_{j \bmod L}) \bmod 26$$

Les espaces, chiffres et signes de ponctuation sont recopiés sans consommer de lettre de clé.

### Exemple : `ATTAQUE A L'AUBE` avec la clé `CLE` (`C = 2`, `L = 11`, `E = 4`)

| Lettre | A | T | T | A | Q | U | E |
|---|---|---|---|---|---|---|---|
| `M` | 0 | 19 | 19 | 0 | 16 | 20 | 4 |
| Lettre de clé | C (2) | L (11) | E (4) | C (2) | L (11) | E (4) | C (2) |
| `(M + K) mod 26` | 2 | 4 | 23 | 2 | 1 | 24 | 6 |
| Chiffrée | C | E | X | C | B | Y | G |

La clé continue ensuite avec `L`, `E`, `C`... sur `A L'AUBE`, et l'espace et l'apostrophe sont recopiés. Résultat complet : `CEXCBYG L P'CFFG`.

### Comment c'est codé

```python
def vigenere(message, cle, sens):          # sens = +1 chiffrer, -1 déchiffrer
    message = majuscules_sans_accents(message)
    cle = nettoyer(cle)
    resultat = ""
    i = 0                                   # position dans la clé
    for c in message:
        if c in ALPHABET:
            k = ALPHABET.index(cle[i % len(cle)])
            m = ALPHABET.index(c)
            resultat += ALPHABET[(m + sens * k) % 26]
            i += 1                          # la clé n'avance que sur une lettre
        else:
            resultat += c                   # espace, chiffre, ponctuation
    return resultat
```

### Exécution


<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 5
a. Chiffrer   b. Déchiffrer : a
Message : ATTAQUE A L'AUBE
Clé (lettres) : CLE
Résultat : CEXCBYG L P'CFFG
```
</details>

---

## 9. Casseur de Vigenère

### Faiblesse exploitée

La clé **se répète**. Si on connaît sa longueur `L`, les lettres aux positions `j, j+L, j+2L, ...` ont toutes été décalées **par la même lettre de clé** : chaque colonne est donc un simple César. Et en français, la lettre la plus fréquente est le **E** (≈ 14,7 %).

### Méthode (longueur `L` connue)

1. Garder seulement les lettres du texte chiffré.
2. Découper en `L` colonnes : lettres 1, 1+L, 1+2L... dans la colonne 1, lettres 2, 2+L... dans la colonne 2, etc.
3. Dans chaque colonne, repérer la lettre la plus fréquente : c'est un `E` chiffré.
4. Calculer le décalage, qui est la lettre de clé :

$$k_j = (f_j - 4) \bmod 26$$

où `f_j` est le numéro de la lettre la plus fréquente de la colonne `j`, et `4` le numéro de `E`.

5. Assembler les `L` lettres : c'est la clé. On vérifie en déchiffrant : le texte doit être lisible.

### Comment c'est codé

```python
def vigenere_casser(texte, longueur):
    lettres = nettoyer(texte)
    cle = ""
    for i in range(longueur):
        colonne = lettres[i::longueur]                       # colonne i
        frequente = lettre_la_plus_frequente(colonne)        # le "E" chiffré
        decalage = (ALPHABET.index(frequente) - ALPHABET.index("E")) % 26
        cle += ALPHABET[decalage]
    return cle
```

### Exécution : longueur connue (option 6)

Exemple sur un texte d'essai chiffré avec la clé `LUNE` (le texte complet est collé, puis une ligne vide valide la saisie) :


<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 6
Colle le texte, puis appuie sur Entrée sur une ligne vide pour finir.
(ou tape @nom_du_fichier.txt pour lire un fichier)
WU PVJJGSRLNTSCR IDN YE DWVIYWR HF MRGCYG. HPJHMD XRW DCRGWYF,
PPM USXGRW NBRVNBRRE U CVZNRKPL YIFLF QPMFERYF GZHGVP FRW
[... suite du texte chiffré ...]

Longueur de la clé : 4
Clé trouvée : LUNE
Afficher le texte déchiffré pour vérifier ? (o/n) : o

LA CRYPTOGRAPHIE EST LA SCIENCE DU SECRET. DEPUIS DES SIECLES,
LES HOMMES CHERCHENT A PROTEGER LEURS MESSAGES CONTRE LES
[...]
```
</details>

### Bonus : longueur inconnue (option 7)

On essaie `L = 2` à `10`. Pour chaque `L`, le casseur trouve une clé, déchiffre le texte et mesure sa lisibilité par le **pourcentage de mots français très courants** (`LE`, `DE`, `ET`, `QUE`, `EST`...) :

$$\text{score}(L) = 100 \times \frac{\text{nombre de mots courants}}{\text{nombre de mots du texte déchiffré}}$$

La bonne longueur est la **plus petite** qui donne un texte lisible : un multiple de la vraie longueur (ici 8 = 2 × 4) donne aussi un texte presque lisible, car la clé est simplement répétée.


<details>
<summary>Voir la sortie en texte</summary>

```
 L  Clé         Score  Début du texte déchiffré
 2  NE            9.5%  JQ CRWFTOEHAPFYE EQJ LA QSIELSE DS IECPUT. DC
 3  LUU           4.4%  LA VKPPVYXATZHIX XJT NK JLBONCX WL SGMINM. NE
 4  LUNE         39.2%  LA CRYPTOGRAPHIE EST LA SCIENCE DU SECRET. DE
 5  UULUU         2.5%  CA EBPPMHXRTZHIX OJC EK JCKOECX WL SXMREM. NV
 6  NENENU        7.6%  JQ CRWPTOEHAZFYE EQT LA QSIOLSE DS SECPUT. NC
 7  LLYUNUL       3.8%  LJ RBWPVHGNTGYRG XFT LK SLKKEJX WU BTMPEV. WE
 8  YUNELUNE     31.6%  YA CRYPTOTRAPHIE EFT LA SCIEACE DU SECEET. DE
 9  LCUNUBUSL     1.3%  LS VIPIMAGALZFIQ OLC NC JJBHEEG WD SEMBEO. WE
10  BSLULENENU    3.8%  VC EBYFTOERMBHIG EQJ LK CEKONSE DS SQOREV. DC

Longueur probable : 4  (clé : LUNE)
```
</details>

### Limites

- Le texte doit être **assez long** : il faut environ une centaine de lettres par colonne pour que le `E` ressorte (soit plus de 450 mots pour une clé de quelques lettres).
- Le texte doit être en **français** : l'hypothèse « la lettre la plus fréquente est un E » dépend de la langue.
- Si la clé est longue par rapport au texte, les colonnes deviennent trop courtes et la fréquence n'est plus fiable.

---

## 10. Tests

Les exemples de l'énoncé du TP sont tous vérifiés :

| Algorithme | Entrée | Clé | Résultat attendu | Résultat obtenu |
|---|---|---|---|---|
| César | `BONJOUR` | `k = 3` | `ERQMRXU` | OK |
| Substitution | `ATTAQUE` | `QWERTYUIOPASDFGHJKLZXCVBNM` | `QZZQJXT` | OK |
| Transposition | `RENDEZVOUSAMIDI` | `PORTE` | `ESIEVMRZANOIDUD` | OK |
| Vigenère | `ATTAQUE A L'AUBE` | `CLE` | `CEXCBYG L P'CFFG` | OK |
| Vigenère | `LA CLE, 14H` | `TP` | `EP VAX, 14W` | OK |

Pour chaque algorithme, déchiffrer le résultat redonne bien le message d'origine. La force brute de César retrouve automatiquement `k = 3` sur `ERQMRXU`, et le casseur de Vigenère retrouve la clé `LUNE` sur le texte d'essai.

---

## 11. Comparaison des algorithmes

| Algorithme | Type | Nombre de clés | Comment le casser |
|---|---|---|---|
| César | Substitution simple | 25 | Force brute (25 essais) |
| Substitution | Substitution simple | $26! \approx 4 \times 10^{26}$ | Analyse des fréquences des lettres |
| Transposition | Permutation des lettres | Dépend de la longueur du mot-clé | Essayer des longueurs de clé, repérer des mots |
| Vigenère | Substitution polyalphabétique | $26^L$ pour une clé de longueur `L` | Découper en `L` colonnes + analyse des fréquences |

Ces chiffrements sont **historiques** et ne protègent plus rien aujourd'hui. Les systèmes modernes (AES, RSA) reposent sur des algorithmes publics, selon le principe de Kerckhoffs : seule la **clé** est secrète. On ne code jamais soi-même un algorithme de production : on utilise une bibliothèque reconnue.

---

## 12. Structure du dépôt

```
chiffrement-classique/
├── cryptobox.py     # l'outil complet (briques 1 et 2)
└── README.md        # ce fichier

```

### Organisation du code

| Partie du fichier | Fonctions principales |
|---|---|
| Outils | `majuscules_sans_accents`, `nettoyer`, `decouper_mots` |
| César | `cesar_chiffrer`, `cesar_dechiffrer`, `score_lisibilite`, `cesar_force_brute`, `cesar_meilleure_cle` |
| Substitution | `cle_substitution_valide`, `substitution_chiffrer`, `substitution_dechiffrer` |
| Transposition | `ordre_colonnes`, `transposition_chiffrer`, `transposition_dechiffrer` |
| Vigenère | `vigenere`, `vigenere_chiffrer`, `vigenere_dechiffrer` |
| Casseur | `lettre_la_plus_frequente`, `vigenere_casser`, `vigenere_casser_longueur_inconnue`, `longueur_probable`, `score_francais` |
| Interface | `main` et les fonctions `action_...` du menu |
