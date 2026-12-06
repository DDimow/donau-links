"""Unit tests for the configuration validator."""
import copy
import json
import os

from conftest import ROOT
from validate_config import validate

with open(os.path.join(ROOT, "data", "links.json"), encoding="utf-8") as f:
    REAL = json.load(f)


def errors_for(mutate):
    cfg = copy.deepcopy(REAL)
    mutate(cfg)
    return validate(cfg)[0]


def test_real_config_is_valid():
    errors, _ = validate(REAL)
    assert errors == []


def test_duplicate_id():
    assert any("doppelte id" in e for e in errors_for(lambda c: c["links"].append(copy.deepcopy(c["links"][0]))))


def test_insecure_url():
    def m(c): c["links"][0]["url"] = "http://example.org"
    assert any("keine erlaubte Adresse" in e for e in errors_for(m))


def test_javascript_url():
    def m(c): c["links"][0]["url"] = "javascript:alert(1)"
    assert errors_for(m)


def test_unknown_category_and_icon():
    def m(c):
        c["links"][0]["category"] = "nope"
        c["links"][0]["icon"] = "nope"
    errs = errors_for(m)
    assert any("Kategorie" in e for e in errs) and any("Icon" in e for e in errs)


def test_bad_date_and_order():
    def m(c):
        c["links"][0]["expiresAt"] = "31.12.2026"
        c["links"][0]["order"] = "1"
    errs = errors_for(m)
    assert any("expiresAt" in e for e in errs) and any("order" in e for e in errs)


def test_expiry_before_publication():
    def m(c):
        c["links"][0]["publishFrom"] = "2027-02-01"
        c["links"][0]["expiresAt"] = "2027-01-01"
    assert any("vor 'publishFrom'" in e for e in errors_for(m))


def test_missing_image_file():
    def m(c): c["links"][0]["image"] = "assets/images/missing.webp"
    assert any("Bild nicht gefunden" in e for e in errors_for(m))


def test_remote_image_rejected():
    def m(c): c["links"][0]["image"] = "https://tracker.example/pixel.gif"
    assert any("relativer Pfad" in e for e in errors_for(m))


def test_string_boolean_rejected():
    def m(c): c["links"][0]["active"] = "false"
    assert any("true oder false" in e for e in errors_for(m))


def test_missing_legal_links():
    def m(c): del c["site"]["legal"]["privacy"]
    assert any("privacy" in e for e in errors_for(m))
