def este_binar(valoare: str) -> bool:
    return bool(valoare) and all(c in "01" for c in valoare)


def citeste_mesaj(prompt: str) -> str:
    while True:
        valoare = input(prompt).replace(" ", "").strip()
        if este_binar(valoare):
            return valoare
        print("Eroare: introduceti doar cifre binare (0 si 1), sir nevid.")


def citeste_polinom(prompt: str) -> str:
    while True:
        valoare = input(prompt).replace(" ", "").strip()
        if not este_binar(valoare):
            print("Eroare: introduceti doar cifre binare (0 si 1), sir nevid.")
            continue
        if len(valoare) < 2:
            print("Eroare: polinomul generator trebuie sa aiba cel putin 2 biti (grad >= 1).")
            continue
        if valoare[0] != "1":
            print("Eroare: polinomul generator trebuie sa inceapa cu 1.")
            continue
        return valoare


def impartire_mod2(dividend: str, divizor: str) -> str:
    biti = list(dividend)
    lungime_div = len(divizor)

    for i in range(len(dividend) - lungime_div + 1):
        if biti[i] == "1":
            for j in range(lungime_div):
                biti[i + j] = "0" if biti[i + j] == divizor[j] else "1"

    grad = lungime_div - 1
    return "".join(biti[-grad:])


def codifica_crc(mesaj: str, generator: str) -> tuple[str, str, str]:
    grad = len(generator) - 1
    mesaj_extins = mesaj + "0" * grad
    rest = impartire_mod2(mesaj_extins, generator)
    mesaj_codificat = mesaj + rest
    return mesaj_extins, rest, mesaj_codificat


def main() -> None:
    print("=== Codificare CRC ===")
    mesaj = citeste_mesaj("Introduceti mesajul binar: ")
    generator = citeste_polinom("Introduceti polinomul generator (binar): ")

    grad = len(generator) - 1
    mesaj_extins, rest, mesaj_codificat = codifica_crc(mesaj, generator)

    print("\n--- Rezultate ---")
    print(f"Mesaj original:     {mesaj}")
    print(f"Polinom generator:  {generator} (grad {grad})")
    print(f"Mesaj extins:       {mesaj_extins}")
    print(f"Rest (CRC):         {rest}")
    print(f"Mesaj codificat:    {mesaj_codificat}")


if __name__ == "__main__":
    main()
