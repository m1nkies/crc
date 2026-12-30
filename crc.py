POLINOM_CRC8 = "100000111"  # x^8 + x^2 + x + 1 (CRC-8 standard / 0x07)
GRAD_CRC8 = 8


def este_binar(valoare: str) -> bool:
    return bool(valoare) and all(c in "01" for c in valoare)


def binar_la_hex(sir_binar: str) -> str:
    if not este_binar(sir_binar):
        raise ValueError("Sirul trebuie sa contina doar cifre binare (0 si 1) si sa fie nevid.")
    numar_cifre_hex = (len(sir_binar) + 3) // 4
    return f"0x{int(sir_binar, 2):0{numar_cifre_hex}X}"


def formateaza_polinom_hex(generator: str) -> str:
    """Returneaza reprezentarea hex standard CRC (fara bitul MSB implicit)."""
    return binar_la_hex(generator[1:])


def citeste_mesaj(prompt: str, lungime_minima: int = 1) -> str:
    while True:
        valoare = input(prompt).replace(" ", "").strip()
        if not este_binar(valoare):
            print("Eroare: introduceti doar cifre binare (0 si 1), sir nevid.")
            continue
        if len(valoare) < lungime_minima:
            print(f"Eroare: mesajul trebuie sa aiba cel putin {lungime_minima} biti.")
            continue
        return valoare


def citeste_polinom(
    prompt: str,
    implicit: str | None = None,
    grad_impus: int | None = None,
) -> str:
    while True:
        valoare = input(prompt).replace(" ", "").strip()
        if not valoare and implicit is not None:
            return implicit
        if not este_binar(valoare):
            print("Eroare: introduceti doar cifre binare (0 si 1), sir nevid.")
            continue
        if len(valoare) < 2:
            print("Eroare: polinomul generator trebuie sa aiba cel putin 2 biti (grad >= 1).")
            continue
        if valoare[0] != "1":
            print("Eroare: polinomul generator trebuie sa inceapa cu 1.")
            continue
        if grad_impus is not None and len(valoare) != grad_impus + 1:
            print(
                f"Eroare: pentru CRC-{grad_impus}, polinomul trebuie sa aiba exact "
                f"{grad_impus + 1} biti (grad {grad_impus})."
            )
            continue
        return valoare


def citeste_pozitii_eroare(prompt: str, lungime_mesaj: int) -> list[int]:
    while True:
        brut = input(prompt).strip()
        if not brut:
            return []
        tokeni = brut.replace(",", " ").split()
        pozitii: list[int] = []
        valid = True
        for token in tokeni:
            if not token.isdigit():
                print(f"Eroare: '{token}' nu este un index intreg nenegativ.")
                valid = False
                break
            poz = int(token)
            if not (0 <= poz < lungime_mesaj):
                print(f"Eroare: indexul {poz} este in afara intervalului [0, {lungime_mesaj - 1}].")
                valid = False
                break
            pozitii.append(poz)
        if valid:
            return sorted(set(pozitii))


def valideaza_generator(generator: str, grad_impus: int | None = None) -> None:
    if not este_binar(generator):
        raise ValueError("Polinomul generator trebuie sa contina doar biti 0 si 1.")
    if len(generator) < 2 or generator[0] != "1":
        raise ValueError("Polinomul generator trebuie sa aiba cel putin 2 biti si sa inceapa cu 1.")
    if grad_impus is not None and len(generator) != grad_impus + 1:
        raise ValueError(f"Polinomul generator pentru CRC-{grad_impus} trebuie sa aiba {grad_impus + 1} biti.")


def impartire_mod2_cu_pasi(dividend: str, divizor: str) -> tuple[str, list[tuple[int, str, str]]]:
    """Executa impartirea modulo-2 (XOR bit cu bit) si returneaza (rest, pasi)."""
    if not este_binar(dividend):
        raise ValueError("Dividendul trebuie sa contina doar biti 0 si 1.")
    valideaza_generator(divizor)

    biti = list(dividend)
    lungime_div = len(divizor)
    grad = lungime_div - 1
    pasi: list[tuple[int, str, str]] = []

    for i in range(len(dividend) - lungime_div + 1):
        if biti[i] == "1":
            fereastra_inainte = "".join(biti[i : i + lungime_div])
            for j in range(lungime_div):
                biti[i + j] = "0" if biti[i + j] == divizor[j] else "1"
            fereastra_dupa = "".join(biti[i : i + lungime_div])
            pasi.append((i, fereastra_inainte, fereastra_dupa))

    rest = "".join(biti[-grad:]).zfill(grad)
    return rest, pasi


def impartire_mod2(dividend: str, divizor: str) -> str:
    rest, _ = impartire_mod2_cu_pasi(dividend, divizor)
    return rest


def codifica_crc(mesaj: str, generator: str = POLINOM_CRC8) -> tuple[str, str, str]:
    if not este_binar(mesaj):
        raise ValueError("Mesajul trebuie sa contina doar biti 0 si 1.")
    valideaza_generator(generator)

    grad = len(generator) - 1
    mesaj_extins = mesaj + "0" * grad
    rest = impartire_mod2(mesaj_extins, generator)
    mesaj_codificat = mesaj + rest
    return mesaj_extins, rest, mesaj_codificat


def codifica_crc8(
    mesaj: str,
    generator: str = POLINOM_CRC8,
) -> tuple[str, str, str, list[tuple[int, str, str]]]:
    """Calculeaza restul CRC-8, cadrul transmis si pasii intermediari XOR."""
    if not este_binar(mesaj):
        raise ValueError("Mesajul trebuie sa contina doar biti 0 si 1.")
    valideaza_generator(generator, grad_impus=GRAD_CRC8)

    mesaj_extins = mesaj + "0" * GRAD_CRC8
    rest, pasi = impartire_mod2_cu_pasi(mesaj_extins, generator)
    mesaj_codificat = mesaj + rest
    return mesaj_extins, rest, mesaj_codificat, pasi


def simuleaza_eroare_biti(mesaj: str, pozitii: list[int]) -> str:
    """Inverseaza bitii de la pozitiile specificate (indexare de la 0, din stanga)."""
    if not este_binar(mesaj):
        raise ValueError("Mesajul trebuie sa contina doar biti 0 si 1.")

    biti = list(mesaj)
    for poz in pozitii:
        if not (0 <= poz < len(biti)):
            raise ValueError(f"Pozitia {poz} este in afara intervalului [0, {len(biti) - 1}].")
        biti[poz] = "1" if biti[poz] == "0" else "0"
    return "".join(biti)


def verifica_crc(
    mesaj_primit: str,
    generator: str = POLINOM_CRC8,
) -> tuple[bool, str, list[tuple[int, str, str]]]:
    """Recalculeaza restul modulo-2 la receptie si verifica daca mesajul este valid (rest = 0)."""
    if not este_binar(mesaj_primit):
        raise ValueError("Mesajul primit trebuie sa contina doar biti 0 si 1.")
    valideaza_generator(generator)
    if len(mesaj_primit) < len(generator):
        raise ValueError(
            f"Cadrul primit trebuie sa aiba cel putin {len(generator)} biti "
            f"(minim 1 bit de date + {len(generator) - 1} biti CRC)."
        )

    rest, pasi = impartire_mod2_cu_pasi(mesaj_primit, generator)
    este_valid = all(bit == "0" for bit in rest)
    return este_valid, rest, pasi


def afiseaza_pasi_impartire(
    dividend: str,
    divizor: str,
    pasi: list[tuple[int, str, str]],
) -> None:
    print("\nPasi intermediari (impartire modulo-2 / XOR):")
    print(f"  Dividend: {dividend}")
    print(f"  Divizor:  {divizor}")
    if not pasi:
        print("  (Nu au fost necesare operatii XOR - niciun bit activ '1' in partea de date.)")
        return

    separator = "-" * len(divizor)
    for idx, (poz, inainte, dupa) in enumerate(pasi, start=1):
        print(f"  Pas {idx} (poz. {poz}):")
        print(f"        {inainte}")
        print(f"    XOR {divizor}")
        print(f"        {separator}")
        print(f"        {dupa}")


def afiseaza_rezultat_codificare(
    mesaj: str,
    generator: str,
    mesaj_extins: str,
    rest: str,
    mesaj_codificat: str,
    pasi: list[tuple[int, str, str]],
) -> None:
    grad = len(generator) - 1
    print("\n--- Rezultate codificare CRC-8 ---")
    print(f"Date initiale (binar):   {mesaj} ({len(mesaj)} biti)")
    print(f"Date initiale (hex):     {binar_la_hex(mesaj)}")
    print(f"Polinom generator:       {generator} (grad {grad}, hex standard: {formateaza_polinom_hex(generator)})")
    print(f"Date extinse (+{grad} biti): {mesaj_extins}")
    afiseaza_pasi_impartire(mesaj_extins, generator, pasi)
    print(f"\nRest CRC-8 (binar):      {rest}")
    print(f"Rest CRC-8 (hex):        {binar_la_hex(rest)}")
    print(f"Cadru final (separat):   {mesaj} | {rest}")
    print(f"Cadru final transmis:    {mesaj_codificat} ({len(mesaj_codificat)} biti)")
    print(f"Cadru final (hex):       {binar_la_hex(mesaj_codificat)}")


def afiseaza_rezultat_verificare(
    mesaj_primit: str,
    generator: str,
    este_valid: bool,
    rest: str,
    pasi: list[tuple[int, str, str]],
    mesaj_initial: str | None = None,
    pozitii_erori: list[int] | None = None,
) -> None:
    grad = len(generator) - 1
    print("\n--- Rezultate verificare la receptie ---")
    if mesaj_initial is not None and pozitii_erori:
        print(f"Cadru transmis initial:  {mesaj_initial}")
        print(f"Erori simulate (poz.):   {pozitii_erori}")
    print(f"Mesaj primit (binar):    {mesaj_primit} ({len(mesaj_primit)} biti)")
    print(f"Mesaj primit (hex):      {binar_la_hex(mesaj_primit)}")
    print(f"Polinom generator:       {generator} (grad {grad}, hex standard: {formateaza_polinom_hex(generator)})")
    afiseaza_pasi_impartire(mesaj_primit, generator, pasi)
    print(f"\nRest recalculat (binar): {rest}")
    print(f"Rest recalculat (hex):   {binar_la_hex(rest)}")
    if este_valid:
        print("Status:                  VALID (rest = 0, nu au fost detectate erori)")
    else:
        print("Status:                  CORUPT (rest != 0, au fost detectate erori)")


def ruleaza_codificare() -> None:
    print("\n=== Codificare CRC-8 ===")
    mesaj = citeste_mesaj("Introduceti datele binare: ")
    generator = citeste_polinom(
        f"Introduceti polinomul CRC-8 binar [Enter = {POLINOM_CRC8} / {formateaza_polinom_hex(POLINOM_CRC8)}]: ",
        implicit=POLINOM_CRC8,
        grad_impus=GRAD_CRC8,
    )
    mesaj_extins, rest, mesaj_codificat, pasi = codifica_crc8(mesaj, generator)
    afiseaza_rezultat_codificare(mesaj, generator, mesaj_extins, rest, mesaj_codificat, pasi)


def ruleaza_verificare() -> None:
    print("\n=== Verificare la receptie CRC-8 ===")
    generator = citeste_polinom(
        f"Introduceti polinomul CRC-8 binar [Enter = {POLINOM_CRC8} / {formateaza_polinom_hex(POLINOM_CRC8)}]: ",
        implicit=POLINOM_CRC8,
        grad_impus=GRAD_CRC8,
    )
    mesaj_primit = citeste_mesaj(
        f"Introduceti mesajul primit binar (minim {len(generator)} biti): ",
        lungime_minima=len(generator),
    )
    pozitii_erori = citeste_pozitii_eroare(
        f"Pozitii biti pentru simulare erori (0..{len(mesaj_primit) - 1}, Enter = fara erori noi): ",
        len(mesaj_primit),
    )
    mesaj_initial = mesaj_primit if pozitii_erori else None
    if pozitii_erori:
        mesaj_primit = simuleaza_eroare_biti(mesaj_primit, pozitii_erori)

    este_valid, rest, pasi = verifica_crc(mesaj_primit, generator)
    afiseaza_rezultat_verificare(
        mesaj_primit,
        generator,
        este_valid,
        rest,
        pasi,
        mesaj_initial=mesaj_initial,
        pozitii_erori=pozitii_erori,
    )


def ruleaza_flux_complet() -> None:
    print("\n=== Flux complet CRC-8 (Codificare -> Simulare erori -> Verificare) ===")
    mesaj = citeste_mesaj("Introduceti datele binare: ")
    generator = citeste_polinom(
        f"Introduceti polinomul CRC-8 binar [Enter = {POLINOM_CRC8} / {formateaza_polinom_hex(POLINOM_CRC8)}]: ",
        implicit=POLINOM_CRC8,
        grad_impus=GRAD_CRC8,
    )
    mesaj_extins, rest, mesaj_codificat, pasi_cod = codifica_crc8(mesaj, generator)
    afiseaza_rezultat_codificare(mesaj, generator, mesaj_extins, rest, mesaj_codificat, pasi_cod)

    print("\n--- Simulare canal de transmisie ---")
    pozitii_erori = citeste_pozitii_eroare(
        f"Pozitii biti pentru simulare erori (0..{len(mesaj_codificat) - 1}, Enter = transmisie fara erori): ",
        len(mesaj_codificat),
    )
    mesaj_primit = (
        simuleaza_eroare_biti(mesaj_codificat, pozitii_erori) if pozitii_erori else mesaj_codificat
    )
    este_valid, rest_ver, pasi_ver = verifica_crc(mesaj_primit, generator)
    afiseaza_rezultat_verificare(
        mesaj_primit,
        generator,
        este_valid,
        rest_ver,
        pasi_ver,
        mesaj_initial=mesaj_codificat if pozitii_erori else None,
        pozitii_erori=pozitii_erori,
    )


def main() -> None:
    try:
        while True:
            print("\n=== CRC-8 V2 (Codificare si Verificare) ===")
            print("1. Codificare CRC-8 (generare rest si cadru transmis)")
            print("2. Verificare la receptie (mesaj primit)")
            print("3. Flux complet (codificare -> simulare erori -> verificare)")
            print("0. Iesire")
            optiune = input("Alegeti o optiune: ").strip()

            if optiune == "1":
                ruleaza_codificare()
            elif optiune == "2":
                ruleaza_verificare()
            elif optiune == "3":
                ruleaza_flux_complet()
            elif optiune == "0":
                print("La revedere!")
                break
            else:
                print("Eroare: optiune invalida. Alegeti 0, 1, 2 sau 3.")
    except (KeyboardInterrupt, EOFError):
        print("\nInchidere aplicatie.")


if __name__ == "__main__":
    main()
