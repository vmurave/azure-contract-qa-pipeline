from decimal import Decimal

def parse_de_amount(value: str) -> Decimal:
    return Decimal(value.replace(".", "").replace(",", "."))

def check_net_vat_gross(net: str, vat: str, gross: str, tolerance: str = "0.01") -> bool:
    diff = abs((parse_de_amount(net) + parse_de_amount(vat)) - parse_de_amount(gross))
    return diff <= Decimal(tolerance)

def test_valid_contract_amounts():
    assert check_net_vat_gross("48.000,00", "9.120,00", "57.120,00") is True

def test_invalid_contract_amounts_detected():
    assert check_net_vat_gross("48.000,00", "9.120,00", "60.000,00") is False

def test_rounding_tolerance():
    assert check_net_vat_gross("100,00", "19,00", "119,01") is True
