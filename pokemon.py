import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def buscar_pokemon(identificador):
    url = f"https://pokeapi.co/api/v2/pokemon/{str(identificador).lower().strip()}"
    r = requests.get(url, timeout=10, verify=False)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()

def barra(valor, maximo=255, tamanho=20):
    preenchido = int(tamanho * valor / maximo)
    return "█" * preenchido + "░" * (tamanho - preenchido)

def exibir_pokemon(d):
    nome   = d["name"].capitalize()
    numero = d["id"]
    tipos  = " | ".join(t["type"]["name"].capitalize() for t in d["types"])
    altura = d["height"] / 10
    peso   = d["weight"] / 10
    habs   = ", ".join(a["ability"]["name"].capitalize() for a in d["abilities"])

    print("\n" + "═" * 45)
    print(f"  #{numero:03d}  {nome}")
    print("═" * 45)
    print(f"  Tipo(s)     : {tipos}")
    print(f"  Altura      : {altura} m")
    print(f"  Peso        : {peso} kg")
    print(f"  Habilidades : {habs}")
    print("─" * 45)
    print("  ATRIBUTOS")
    print("─" * 45)

    for stat in d["stats"]:
        nome_stat = stat["stat"]["name"].upper()[:16]
        val       = stat["base_stat"]
        bar       = barra(val)
        print(f"  {nome_stat:<16} {bar} {val:>3}")

    print("═" * 45)

def main():
    print("╔═════════════════════════════════════════╗")
    print("║           POKÉDEX  TERMINAL             ║")
    print("║  Digite 'sair' a qualquer momento       ║")
    print("╚═════════════════════════════════════════╝")

    while True:
        entrada = input("\n🔍 Buscar Pokémon (nome ou número): ").strip()

        if entrada.lower() in ("sair", "exit", "quit"):
            print("\nAté mais, treinador! 👋")
            break

        if not entrada:
            continue

        print("  Buscando...")
        try:
            dados = buscar_pokemon(entrada)
            if dados is None:
                print(f"  ❌ Pokémon '{entrada}' não encontrado. Tente outro nome ou número.")
            else:
                exibir_pokemon(dados)
        except requests.exceptions.ConnectionError:
            print("  ❌ Sem conexão com a internet.")
        except Exception as e:
            print(f"  ❌ Erro inesperado: {e}")

if __name__ == "__main__":
    main()