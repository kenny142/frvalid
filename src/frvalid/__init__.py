"""frvalid : valider et formater les identifiants français courants.

Aucune dépendance. Chaque fonction ``est_*`` renvoie ``True`` ou ``False``.
Chaque fonction ``formater_*`` renvoie la valeur au format lisible,
ou lève ``ValueError`` si la valeur est invalide.
"""

import re

__version__ = "0.1.0"

__all__ = [
    "nettoyer",
    "est_siren",
    "est_siret",
    "est_tva",
    "tva_depuis_siren",
    "est_iban",
    "est_nir",
    "est_code_postal",
    "est_telephone",
    "formater_siren",
    "formater_siret",
    "formater_iban",
    "formater_telephone",
]

_SIREN_LA_POSTE = "356000000"


def nettoyer(valeur: str) -> str:
    """Retire espaces, points, tirets et barres, et passe en majuscules."""
    return re.sub(r"[\s.\-/]", "", str(valeur)).upper()


def _luhn(chiffres: str) -> bool:
    total = 0
    for i, c in enumerate(reversed(chiffres)):
        n = int(c)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


# --- SIREN / SIRET ---------------------------------------------------------

def est_siren(valeur: str) -> bool:
    """Numéro SIREN (9 chiffres, clé de Luhn)."""
    v = nettoyer(valeur)
    return len(v) == 9 and v.isdigit() and _luhn(v)


def est_siret(valeur: str) -> bool:
    """Numéro SIRET (14 chiffres, clé de Luhn, exception La Poste incluse)."""
    v = nettoyer(valeur)
    if len(v) != 14 or not v.isdigit():
        return False
    if v.startswith(_SIREN_LA_POSTE) and v != _SIREN_LA_POSTE + "00000":
        # Les établissements de La Poste suivent une règle à part :
        # la somme des chiffres doit être un multiple de 5.
        return sum(int(c) for c in v) % 5 == 0
    return _luhn(v)


# --- TVA intracommunautaire ------------------------------------------------

def tva_depuis_siren(siren: str) -> str:
    """Calcule le numéro de TVA intracommunautaire à partir d'un SIREN."""
    s = nettoyer(siren)
    if not est_siren(s):
        raise ValueError(f"SIREN invalide : {siren!r}")
    cle = (12 + 3 * (int(s) % 97)) % 97
    return f"FR{cle:02d}{s}"


def est_tva(valeur: str) -> bool:
    """Numéro de TVA intracommunautaire français (FR + clé + SIREN)."""
    v = nettoyer(valeur)
    if not re.fullmatch(r"FR\d{11}", v):
        return False
    siren = v[4:]
    return est_siren(siren) and tva_depuis_siren(siren) == v


# --- IBAN ------------------------------------------------------------------

def est_iban(valeur: str) -> bool:
    """IBAN de n'importe quel pays (contrôle modulo 97).

    Pour un IBAN français, vérifie en plus la longueur (27 caractères).
    """
    v = nettoyer(valeur)
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{11,30}", v):
        return False
    if v.startswith("FR") and len(v) != 27:
        return False
    deplace = v[4:] + v[:4]
    nombre = "".join(str(int(c, 36)) for c in deplace)
    return int(nombre) % 97 == 1


# --- Numéro de sécurité sociale (NIR) ---------------------------------------

def est_nir(valeur: str) -> bool:
    """Numéro de sécurité sociale (13 caractères + clé de 2 chiffres).

    Gère les départements corses 2A et 2B.
    """
    v = nettoyer(valeur)
    if not re.fullmatch(r"[12]\d{4}(\d{2}|2A|2B)\d{6}\d{2}", v):
        return False
    corps, cle = v[:13], int(v[13:])
    if "2A" in corps[5:7]:
        corps = corps[:5] + "19" + corps[7:]
    elif "2B" in corps[5:7]:
        corps = corps[:5] + "18" + corps[7:]
    return 97 - (int(corps) % 97) == cle


# --- Code postal / téléphone -----------------------------------------------

def est_code_postal(valeur: str) -> bool:
    """Code postal français (métropole, Corse et outre-mer)."""
    v = nettoyer(valeur)
    if not re.fullmatch(r"\d{5}", v):
        return False
    dep = int(v[:2])
    return 1 <= dep <= 95 or dep in (97, 98)


def _telephone_national(valeur: str) -> str | None:
    v = re.sub(r"[\s.\-()]", "", str(valeur))
    if v.startswith("+33"):
        v = "0" + v[3:]
    elif v.startswith("0033"):
        v = "0" + v[4:]
    if v.startswith("00"):
        return None
    return v if re.fullmatch(r"0[1-9]\d{8}", v) else None


def est_telephone(valeur: str) -> bool:
    """Numéro de téléphone français (06…, 01…, +33…, 0033…)."""
    return _telephone_national(valeur) is not None


# --- Formatage -------------------------------------------------------------

def formater_siren(valeur: str) -> str:
    """``732829320`` → ``732 829 320``."""
    v = nettoyer(valeur)
    if not est_siren(v):
        raise ValueError(f"SIREN invalide : {valeur!r}")
    return f"{v[:3]} {v[3:6]} {v[6:]}"


def formater_siret(valeur: str) -> str:
    """``73282932000074`` → ``732 829 320 00074``."""
    v = nettoyer(valeur)
    if not est_siret(v):
        raise ValueError(f"SIRET invalide : {valeur!r}")
    return f"{v[:3]} {v[3:6]} {v[6:9]} {v[9:]}"


def formater_iban(valeur: str) -> str:
    """Groupe l'IBAN par blocs de 4 caractères."""
    v = nettoyer(valeur)
    if not est_iban(v):
        raise ValueError(f"IBAN invalide : {valeur!r}")
    return " ".join(v[i:i + 4] for i in range(0, len(v), 4))


def formater_telephone(valeur: str, international: bool = False) -> str:
    """``0612345678`` → ``06 12 34 56 78`` (ou ``+33 6 12 34 56 78``)."""
    v = _telephone_national(valeur)
    if v is None:
        raise ValueError(f"Téléphone invalide : {valeur!r}")
    if international:
        return "+33 " + v[1] + " " + " ".join(v[i:i + 2] for i in range(2, 10, 2))
    return " ".join(v[i:i + 2] for i in range(0, 10, 2))
