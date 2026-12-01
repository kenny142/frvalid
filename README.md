# frvalid

Valider et formater les identifiants français, en Python, **sans aucune dépendance**.

| Identifiant | Vérifier | Formater |
|---|---|---|
| SIREN | `est_siren` | `formater_siren` |
| SIRET (exception La Poste incluse) | `est_siret` | `formater_siret` |
| TVA intracommunautaire | `est_tva`, `tva_depuis_siren` | |
| IBAN (tous pays) | `est_iban` | `formater_iban` |
| N° de sécurité sociale (NIR, Corse 2A/2B incluse) | `est_nir` | |
| Code postal | `est_code_postal` | |
| Téléphone | `est_telephone` | `formater_telephone` |

## Installation

```bash
pip install git+https://github.com/<ton-compte>/frvalid
```

## Utilisation en Python

```python
import frvalid as fv

fv.est_siret("732 829 320 00074")       # True
fv.tva_depuis_siren("732829320")         # 'FR44732829320'
fv.est_iban("FR76 3000 6000 0112 3456 7890 189")  # True
fv.formater_telephone("+33612345678")    # '06 12 34 56 78'
fv.formater_telephone("0612345678", international=True)  # '+33 6 12 34 56 78'
```

Les espaces, points et tirets sont ignorés. Les fonctions `est_*` renvoient `True`/`False` ;
les fonctions `formater_*` lèvent `ValueError` si la valeur est invalide.

## En ligne de commande

```bash
frvalid siret "732 829 320 00074" 12345678901234
# ✓ 732 829 320 00074
# ✗ 12345678901234
```

Types : `siren`, `siret`, `tva`, `iban`, `nir`, `cp`, `tel`.
Le code de sortie vaut 0 si tout est valide, 1 sinon : pratique dans un script.

## Limites

Ces fonctions vérifient le **format et la clé de contrôle**, pas l'existence réelle
de l'entreprise, du compte ou de la personne.

## Contribuer

Les contributions sont bienvenues : nouveaux identifiants (RNA, numéro FINESS, plaque
d'immatriculation…), corrections, exemples.

```bash
pip install -e . pytest
pytest
```

## Licence

MIT
