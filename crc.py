VERSIUNE = "V4"
POLINOM_CRC8 = "100000111"  # x^8 + x^2 + x + 1 (CRC-8 standard / 0x07)
GRAD_CRC8 = 8
CARACTERE_BINARE = frozenset("01")
CARACTERE_HEX = frozenset("0123456789abcdefABCDEF")

POLINOAME_CRC8: tuple[dict[str, str], ...] = (
    {"id": "crc8-std", "nume": "CRC-8 Standard / SMBus", "hex": "0x07", "binar": "100000111"},
    {"id": "dvb-s2", "nume": "CRC-8 DVB-S2", "hex": "0xD5", "binar": "111010101"},
    {"id": "poly-31", "nume": "CRC-8 (0x31 · Maxim / NRSC-5)", "hex": "0x31", "binar": "100110001"},
    {"id": "poly-2f", "nume": "CRC-8 (0x2F · AUTOSAR)", "hex": "0x2F", "binar": "100101111"},
    {"id": "poly-9b", "nume": "CRC-8 (0x9B · CDMA2000)", "hex": "0x9B", "binar": "110011011"},
    {"id": "poly-1d", "nume": "CRC-8 (0x1D · SAE-J1850)", "hex": "0x1D", "binar": "100011101"},
)


def normalizeaza_spatii(valoare: str) -> str:
    """Elimina spatiile si caracterele albe folosite pentru grupare/formatare."""
    return "".join(valoare.split())


def formateaza_caractere_invalide(caractere: set[str]) -> str:
    """Formateaza lizibil caracterele invalide detectate intr-un sir."""
    etichete: list[str] = []
    for c in sorted(caractere):
        if c == " ":
            etichete.append("spatiu (' ')")
        elif c == "\t":
            etichete.append("tab ('\\t')")
        elif c in ("\n", "\r"):
            etichete.append(f"linie noua ({c!r})")
        else:
            etichete.append(repr(c))
    return ", ".join(etichete)


def este_binar(valoare: str) -> bool:
    """Returneaza True daca sirul este nevid si contine strict caracterele '0' si '1'."""
    return isinstance(valoare, str) and bool(valoare) and all(c in CARACTERE_BINARE for c in valoare)


def este_hex(valoare: str) -> bool:
    """Returneaza True daca sirul este nevid si contine strict cifre hexazecimale (0-9, A-F)."""
    return isinstance(valoare, str) and bool(valoare) and all(c in CARACTERE_HEX for c in valoare)


def valideaza_sir_binar(
    valoare: str,
    nume: str = "Sirul binar",
    lungime_minima: int = 1,
    lungime_maxima: int | None = None,
) -> None:
    """Valideaza strict un sir binar (nevid, doar '0' si '1', in limitele de lungime)."""
    if not isinstance(valoare, str):
        raise ValueError(f"{nume} trebuie sa fie un sir de caractere (str).")
    if not valoare:
        raise ValueError(f"{nume} nu poate fi gol. Introduceti doar cifre binare (0 si 1).")

    invalide = {c for c in valoare if c not in CARACTERE_BINARE}
    if invalide:
        lista = formateaza_caractere_invalide(invalide)
        raise ValueError(
            f"{nume} contine caractere invalide: {lista}. Sunt permise strict cifrele '0' si '1'."
        )

    if lungime_minima is not None and len(valoare) < lungime_minima:
        raise ValueError(
            f"{nume} are doar {len(valoare)} biti, dar trebuie sa aiba cel putin {lungime_minima} biti."
        )
    if lungime_maxima is not None and len(valoare) > lungime_maxima:
        raise ValueError(
            f"{nume} are {len(valoare)} biti, depasind lungimea maxima permisa de {lungime_maxima} biti."
        )


def valideaza_hex(
    valoare: str,
    nume: str = "Sirul hexazecimal",
    lungime_minima: int = 1,
    lungime_maxima: int | None = None,
) -> None:
    """Valideaza strict un sir hexazecimal fara prefixul '0x'."""
    if not isinstance(valoare, str):
        raise ValueError(f"{nume} trebuie sa fie un sir de caractere (str).")
    if not valoare:
        raise ValueError(f"{nume} nu poate fi gol. Introduceti cifre hexazecimale (0-9, A-F).")

    invalide = {c for c in valoare if c not in CARACTERE_HEX}
    if invalide:
        lista = formateaza_caractere_invalide(invalide)
        raise ValueError(
            f"{nume} contine caractere invalide: {lista}. Sunt permise strict cifrele 0-9 si A-F."
        )

    if lungime_minima is not None and len(valoare) < lungime_minima:
        raise ValueError(
            f"{nume} trebuie sa aiba cel putin {lungime_minima} cifre hexazecimale."
        )
    if lungime_maxima is not None and len(valoare) > lungime_maxima:
        raise ValueError(
            f"{nume} are {len(valoare)} cifre hexazecimale, depasind maximul permis ({lungime_maxima})."
        )


def binar_la_hex(sir_binar: str) -> str:
    valideaza_sir_binar(sir_binar, "Sirul binar")
    numar_cifre_hex = (len(sir_binar) + 3) // 4
    return f"0x{int(sir_binar, 2):0{numar_cifre_hex}X}"


def hex_la_binar(sir_hex: str, numar_biti: int | None = None) -> str:
    """Converteste un sir hexazecimal (cu sau fara prefix '0x') in reprezentare binara."""
    if not isinstance(sir_hex, str):
        raise ValueError("Sirul hexazecimal trebuie sa fie un sir de caractere (str).")
    curat = sir_hex[2:] if sir_hex.startswith(("0x", "0X")) else sir_hex
    valideaza_hex(curat, "Sirul hexazecimal")
    biti_implicit = len(curat) * 4
    valoare_binara = bin(int(curat, 16))[2:]
    tinta = numar_biti if numar_biti is not None else biti_implicit
    if len(valoare_binara) > tinta:
        raise ValueError(
            f"Valoarea hex '0x{curat.upper()}' necesita {len(valoare_binara)} biti "
            f"si depaseste limita de {tinta} biti."
        )
    return valoare_binara.zfill(tinta)


def formateaza_polinom_hex(generator: str) -> str:
    """Returneaza reprezentarea hex standard CRC (fara bitul MSB implicit)."""
    valideaza_generator(generator, verifica_lsb=False)
    return binar_la_hex(generator[1:])


def formateaza_polinom_expresie(generator: str) -> str:
    """Returneaza reprezentarea algebrica a polinomului generator (ex. x^8 + x^2 + x + 1)."""
    valideaza_generator(generator, verifica_lsb=False)
    grad = len(generator) - 1
    termeni: list[str] = []
    for index, bit in enumerate(generator):
        if bit != "1":
            continue
        putere = grad - index
        if putere == 0:
            termeni.append("1")
        elif putere == 1:
            termeni.append("x")
        else:
            termeni.append(f"x^{putere}")
    return " + ".join(termeni)


def text_la_binar(text: str) -> str:
    """Converteste un sir de text (UTF-8) in reprezentare binara (8 biti per octet)."""
    if not isinstance(text, str):
        raise ValueError("Textul de intrare trebuie sa fie un sir de caractere (str).")
    if not text:
        raise ValueError("Textul de intrare nu poate fi gol.")
    octeti = text.encode("utf-8")
    return "".join(f"{octet:08b}" for octet in octeti)


def valideaza_generator(
    generator: str,
    grad_impus: int | None = None,
    verifica_lsb: bool = True,
) -> None:
    """Valideaza polinomul generator in format binar."""
    valideaza_sir_binar(generator, "Polinomul generator")
    if len(generator) < 2:
        raise ValueError(
            f"Polinomul generator are doar {len(generator)} bit; trebuie sa aiba cel putin 2 biti (grad >= 1)."
        )
    if grad_impus is not None and len(generator) != grad_impus + 1:
        mesaj_eroare = (
            f"Pentru CRC-{grad_impus}, polinomul generator in format binar trebuie sa aiba exact "
            f"{grad_impus + 1} biti (grad {grad_impus}, cu MSB=1 si LSB=1). "
            f"Ati introdus {len(generator)} biti."
        )
        if grad_impus == GRAD_CRC8 and len(generator) == GRAD_CRC8:
            mesaj_eroare += (
                " Daca doriti reprezentarea standard pe 8 biti (fara bitul x^8), "
                "folositi formatul hex cu prefix '0x' (de ex. 0x07)."
            )
        raise ValueError(mesaj_eroare)

    probleme_capete: list[str] = []
    if generator[0] != "1":
        probleme_capete.append("bitul cel mai semnificativ (MSB)")
    if verifica_lsb and generator[-1] != "1":
        probleme_capete.append("bitul cel mai putin semnificativ (LSB)")
    if probleme_capete:
        detaliu = " si ".join(probleme_capete)
        verbul = "trebuie sa fie egali cu 1" if len(probleme_capete) == 2 else "trebuie sa fie 1"
        raise ValueError(
            f"Polinomul generator ({generator}) este invalid: {detaliu} {verbul}."
        )


def parseaza_polinom_crc8(valoare: str, verifica_lsb: bool = True) -> str:
    """Valideaza si normalizeaza un polinom CRC-8 in reprezentare binara de 9 biti.

    Accepta:
    - format binar de 9 biti (grad 8, MSB=1, LSB=1), ex: '100000111'
    - format hex standard pe 8 biti (fara bitul x^8 implicit, valoare impara), ex: '0x07'
    """
    if not isinstance(valoare, str):
        raise ValueError("Polinomul generator CRC-8 trebuie sa fie un sir de caractere (str).")
    if not valoare:
        raise ValueError(
            "Polinomul generator CRC-8 nu poate fi gol. "
            "Introduceti 9 biti (ex: 100000111) sau valoare hex pe 8 biti (ex: 0x07)."
        )

    if valoare.startswith(("0x", "0X")):
        parte_hex = valoare[2:]
        if not parte_hex:
            raise ValueError(
                "Lipsesc cifrele hexazecimale dupa prefixul '0x' "
                "(ex: 0x07 pentru polinomul standard CRC-8)."
            )
        valideaza_hex(parte_hex, "Polinomul CRC-8 hex")
        if len(parte_hex) > 2:
            sugestie = ""
            if len(parte_hex) == 3 and parte_hex[0] == "1":
                sugestie = f" (pentru reprezentarea standard omiteti bitul x^8: 0x{parte_hex[1:].upper()})"
            raise ValueError(
                f"Reprezentarea hex standard CRC-8 trebuie sa fie pe 8 biti "
                f"(1-2 cifre hex, interval 0x01 - 0xFF){sugestie}."
            )
        valoare_int = int(parte_hex, 16)
        if verifica_lsb and (valoare_int & 1) == 0:
            raise ValueError(
                f"Polinomul CRC-8 '0x{valoare_int:02X}' este invalid: bitul cel mai putin semnificativ "
                "(LSB) trebuie sa fie 1 (valoare impara, termenul liber +1)."
            )
        return "1" + f"{valoare_int:08b}"

    valideaza_generator(valoare, grad_impus=GRAD_CRC8, verifica_lsb=verifica_lsb)
    return valoare


def citeste_mesaj(
    prompt: str,
    lungime_minima: int = 1,
    lungime_maxima: int | None = None,
    nume: str = "mesajul",
) -> str:
    if lungime_minima < 1:
        raise ValueError("lungime_minima trebuie sa fie cel putin 1.")
    if lungime_maxima is not None and lungime_maxima < lungime_minima:
        raise ValueError("lungime_maxima trebuie sa fie cel putin egala cu lungime_minima.")

    while True:
        brut = input(prompt)
        valoare = normalizeaza_spatii(brut)
        if not brut:
            print(f"Eroare: {nume} nu poate fi gol. Introduceti doar cifre binare (0 si 1).")
            continue
        if not valoare:
            print(
                f"Eroare: ati introdus doar spatii. Introduceti {nume} folosind strict cifrele 0 si 1."
            )
            continue
        try:
            valideaza_sir_binar(
                valoare,
                nume=nume.capitalize(),
                lungime_minima=lungime_minima,
                lungime_maxima=lungime_maxima,
            )
        except ValueError as err:
            if lungime_minima > 1 and este_binar(valoare) and len(valoare) < lungime_minima:
                print(
                    f"Eroare: {nume} are doar {len(valoare)} biti, dar trebuie sa aiba cel putin "
                    f"{lungime_minima} biti (minim 1 bit de date + {lungime_minima - 1} biti CRC)."
                )
            else:
                print(f"Eroare: {err}")
            continue
        return valoare


def citeste_polinom(
    prompt: str,
    implicit: str | None = None,
    grad_impus: int | None = None,
) -> str:
    while True:
        brut = input(prompt)
        valoare = normalizeaza_spatii(brut)
        if not brut:
            if implicit is not None:
                return implicit
            print("Eroare: polinomul generator nu poate fi gol.")
            continue
        if not valoare:
            if implicit is not None:
                print(
                    "Eroare: ati introdus doar spatii. Apasati Enter fara spatii pentru "
                    "valoarea implicita sau introduceti un polinom valid."
                )
            else:
                print("Eroare: ati introdus doar spatii. Introduceti un polinom generator valid.")
            continue
        try:
            if grad_impus == GRAD_CRC8:
                rezultat = parseaza_polinom_crc8(valoare)
                if valoare.startswith(("0x", "0X")):
                    print(
                        f"Polinom CRC-8 acceptat: {rezultat} "
                        f"(grad {GRAD_CRC8}, hex standard: {formateaza_polinom_hex(rezultat)})"
                    )
                return rezultat
            valideaza_generator(valoare, grad_impus=grad_impus)
            return valoare
        except ValueError as err:
            print(f"Eroare: {err}")
            continue


def citeste_pozitii_eroare(prompt: str, lungime_mesaj: int) -> list[int]:
    if lungime_mesaj <= 0:
        raise ValueError("Lungimea mesajului trebuie sa fie strict pozitiva.")

    while True:
        brut = input(prompt).strip()
        if not brut:
            return []
        tokeni = brut.replace(",", " ").split()
        pozitii: list[int] = []
        valid = True
        for token in tokeni:
            if not (token.isascii() and token.isdigit()):
                print(
                    f"Eroare: '{token}' nu este un index intreg nenegativ valid "
                    f"(folositi numere intre 0 si {lungime_mesaj - 1}, separate prin spatiu sau virgula)."
                )
                valid = False
                break
            try:
                poz = int(token)
            except ValueError:
                print(f"Eroare: '{token}' nu poate fi convertit la numar intreg.")
                valid = False
                break
            if not (0 <= poz < lungime_mesaj):
                print(
                    f"Eroare: indexul {poz} este in afara intervalului valid [0, {lungime_mesaj - 1}]."
                )
                valid = False
                break
            pozitii.append(poz)
        if valid:
            pozitii_unice = sorted(set(pozitii))
            if len(pozitii_unice) < len(pozitii):
                print(f"Nota: pozitiile duplicate au fost eliminate -> {pozitii_unice}")
            return pozitii_unice


def impartire_mod2_cu_pasi(dividend: str, divizor: str) -> tuple[str, list[tuple[int, str, str]]]:
    """Executa impartirea modulo-2 (XOR bit cu bit) si returneaza (rest, pasi)."""
    valideaza_sir_binar(dividend, "Dividendul")
    valideaza_generator(divizor, verifica_lsb=False)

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
    valideaza_sir_binar(mesaj, "Mesajul")
    generator_bin = (
        parseaza_polinom_crc8(generator)
        if isinstance(generator, str) and generator.startswith(("0x", "0X"))
        else generator
    )
    valideaza_generator(generator_bin)

    grad = len(generator_bin) - 1
    mesaj_extins = mesaj + "0" * grad
    rest = impartire_mod2(mesaj_extins, generator_bin)
    mesaj_codificat = mesaj + rest
    return mesaj_extins, rest, mesaj_codificat


def codifica_crc8(
    mesaj: str,
    generator: str = POLINOM_CRC8,
) -> tuple[str, str, str, list[tuple[int, str, str]]]:
    """Calculeaza restul CRC-8, cadrul transmis si pasii intermediari XOR."""
    valideaza_sir_binar(mesaj, "Mesajul")
    generator_bin = parseaza_polinom_crc8(generator)

    mesaj_extins = mesaj + "0" * GRAD_CRC8
    rest, pasi = impartire_mod2_cu_pasi(mesaj_extins, generator_bin)
    mesaj_codificat = mesaj + rest
    return mesaj_extins, rest, mesaj_codificat, pasi


def simuleaza_eroare_biti(mesaj: str, pozitii: list[int]) -> str:
    """Inverseaza bitii de la pozitiile specificate (indexare de la 0, din stanga)."""
    valideaza_sir_binar(mesaj, "Mesajul")
    if not isinstance(pozitii, (list, tuple, set)):
        raise ValueError("Lista de pozitii trebuie sa fie o colectie de indici intregi.")

    biti = list(mesaj)
    for poz in pozitii:
        if not isinstance(poz, int) or isinstance(poz, bool):
            raise ValueError(f"Pozitia {poz!r} nu este un numar intreg valid.")
        if not (0 <= poz < len(biti)):
            raise ValueError(f"Pozitia {poz} este in afara intervalului [0, {len(biti) - 1}].")
        biti[poz] = "1" if biti[poz] == "0" else "0"
    return "".join(biti)


def verifica_crc(
    mesaj_primit: str,
    generator: str = POLINOM_CRC8,
) -> tuple[bool, str, list[tuple[int, str, str]]]:
    """Recalculeaza restul modulo-2 la receptie si verifica daca mesajul este valid (rest = 0)."""
    valideaza_sir_binar(mesaj_primit, "Mesajul primit")
    generator_bin = (
        parseaza_polinom_crc8(generator)
        if isinstance(generator, str) and generator.startswith(("0x", "0X"))
        else generator
    )
    valideaza_generator(generator_bin)
    if len(mesaj_primit) < len(generator_bin):
        raise ValueError(
            f"Cadrul primit are doar {len(mesaj_primit)} biti, dar trebuie sa aiba cel putin "
            f"{len(generator_bin)} biti (minim 1 bit de date + {len(generator_bin) - 1} biti CRC)."
        )

    rest, pasi = impartire_mod2_cu_pasi(mesaj_primit, generator_bin)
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
    try:
        mesaj = citeste_mesaj("Introduceti datele binare: ", nume="sirul de date")
        generator = citeste_polinom(
            f"Introduceti polinomul CRC-8 (9 biti sau hex standard, ex. 0x07) "
            f"[Enter = {POLINOM_CRC8} / {formateaza_polinom_hex(POLINOM_CRC8)}]: ",
            implicit=POLINOM_CRC8,
            grad_impus=GRAD_CRC8,
        )
        mesaj_extins, rest, mesaj_codificat, pasi = codifica_crc8(mesaj, generator)
        afiseaza_rezultat_codificare(mesaj, generator, mesaj_extins, rest, mesaj_codificat, pasi)
    except ValueError as err:
        print(f"Eroare la codificare: {err}")


def ruleaza_verificare() -> None:
    print("\n=== Verificare la receptie CRC-8 ===")
    try:
        generator = citeste_polinom(
            f"Introduceti polinomul CRC-8 (9 biti sau hex standard, ex. 0x07) "
            f"[Enter = {POLINOM_CRC8} / {formateaza_polinom_hex(POLINOM_CRC8)}]: ",
            implicit=POLINOM_CRC8,
            grad_impus=GRAD_CRC8,
        )
        mesaj_primit = citeste_mesaj(
            f"Introduceti mesajul primit binar (minim {len(generator)} biti): ",
            lungime_minima=len(generator),
            nume="cadrul primit",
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
    except ValueError as err:
        print(f"Eroare la verificare: {err}")


def ruleaza_flux_complet() -> None:
    print("\n=== Flux complet CRC-8 (Codificare -> Simulare erori -> Verificare) ===")
    try:
        mesaj = citeste_mesaj("Introduceti datele binare: ", nume="sirul de date")
        generator = citeste_polinom(
            f"Introduceti polinomul CRC-8 (9 biti sau hex standard, ex. 0x07) "
            f"[Enter = {POLINOM_CRC8} / {formateaza_polinom_hex(POLINOM_CRC8)}]: ",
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
    except ValueError as err:
        print(f"Eroare in fluxul complet: {err}")


def main() -> None:
    try:
        while True:
            print(f"\n=== CRC-8 {VERSIUNE} (Codificare, Verificare si Validare) ===")
            print("1. Codificare CRC-8 (generare rest si cadru transmis)")
            print("2. Verificare la receptie (mesaj primit)")
            print("3. Flux complet (codificare -> simulare erori -> verificare)")
            print("0. Iesire")
            optiune = input("Alegeti o optiune: ").strip()

            try:
                if optiune == "1":
                    ruleaza_codificare()
                elif optiune == "2":
                    ruleaza_verificare()
                elif optiune == "3":
                    ruleaza_flux_complet()
                elif optiune == "0":
                    print("La revedere!")
                    break
                elif not optiune:
                    print("Eroare: optiunea nu poate fi goala. Alegeti 0, 1, 2 sau 3.")
                else:
                    print(f"Eroare: optiunea '{optiune}' este invalida. Alegeti 0, 1, 2 sau 3.")
            except (ValueError, TypeError) as err:
                print(f"Eroare de validare: {err}. Puteti incerca din nou.")
            except Exception as err:
                print(f"A aparut o eroare neasteptata: {err}. Revenire la meniul principal.")
    except (KeyboardInterrupt, EOFError):
        print("\nInchidere aplicatie.")


if __name__ == "__main__":
    main()
