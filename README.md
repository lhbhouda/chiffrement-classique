# CryptoBox : chiffrement classique en Python

Projet du module **Bio et Sécurisation des Données** (M2 Bioinformatique).

CryptoBox est un outil en ligne de commande qui chiffre, déchiffre et **casse** des messages avec des méthodes de cryptographie classique (César, substitution, transposition, Vigenère), puis avec une version « jouet » de **RSA** et des empreintes **SHA-256**. Tous les algorithmes de chiffrement sont **codés à la main, sans aucune bibliothèque de cryptographie** : uniquement du Python standard. Seule exception, demandée par le TP : les empreintes SHA-256 utilisent le module `hashlib` de la bibliothèque standard.

| Brique | Contenu |
|---|---|
| **Brique 1** | César (+ force brute automatique), substitution, transposition par colonnes |
| **Brique 2** | Vigenère (chiffrer / déchiffrer) + casseur de Vigenère (longueur de clé connue ou inconnue) |
| **Brique 3** | RSA jouet (fabriquer les clés, chiffrer, déchiffrer, casser) + empreintes SHA-256 (texte, fichier, comparaison, mot de passe retrouvé par force brute) |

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
10. [RSA jouet](#10-rsa-jouet)
11. [Empreintes SHA-256](#11-empreintes-sha-256)
12. [Chiffrement hybride et signature numérique](#12-chiffrement-hybride-et-signature-numérique)
13. [Tests](#13-tests)
14. [Comparaison des algorithmes](#14-comparaison-des-algorithmes)
15. [Structure du dépôt](#15-structure-du-dépôt)

---

## 1. Installation et lancement

**Prérequis** : Python 3 (testé sous Ubuntu). Aucune bibliothèque à installer.

```bash
git clone https://github.com/lhbhouda/chiffrement-classique.git
cd chiffrement-classique
python3 part1.py
```

Les messages et les clés sont **saisis à la main** dans le terminal.

---

## 2. Conventions

| Règle | Détail |
|---|---|
| Alphabet | Lettres majuscules `A` à `Z`, numérotées de 0 à 25 (`A = 0`, `B = 1`, ..., `Z = 25`) |
| César, substitution, transposition | Le texte est ramené à `A-Z` : majuscules, accents retirés, espaces et ponctuation supprimés |
| Vigenère | Majuscules sans accents, mais **espaces, chiffres et ponctuation sont recopiés tels quels**. La clé n'avance que sur les lettres |
| RSA (mots) | `A = 0`, ..., `Z = 25`. **Chaque lettre est chiffrée seule** : un mot de 8 lettres donne 8 nombres. Il faut `n > 25` |
| RSA (nombres) | On peut aussi chiffrer un nombre `m` directement, avec `m < n` |
| SHA-256 | Empreinte affichée en hexadécimal minuscule (64 caractères). Les textes sont encodés en UTF-8 |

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
  0. Quitter
Ton choix :
```
</details>

On tape le numéro de l'algorithme, puis (pour les options 1 à 5) `a` pour chiffrer ou `b` pour déchiffrer, puis le message et la clé. Le menu revient après chaque opération, et `0` quitte le programme.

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

## 10. RSA jouet

### Le problème et l'idée

Avec les chiffrements précédents (symétriques), l'émetteur et le destinataire doivent **partager la même clé secrète** à l'avance. Comment la transmettre à quelqu'un qu'on n'a jamais rencontré ?

RSA est un chiffrement **asymétrique** : il utilise **deux clés** liées entre elles.

- la **clé publique** `(n, e)` : on peut la donner à tout le monde, elle sert à **chiffrer** ;
- la **clé privée** `(n, d)` : elle reste secrète, elle sert à **déchiffrer**.

Connaître la clé publique ne permet pas de retrouver la clé privée. Cela repose sur une **fonction à sens unique** : multiplier deux nombres premiers est facile, mais retrouver ces deux nombres à partir du produit est très difficile.

Notre version est un **« jouet »** : les nombres sont minuscules pour pouvoir tout calculer à la main et tout casser en quelques instants.

### Fabriquer les clés

À partir de deux nombres premiers `p` et `q` et d'un nombre `e` :

$$n = p \times q \qquad\qquad \varphi = (p - 1) \times (q - 1)$$

1. **Calculer `n` et `φ`.**
2. **Vérifier `e`** : aucun nombre de 2 à `e` ne doit diviser à la fois `e` et `φ` (c'est-à-dire que `e` est premier avec `φ`).
3. **Trouver `d`** : on essaie `d = 1, 2, 3...` jusqu'à ce que

$$(e \times d) \bmod \varphi = 1$$

**Exemple : `p = 5`, `q = 11`, `e = 3`**

- `n = 5 × 11 = 55` et `φ = 4 × 10 = 40`
- Vérification de `e = 3` : le nombre 2 ne divise pas 3, le nombre 3 divise 3 mais pas 40, donc `e` est valable.
- Recherche de `d` : `3 × 27 = 81` et `81 mod 40 = 1`, donc `d = 27`.
- Clé publique `(n, e) = (55, 3)` et clé privée `(n, d) = (55, 27)`.

Avec `e = 4`, le nombre 2 divise à la fois 4 et 40 : `e` est refusé.

### Puissance modulaire (sans `pow`)

Chiffrer et déchiffrer demandent de calculer `m^e mod n`. Le TP interdit la fonction toute faite : on la code avec une boucle, en **réduisant modulo `n` à chaque étape** pour garder des nombres petits.

$$r_0 = 1 \qquad r_{i+1} = (r_i \times m) \bmod n \qquad \text{(répété } e \text{ fois)}$$

Après `e` répétitions, `r = m^e mod n`.

**Exemple : `9³ mod 55`**

| Étape | Calcul | `r` |
|---|---|---|
| départ | | 1 |
| 1 | `(1 × 9) mod 55` | 9 |
| 2 | `(9 × 9) mod 55 = 81 mod 55` | 26 |
| 3 | `(26 × 9) mod 55 = 234 mod 55` | 14 |

Donc `9³ mod 55 = 14`.

```python
def puissance_mod(m, e, n):
    r = 1
    for _ in range(e):
        r = (r * m) % n      # on réduit modulo n à chaque étape
    return r
```

### Chiffrer et déchiffrer

$$c = m^e \bmod n \qquad\qquad m = c^d \bmod n$$

Cela fonctionne parce que `e` et `d` sont inverses l'un de l'autre modulo `φ` : chiffrer puis déchiffrer redonne `m`.

**Exemple avec la clé `(55, 3)` / `(55, 27)`**

- Chiffrer 9 : `9³ mod 55 = 14`
- Déchiffrer 14 : `14²⁷ mod 55 = 9`

**Pour un mot**, chaque lettre est chiffrée **seule** (`A = 0`, ..., `Z = 25`) :

| Lettre | `m` | `m³ mod 55` |
|---|---|---|
| B | 1 | 1 |
| S | 18 | 2 |
| D | 3 | 27 |

`BSD` donne donc `1 2 27`. Il faut `n > 25` pour que toutes les lettres aient un nombre différent possible.

**Deuxième exemple : `p = 61`, `q = 53`, `e = 17`**

- `n = 3233` et `φ = 60 × 52 = 3120`
- `d = 2753`, car `17 × 2753 = 46801` et `46801 mod 3120 = 1`
- Chiffrer 65 donne `65¹⁷ mod 3233 = 2790`, et déchiffrer 2790 redonne 65.

### Comment c'est codé

| Étape | Fonction |
|---|---|
| calculer `n`, `φ` et `d` | `rsa_fabriquer_cles(p, q, e)` |
| vérifier `e` | `rsa_verifier_e(e, phi)` |
| trouver `d` | `rsa_trouver_d(e, phi)` |
| puissance modulaire | `puissance_mod(m, e, n)` |
| chiffrer / déchiffrer un nombre | `rsa_chiffrer_nombre`, `rsa_dechiffrer_nombre` |
| chiffrer / déchiffrer un mot | `rsa_chiffrer_mot`, `rsa_dechiffrer_mot` |
| casser une clé publique | `rsa_factoriser(n)`, `rsa_casser(n, e)` |

```python
def rsa_verifier_e(e, phi):
    for i in range(2, e + 1):
        if e % i == 0 and phi % i == 0:     # i divise à la fois e et phi
            return False
    return True

def rsa_trouver_d(e, phi):
    d = 1
    while (e * d) % phi != 1:               # on essaie d = 1, 2, 3...
        d += 1
        if d > phi:
            return None
    return d
```

L'outil vérifie aussi que `p` et `q` sont premiers et différents, et affiche un message d'erreur clair si `e` n'est pas valable.

### Exécution : fabriquer les clés (option 8)

<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 8
--- RSA : fabriquer les clés ---
p (nombre premier) : 61
q (nombre premier, différent de p) : 53
e : 17

n   = p x q = 61 x 53 = 3233
phi = (p - 1) x (q - 1) = 60 x 52 = 3120
e   = 17 : aucun nombre de 2 à 17 ne divise à la fois 17 et 3120  -> e est valable
d   : premier d tel que (e x d) mod phi = 1  ->  d = 2753
      vérification : 17 x 2753 = 46801  et  46801 mod 3120 = 1

Clé publique (n, e) = (3233, 17)
Clé privée   (n, d) = (3233, 2753)
```
</details>

### Exécution : chiffrer (option 9)

<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 9
--- RSA : chiffrer avec la clé publique (n, e) ---
a. un mot (lettre par lettre)   b. un nombre : a
n : 3233
e : 17
Mot : BONJOUR

Lettre  m   c = m^e mod n
  B     1   1
  O    14   2549
  N    13   47
  J     9   1972
  O    14   2549
  U    20   3023
  R    17   908

Résultat : 1 2549 47 1972 2549 3023 908
```

Chiffrer un nombre directement :

```
Ton choix : 9
--- RSA : chiffrer avec la clé publique (n, e) ---
a. un mot (lettre par lettre)   b. un nombre : b
n : 3233
e : 17
Nombre m : 65
c = 65^17 mod 3233 = 2790
```
</details>

### Exécution : déchiffrer (option 10)

<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 10
--- RSA : déchiffrer avec la clé privée (n, d) ---
a. une suite de nombres (un par lettre)   b. un seul nombre : a
n : 3233
d : 2753
Message chiffré (nombres séparés par des espaces) : 1 2549 47 1972 2549 3023 908

  c    m = c^d mod n   lettre
    1       1           B
 2549      14           O
   47      13           N
 1972       9           J
 2549      14           O
 3023      20           U
  908      17           R

Mot déchiffré : BONJOUR
```
</details>

### Casser RSA avec une petite clé (option 11)

Quand on connaît **seulement la clé publique `(n, e)`**, la sécurité repose sur la difficulté de factoriser `n`. Avec un petit `n`, c'est immédiat :

1. **Factoriser `n`** : essayer les diviseurs 2, 3, 4... jusqu'à en trouver un, c'est `p`.
2. **Calculer `q`** : `q = n / p`.
3. **Calculer `φ`** : `φ = (p − 1)(q − 1)`.
4. **Retrouver `d`** : premier `d` tel que `(e × d) mod φ = 1`.
5. **Déchiffrer** le message avec `(n, d)`.

```python
def rsa_factoriser(n):
    i = 2
    while i * i <= n:          # inutile d'aller au-delà de la racine carrée de n
        if n % i == 0:
            return i, n // i   # (p, q)
        i += 1
    return None                # n est premier
```

On n'essaie que les diviseurs jusqu'à `√n`, car si `n = p × q`, le plus petit des deux facteurs est forcément `≤ √n`.

<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 11
--- RSA : casser avec la clé publique seule (n, e) ---
n : 3233
e : 17
Message chiffré (nombres séparés par des espaces) : 1 2549 47 1972 2549 3023 908

1. Diviseurs essayés : 2, 3, 4... -> premier diviseur trouvé : p = 53
2. q = n / p = 3233 / 53 = 61
3. phi = (p - 1) x (q - 1) = 52 x 60 = 3120
4. d : premier d tel que (17 x d) mod 3120 = 1  ->  d = 2753
5. Clé privée retrouvée : (n, d) = (3233, 2753)

Mot déchiffré : BONJOUR
```
</details>

### Sécurité et limites

- **Pourquoi la casse est facile ici** : avec `n = 3233`, il suffit d'essayer une cinquantaine de diviseurs. Avec un `n` de **2048 bits** (environ 617 chiffres), factoriser `n` est hors de portée.
- **Chiffrer lettre par lettre est une faiblesse** : une même lettre donne toujours le même nombre (le `O` de `BONJOUR` donne `2549` les deux fois), donc c'est une substitution simple qu'une analyse de fréquences casse. En plus, `A` donne toujours 0 et `B` toujours 1. Le vrai RSA chiffre des blocs de grande taille avec un remplissage aléatoire (padding).
- **On ne code jamais RSA soi-même** pour un usage réel : on utilise une bibliothèque reconnue.

---

## 11. Empreintes SHA-256

### Principe

Une **fonction de hachage** transforme n'importe quelle donnée en une **empreinte** de taille fixe. SHA-256 produit une empreinte de **256 bits**, soit **64 caractères hexadécimaux** (chaque caractère hexadécimal représente 4 bits, et `256 / 4 = 64`).

Pour cette partie, le TP demande d'utiliser la bibliothèque standard : le module `hashlib` de Python.

| Propriété | Signification |
|---|---|
| Déterministe | La même entrée donne toujours la même empreinte |
| Taille fixe | 64 caractères, que le texte fasse 1 lettre ou 1 Go |
| Sens unique | À partir de l'empreinte, on ne peut pas retrouver l'entrée |
| Effet avalanche | Un tout petit changement de l'entrée change complètement l'empreinte |
| Résistant aux collisions | Aucune collision connue (deux entrées différentes de même empreinte) |

**Hacher n'est pas chiffrer** : il n'y a pas de clé, et on ne peut pas « déchiffrer » une empreinte.

### Exemples de référence

| Entrée | Empreinte SHA-256 |
|---|---|
| `abc` | `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad` |
| texte vide | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `BSD` | `49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93` |

**Effet avalanche** : une seule lettre change (`abc` devient `abd`) et l'empreinte n'a plus rien à voir.

```
abc  ->  ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
abd  ->  a52d159f262b2c6ddb724a61840befc36eb30c88877a4030b65cbe86298449c9
```

### Comment c'est codé

```python
import hashlib

def sha256_texte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()

def sha256_fichier(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        while True:
            bloc = f.read(65536)         # lecture par blocs de 64 Ko
            if not bloc:
                break
            h.update(bloc)               # l'empreinte se construit bloc par bloc
    return h.hexdigest()

def comparer_fichiers(chemin1, chemin2):
    h1 = sha256_fichier(chemin1)
    h2 = sha256_fichier(chemin2)
    return h1 == h2, h1, h2
```

Le fichier est lu **par blocs** : cela marche aussi pour un très gros fichier, sans le charger entièrement en mémoire.

### Exécution : empreinte d'un texte (option 12)

<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 12
--- SHA-256 d'un texte ---
Texte (peut être vide) : abc
Empreinte : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```
</details>

### Exécution : empreinte d'un fichier (option 13)

On crée d'abord un petit fichier : `printf 'abc' > exemple1.txt`.

<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 13
--- SHA-256 d'un fichier ---
Chemin du fichier : exemple1.txt
Empreinte : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```
</details>

### Exécution : comparer deux fichiers (option 14)

Deux fichiers sont identiques si et seulement si leurs empreintes sont égales. Si un seul octet a changé, l'empreinte change complètement : c'est ainsi qu'on vérifie l'**intégrité** d'un fichier téléchargé.

<details>
<summary>Voir la sortie en texte</summary>

```
Ton choix : 14
--- Comparer deux fichiers ---
Premier fichier : exemple1.txt
Deuxième fichier : exemple2.txt
Empreinte 1 : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
Empreinte 2 : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
Résultat : les deux fichiers sont IDENTIQUES.
```

Avec un fichier modifié (`abd` au lieu de `abc`) :

```
Ton choix : 14
--- Comparer deux fichiers ---
Premier fichier : exemple1.txt
Deuxième fichier : exemple3.txt
Empreinte 1 : ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
Empreinte 2 : a52d159f262b2c6ddb724a61840befc36eb30c88877a4030b65cbe86298449c9
Résultat : les fichiers sont DIFFÉRENTS (l'un a été modifié).
```
</details>

### Bonus : retrouver un mot de passe de 4 lettres (option 15)

Un site sérieux ne stocke pas les mots de passe, mais leur **empreinte**. Pourtant, un mot de passe **court** se retrouve par **force brute** : on essaie `AAAA`, `AAAB`, ..., `ZZZZ`, on calcule l'empreinte de chaque mot et on la compare à l'empreinte cible.

Le nombre de possibilités est :

$$26^4 = 456\,976$$

et, comme vu pour la force brute en général, le temps vaut `nombre de possibilités ÷ essais par seconde`.

```python
def retrouver_mot_de_passe(empreinte):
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
```

<details>
<summary>Voir la sortie en texte</summary>

Exemple sur l'empreinte du mot `CLES` :

```
Ton choix : 15
--- Retrouver un mot de passe de 4 lettres majuscules (bonus) ---
Empreinte SHA-256 (64 caractères hexadécimaux) : 1f1b63ee6300227375396517ed94acb84f974c5816522768b028cf70a279db85
Recherche de AAAA à ZZZZ (456 976 essais)...
Mot de passe trouvé : CLES   (42711 essais, 0.02 s)
```
</details>

Quelques centaines de milliers d'essais prennent une fraction de seconde. C'est pourquoi les vrais systèmes ajoutent un **sel** aléatoire, différent pour chaque utilisateur, avant de hacher : deux mots de passe identiques n'ont alors pas la même empreinte, et les tables d'empreintes précalculées deviennent inutiles. Et surtout, il faut des mots de passe **longs**, car chaque lettre en plus multiplie le temps de recherche.

---

## 12. Chiffrement hybride et signature numérique

Ces deux notions, vues en cours, ne sont pas codées dans l'outil mais elles montrent à quoi servent RSA et SHA-256 dans la pratique.

### Chiffrement hybride

RSA est **lent**, donc on ne chiffre pas les données avec. On l'utilise seulement pour **transporter une clé AES** tirée au hasard. Les données elles-mêmes sont chiffrées en AES, qui est très rapide. C'est le principe de HTTPS.

1. L'émetteur tire une clé AES au hasard.
2. Il la chiffre avec la **clé publique RSA** du destinataire et l'envoie.
3. Le destinataire retrouve la clé AES avec sa **clé privée**.
4. Les deux échangent ensuite leurs données chiffrées en AES.

On résout ainsi le problème de départ (partager une clé sans s'être rencontrés) sans perdre la vitesse du chiffrement symétrique.

### Signature numérique

**Signer** un document : on calcule son empreinte SHA-256, puis on la **chiffre avec sa clé privée**.

**Vérifier** une signature :

1. hacher le document reçu ;
2. « ouvrir » la signature avec la **clé publique** du signataire pour retrouver l'empreinte ;
3. comparer les deux empreintes : si elles sont égales, la signature est valide.

Cela garantit :

- **l'authenticité** : seul le propriétaire de la clé privée a pu signer ;
- **l'intégrité** : si le document a changé, l'empreinte n'est plus la même ;
- **la non-répudiation** : le signataire ne peut pas nier avoir signé.

Un **certificat** est la signature d'une autorité de certification qui atteste le lien entre une personne (ou un site) et sa clé publique.

---

## 13. Tests

Les exemples des énoncés du TP sont tous vérifiés :

| Algorithme | Entrée | Clé | Résultat attendu | Résultat obtenu |
|---|---|---|---|---|
| César | `BONJOUR` | `k = 3` | `ERQMRXU` | OK |
| Substitution | `ATTAQUE` | `QWERTYUIOPASDFGHJKLZXCVBNM` | `QZZQJXT` | OK |
| Transposition | `RENDEZVOUSAMIDI` | `PORTE` | `ESIEVMRZANOIDUD` | OK |
| Vigenère | `ATTAQUE A L'AUBE` | `CLE` | `CEXCBYG L P'CFFG` | OK |
| Vigenère | `LA CLE, 14H` | `TP` | `EP VAX, 14W` | OK |
| RSA (clés) | `p = 5`, `q = 11`, `e = 3` | | `n = 55`, `φ = 40`, `d = 27` | OK |
| RSA (nombre) | `9`, puis `14` | `(55, 3)`, `(55, 27)` | `9 → 14` et `14 → 9` | OK |
| RSA (mot) | `BSD` | `(55, 3)` | `1 2 27` | OK |
| RSA (clés) | `p = 61`, `q = 53`, `e = 17` | | `n = 3233`, `d = 2753` | OK |
| RSA (nombre) | `65` | `(3233, 17)` | `2790` | OK |
| SHA-256 | `abc` | | `ba7816bf...0015ad` | OK |
| SHA-256 | texte vide | | `e3b0c442...52b855` | OK |
| SHA-256 | `BSD` | | `49d9777d...266d93` | OK |

Pour chaque algorithme de chiffrement, déchiffrer le résultat redonne bien le message d'origine. D'autres vérifications :

- la force brute de César retrouve automatiquement `k = 3` sur `ERQMRXU` ;
- le casseur de Vigenère retrouve la clé `LUNE` sur le texte d'essai ;
- la casse de RSA retrouve `p = 53`, `q = 61` et `d = 2753` à partir de `(3233, 17)` ;
- la comparaison de fichiers distingue deux fichiers identiques de deux fichiers dont un seul caractère diffère ;
- la recherche de mot de passe retrouve `CLES` à partir de son empreinte.

---

## 14. Comparaison des algorithmes

| Algorithme | Type | Nombre de clés | Comment le casser |
|---|---|---|---|
| César | Substitution simple | 25 | Force brute (25 essais) |
| Substitution | Substitution simple | $26! \approx 4 \times 10^{26}$ | Analyse des fréquences des lettres |
| Transposition | Permutation des lettres | Dépend de la longueur du mot-clé | Essayer des longueurs de clé, repérer des mots |
| Vigenère | Substitution polyalphabétique | $26^L$ pour une clé de longueur `L` | Découper en `L` colonnes + analyse des fréquences |
| RSA jouet | Asymétrique (clé publique / privée) | Dépend de `n` (ici quelques milliers) | Factoriser `n` pour retrouver `p`, `q`, `φ` puis `d` |
| SHA-256 | Hachage (pas un chiffrement) | Pas de clé | Force brute sur les entrées courtes (mots de passe) |

Ces chiffrements sont **historiques ou pédagogiques** et ne protègent plus rien aujourd'hui. Les systèmes modernes (AES, RSA avec des clés de 2048 bits) reposent sur des algorithmes publics, selon le principe de Kerckhoffs : seule la **clé** est secrète. On ne code jamais soi-même un algorithme de production : on utilise une bibliothèque reconnue.

---

## 15. Structure du dépôt

```
chiffrement-classique/
├── part1.py         # l'outil complet (briques 1, 2 et 3)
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
| Casseur de Vigenère | `lettre_la_plus_frequente`, `vigenere_casser`, `vigenere_casser_longueur_inconnue`, `longueur_probable`, `score_francais` |
| RSA jouet | `est_premier`, `rsa_verifier_e`, `rsa_trouver_d`, `rsa_fabriquer_cles`, `puissance_mod`, `rsa_chiffrer_nombre`, `rsa_dechiffrer_nombre`, `rsa_chiffrer_mot`, `rsa_dechiffrer_mot`, `rsa_factoriser`, `rsa_casser` |
| SHA-256 | `sha256_texte`, `sha256_fichier`, `comparer_fichiers`, `retrouver_mot_de_passe` |
| Interface | `main` et les fonctions `action_...` du menu |
