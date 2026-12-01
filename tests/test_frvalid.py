import pytest

import frvalid as fv
from frvalid.__main__ import main


def test_siren():
    assert fv.est_siren("732 829 320")
    assert fv.est_siren("552100554")
    assert not fv.est_siren("732829321")
    assert not fv.est_siren("12345")
    assert not fv.est_siren("abcdefghi")


def test_siret():
    assert fv.est_siret("732 829 320 00074")
    assert not fv.est_siret("73282932000075")
    # La Poste : règle de la somme des chiffres multiple de 5
    assert fv.est_siret("35600000000015")
    assert not fv.est_siret("35600000000016")


def test_tva():
    assert fv.tva_depuis_siren("732829320") == "FR44732829320"
    assert fv.est_tva("FR 44 732 829 320")
    assert not fv.est_tva("FR45732829320")
    with pytest.raises(ValueError):
        fv.tva_depuis_siren("123")


def test_iban():
    assert fv.est_iban("FR76 3000 6000 0112 3456 7890 189")
    assert fv.est_iban("DE89370400440532013000")
    assert not fv.est_iban("FR76 3000 6000 0112 3456 7890 188")
    assert not fv.est_iban("FR763000600001123456789018")  # trop court
    assert fv.formater_iban("FR7630006000011234567890189") == "FR76 3000 6000 0112 3456 7890 189"


def test_nir():
    assert fv.est_nir("1 85 05 78 006 084 91")
    assert not fv.est_nir("1 85 05 78 006 084 92")
    # Corse : 2A compte comme 19
    corps = "185052A006084"
    cle = 97 - int(corps.replace("2A", "19")) % 97
    assert fv.est_nir(f"{corps}{cle:02d}")
    assert not fv.est_nir("385057800608491")  # sexe invalide


def test_code_postal():
    assert fv.est_code_postal("75001")
    assert fv.est_code_postal("20000")
    assert fv.est_code_postal("97400")
    assert not fv.est_code_postal("00100")
    assert not fv.est_code_postal("99000")
    assert not fv.est_code_postal("7500")


def test_telephone():
    for tel in ["06 12 34 56 78", "+33 6 12 34 56 78", "0033612345678", "06.12.34.56.78"]:
        assert fv.est_telephone(tel)
        assert fv.formater_telephone(tel) == "06 12 34 56 78"
    assert fv.formater_telephone("0612345678", international=True) == "+33 6 12 34 56 78"
    assert not fv.est_telephone("0012345678")
    assert not fv.est_telephone("061234567")


def test_formatage():
    assert fv.formater_siren("732829320") == "732 829 320"
    assert fv.formater_siret("73282932000074") == "732 829 320 00074"
    with pytest.raises(ValueError):
        fv.formater_siret("1")


def test_cli(capsys):
    assert main(["siren", "732829320"]) == 0
    assert main(["siren", "732829320", "111111111"]) == 1
    out = capsys.readouterr().out
    assert "✓ 732829320" in out and "✗ 111111111" in out
