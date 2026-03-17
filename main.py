import random
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print

console = Console()

# =============================
# DADOS DO JOGO
# =============================

enemies = {
    "Goblin": {"health": 40, "attack": 6, "level": 1},
    "Orc": {"health": 70, "attack": 12, "level": 2},
    "Troll": {"health": 120, "attack": 18, "level": 3},
    "Dragon": {"health": 200, "attack": 25, "level": 5},
    "Bandit": {"health": 50, "attack": 8, "level": 1},
}

enemy_spawn = [
    "Goblin",
    "Goblin",
    "Goblin",
    "Bandit",
    "Bandit",
    "Orc",
    "Orc",
    "Troll",
    "Dragon",
]

classes = {
    "Guerreiro": {"health": 130, "attack": 12},
    "Mago": {"health": 90, "attack": 16},
    "Arqueiro": {"health": 100, "attack": 14},
}

loot_table = ["Poção de Vida", "Moedas", "Espada Enferrujada", None]

# =============================
# UTILIDADES
# =============================


def ask_int(msg):
    while True:
        try:
            return int(input(msg))
        except ValueError:
            print("[red]Digite um número válido[/red]")


def health_bar(current, maximum):

    percent = int((current / maximum) * 20)
    bar = "█" * percent + "-" * (20 - percent)

    console.print(f"[green]Vida[/green]: [{bar}] {current}/{maximum}")


# =============================
# SAVE / LOAD
# =============================


def save_game(character):

    with open("savegame.json", "w") as file:
        json.dump(character, file)

    console.print("[green]Jogo salvo com sucesso![/green]")


def load_game():

    try:
        with open("savegame.json", "r") as file:
            character = json.load(file)

        console.print("[green]Jogo carregado![/green]")
        return character

    except:
        console.print("[red]Nenhum save encontrado[/red]")
        return None


# =============================
# PERSONAGEM
# =============================


def create_character():

    name = input("Nome: ")
    surname = input("Sobrenome: ")

    table = Table(title="Escolha sua Classe")

    table.add_column("ID")
    table.add_column("Classe")

    class_list = list(classes.keys())

    for i, c in enumerate(class_list, 1):
        table.add_row(str(i), c)

    console.print(table)

    while True:

        choice = ask_int("Classe: ")

        if 1 <= choice <= len(class_list):
            player_class = class_list[choice - 1]
            break

    stats = classes[player_class]

    character = {
        "name": name,
        "surname": surname,
        "class": player_class,
        "health": stats["health"],
        "max_health": stats["health"],
        "attack": stats["attack"],
        "level": 1,
        "xp": 0,
        "inventory": [],
    }

    console.print(Panel(f"[green]{player_class} criado com sucesso![/green]"))

    return character


# =============================
# INIMIGO
# =============================


def create_enemy():

    name = random.choice(enemy_spawn)
    enemy = enemies[name].copy()

    return name, enemy


# =============================
# LEVEL UP
# =============================


def check_level_up(character):

    while True:

        xp_needed = character["level"] * 50

        if character["xp"] < xp_needed:
            break

        character["xp"] -= xp_needed
        character["level"] += 1
        character["attack"] += 3
        character["max_health"] += 10
        character["health"] = character["max_health"]

        console.print(Panel("[yellow]LEVEL UP![/yellow]"))


# =============================
# LOOT
# =============================


def drop_loot(character):

    item = random.choice(loot_table)

    if item:

        character["inventory"].append(item)

        console.print(f"[yellow]Você encontrou: {item}[/yellow]")


# =============================
# BATALHA
# =============================


def battle(character):

    enemy_name, enemy = create_enemy()

    console.print(Panel(f"[red]⚔ Um {enemy_name} apareceu![/red]"))

    while enemy["health"] > 0 and character["health"] > 0:

        health_bar(character["health"], character["max_health"])

        print("1. Atacar")
        print("2. Fugir")

        option = ask_int("Ação: ")

        if option == 1:

            damage = character["attack"]

            if random.random() < 0.2:
                damage *= 2
                console.print("[bold yellow]CRÍTICO![/bold yellow]")

            enemy["health"] -= damage

            console.print(f"[yellow]Você causou {damage} de dano[/yellow]")

        elif option == 2:

            console.print("[cyan]Você tentou fugir...[/cyan]")

            if random.random() < 0.5:
                console.print("[green]Você conseguiu fugir![/green]")
                return

            console.print("[red]Falhou em fugir![/red]")

        if enemy["health"] <= 0:

            console.print(Panel("[green]INIMIGO DERROTADO![/green]"))

            xp = enemy["level"] * 15
            character["xp"] += xp

            console.print(f"XP ganho: {xp}")

            drop_loot(character)

            check_level_up(character)

            return

        damage = enemy["attack"]

        character["health"] -= damage

        console.print(f"[red]{enemy_name} causou {damage} de dano![/red]")

        if character["health"] <= 0:

            console.print(Panel("[bold red]VOCÊ MORREU[/bold red]"))
            exit()


# =============================
# EXPLORAÇÃO
# =============================


def explore(character):

    console.print(Panel("[cyan]Você encontrou uma floresta misteriosa[/cyan]"))

    print("1. Entrar na floresta")
    print("2. Voltar")

    option = ask_int("Escolha: ")

    if option == 1:
        battle(character)


# =============================
# STATUS
# =============================


def show_status(character):

    text = f"""
Nome: {character['name']} {character['surname']}
Classe: {character['class']}
Level: {character['level']}
Ataque: {character['attack']}
XP: {character['xp']}
"""

    console.print(Panel(text, title="STATUS"))


# =============================
# INVENTÁRIO
# =============================


def show_inventory(character):

    table = Table(title="Inventário")

    table.add_column("#")
    table.add_column("Item")

    if not character["inventory"]:
        console.print("[red]Inventário vazio[/red]")
        return

    for i, item in enumerate(character["inventory"], 1):
        table.add_row(str(i), item)

    console.print(table)


# =============================
# MENU DO JOGO
# =============================


def game_loop(character):

    while True:

        table = Table(title="MENU DO JOGO")

        table.add_column("Opção")
        table.add_column("Ação")

        table.add_row("1", "Explorar")
        table.add_row("2", "Status")
        table.add_row("3", "Inventário")
        table.add_row("4", "Salvar")
        table.add_row("5", "Sair")

        console.print(table)

        option = ask_int("Escolha: ")

        if option == 1:
            explore(character)

        elif option == 2:
            show_status(character)

        elif option == 3:
            show_inventory(character)

        elif option == 4:
            save_game(character)

        elif option == 5:
            break


# =============================
# MENU PRINCIPAL
# =============================

console.print(
    Panel.fit(
        "[bold yellow]RPG TEXT ADVENTURE[/bold yellow]\n[green]Uma aventura no terminal[/green]"
    )
)

print("1. Novo Jogo")
print("2. Carregar Jogo")
print("3. Sair")

option = ask_int("Escolha: ")

if option == 1:

    character = create_character()
    game_loop(character)

elif option == 2:

    character = load_game()

    if character:
        game_loop(character)
elif option == 3:
    console.print("[cyan]Até a próxima![/cyan]")
    exit()