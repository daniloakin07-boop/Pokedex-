import argparse
import sys
import requests
from functools import lru_cache

LARGURA = 45
STAT_MAXIMO = 255  # maior base stat existente é o HP da Blissey (255)

# Cores ANSI por tipo
CORES_TIPO = {
    "fire": "\033[91m", "water": "\033[94m", "grass": "\033[92m",
    "electric": "\033[93m", "ice": "\033[96m", "fighting": "\033[31m",
    "poison": "\033[95m", "ground": "\033[33m", "flying": "\033[36m",
    "psychic": "\033[35m", "bug": "\033[32m", "rock": "\033[90m",
    "ghost": "\033[35m", "dragon": "\033[34m", "dark": "\033[90m",
    "steel": "\033[37m", "fairy": "\033[95m", "normal": "\033[97m",
}
RESET = "\033[0m"

session = requests.Session()


@lru_cache(maxsize=64)
def buscar_pokemon(identificador):
    url = f"https://pokeapi.co/api/v2/pokemon/{str(identificador).lower().strip()}"
    r = session.get(url, timeout=10)
    if r.status_code == 404:
        return None
    if r.status_code == 429:
        raise requests.exceptions.HTTPError("rate_limit")
    r.raise_for_status()
    return r.json()


def barra(valor, maximo=STAT_MAXIMO, tamanho=20):
    preenchido = int(tamanho * valor / maximo)
    return "█" * preenchido + "░" * (tamanho - preenchido)


def cor_tipo(nome_tipo):
    return CORES_TIPO.get(nome_tipo.lower(), "")


def exibir_pokemon(d):
    nome   = d["name"].capitalize()
    numero = d["id"]
    tipos_coloridos = " | ".join(
        f"{cor_tipo(t['type']['name'])}{t['type']['name'].capitalize()}{RESET}"
        for t in d["types"]
    )
    altura = d["height"] / 10
    peso   = d["weight"] / 10
    habs   = ", ".join(a["ability"]["name"].capitalize() for a in d["abilities"])

    print("\n" + "═" * LARGURA)
    print(f"  #{numero:03d}  {nome}")
    print("═" * LARGURA)
    print(f"  Tipo(s)     : {tipos_coloridos}")
    print(f"  Altura      : {altura} m")
    print(f"  Peso        : {peso} kg")
    print(f"  Habilidades : {habs}")
    print("─" * LARGURA)
    print("  ATRIBUTOS")
    print("─" * LARGURA)

    for stat in d["stats"]:
        nome_stat = stat["stat"]["name"].upper()[:16]
        val       = stat["base_stat"]
        bar       = barra(val)
        print(f"  {nome_stat:<16} {bar} {val:>3}")

    print("═" * LARGURA)


def buscar_e_exibir(entrada):
    print("  Buscando...")
    try:
        dados = buscar_pokemon(entrada)
        if dados is None:
            print(f"  ❌ Pokémon '{entrada}' não encontrado. Tente outro nome ou número.")
        else:
            exibir_pokemon(dados)
    except requests.exceptions.Timeout:
        print("  ❌ Tempo esgotado. Tente novamente.")
    except requests.exceptions.ConnectionError:
        print("  ❌ Sem conexão com a internet.")
    except requests.exceptions.HTTPError as e:
        if "rate_limit" in str(e):
            print("  ❌ Muitas requisições à API. Aguarde um instante e tente de novo.")
        else:
            print(f"  ❌ Erro HTTP: {e}")
    except Exception as e:
        print(f"  ❌ Erro inesperado: {e}")


def main():
    parser = argparse.ArgumentParser(description="Pokédex Terminal")
    parser.add_argument("pokemon", nargs="?", help="Nome ou número do Pokémon (busca direta, sem loop)")
    args = parser.parse_args()

    if args.pokemon:
        buscar_e_exibir(args.pokemon)
        sys.exit(0)

    print("╔═════════════════════════════════════════╗")
    print("║           POKÉDEX  TERMINAL             ║")
    print("║  Use 'sair' para encerrar               ║")
    print("╚═════════════════════════════════════════╝")

    while True:
        entrada = input("\nBuscar Pokémon (nome ou número): ").strip()

        if entrada.lower() in ("sair", "exit", "quit"):
            print("\nAté mais, treinador!")
            break

        if not entrada:
            continue

        buscar_e_exibir(entrada)


if __name__ == "__main__":
    main()