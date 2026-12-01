"""Ligne de commande : ``frvalid <type> <valeur> [<valeur> ...]``.

Exemple : ``frvalid siret "732 829 320 00074"``
Code de sortie : 0 si toutes les valeurs sont valides, 1 sinon.
"""

import argparse
import sys

from . import (
    __version__,
    est_code_postal,
    est_iban,
    est_nir,
    est_siren,
    est_siret,
    est_telephone,
    est_tva,
)

VERIFICATEURS = {
    "siren": est_siren,
    "siret": est_siret,
    "tva": est_tva,
    "iban": est_iban,
    "nir": est_nir,
    "cp": est_code_postal,
    "tel": est_telephone,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="frvalid",
        description="Valide des identifiants français (SIREN, SIRET, TVA, IBAN, NIR, code postal, téléphone).",
    )
    parser.add_argument("type", choices=sorted(VERIFICATEURS), help="type d'identifiant")
    parser.add_argument("valeurs", nargs="+", help="valeur(s) à vérifier")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    verifier = VERIFICATEURS[args.type]
    tout_valide = True
    for valeur in args.valeurs:
        ok = verifier(valeur)
        tout_valide &= ok
        print(f"{'✓' if ok else '✗'} {valeur}")
    return 0 if tout_valide else 1


if __name__ == "__main__":
    sys.exit(main())
