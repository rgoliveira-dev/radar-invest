import pytest

from radar_invest.cnpj import normalizar_cnpj


def test_remove_pontuacao():
    assert normalizar_cnpj("11.222.333/0001-81") == "11222333000181"


def test_cnpj_ja_limpo_continua_igual():
    assert normalizar_cnpj("11222333000181") == "11222333000181"


def test_cnpj_com_tamanho_errado_gera_erro():
    with pytest.raises(ValueError):
        normalizar_cnpj("123")
