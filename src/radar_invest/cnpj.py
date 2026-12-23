def normalizar_cnpj(cnpj: str) -> str:
    digitos = "".join(caractere for caractere in cnpj if caractere.isdigit())
    if len(digitos) != 14:
        raise ValueError(f"CNPJ deve conter exatamente 14 dígitos, veio: {cnpj!r}")
    return digitos
