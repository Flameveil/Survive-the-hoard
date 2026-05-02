import random
import sys

# =========================================================
# PLAYER STATS
# =========================================================
player_hp = 200
max_hp = 200

gun_level = 1
bandages = 0

bleeding = False
bleed_stacks = 0

crit_chance = 20
crit_multiplier = 2

dodge_chance = 20
accuracy = 90

turn_counter = 0

# 🔥 NEW: COMBAT LOG
combat_log = []
# =========================================================
# GAME SETTINGS
# =========================================================
total_nights = 10
# =========================================================
# EXTRA UTILITY BLOCK (DOES NOT AFFECT GAMEPLAY)
# =========================================================

def debug_player_state():
    """Optional debug function (not used in main loop)"""
    print("\n[DEBUG] PLAYER STATE")
    print(f"HP: {player_hp}/{max_hp}")
    print(f"Gun Level: {gun_level}")
    print(f"Bandages: {bandages}")
    print(f"Bleed Stacks: {bleed_stacks}")
    print(f"Accuracy: {accuracy}")
    print(f"Crit Chance: {crit_chance}")
    print(f"Dodge Chance: {dodge_chance}")


def debug_enemy_state(enemies):
    """Optional debug function for enemies"""
    print("\n[DEBUG] ENEMY STATE")
    for idx, e in enumerate(enemies):
        print(f"{idx+1}. Type: {e['type']} | HP: {e['hp']}")

#Total Enemy hp
def calculate_total_enemy_hp(enemies):
    """Returns total HP of all enemies"""
    total = 0
    for e in enemies:
        total += e["hp"]
    return total

#different enemy types
def count_enemy_types(enemies):
    """Returns a dict of enemy counts"""
    counts = {}
    for e in enemies:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    return counts


def reset_player():
    """Resets player stats (not used in main game)"""
    global player_hp, gun_level, bandages, bleed_stacks
    player_hp = max_hp
    gun_level = 1
    bandages = 0
    bleed_stacks = 0
# =========================================================
# ENEMY TYPES
# =========================================================
enemy_types = {
    "normal": {"hp": 5, "dmg": (1, 4), "bleed": 3},
    "runner": {"hp": 3, "dmg": (3, 6), "bleed": 8},
    "tank": {"hp": 8, "dmg": (2, 4), "bleed": 1},
    "spitter": {"hp": 2, "dmg": (4, 7), "bleed": 5},
}

# =========================================================
# UTILITIES
# =========================================================
def quit_check(x):
    if x.strip() == "64":
        print("👋 Rocks fall you die.")
        sys.exit()

def clamp():
    global player_hp
    player_hp = max(0, min(player_hp, max_hp))

def line():
    print("-" * 60)

def header(text):
    print("\n" + "=" * 60)
    print(text)
    print("=" * 60)

# 🔥 NEW: LOG SYSTEM FUNCTIONS
def add_log(entry):
    combat_log.append(entry)
    if len(combat_log) > 8:
        combat_log.pop(0)

def show_log():
    print("\n📜 COMBAT LOG:")
    if not combat_log:
        print("No events yet.")
    for entry in combat_log:
        print("-", entry)

# =========================================================
# COMBAT SYSTEM
# =========================================================
def base_damage():
    return 5 + (gun_level - 1) * 4

def apply_overflow_damage(enemies, damage):
    """Applies overflow damage to random enemies"""
    while damage > 0 and enemies:
        target = random.choice(enemies)

        if damage >= target["hp"]:
            damage -= target["hp"]
            print(f"💥 Overflow killed {target['type']}")
            enemies.remove(target)
        else:
            target["hp"] -= damage
            print(f"💥 Overflow hit {target['type']} for {damage}")
            damage = 0

def crit():
    return random.randint(1, 100) <= crit_chance

def hit():
    return random.randint(1, 100) <= accuracy

def dodge():
    return random.randint(1, 100) <= dodge_chance

def player_attack(enemy, enemies):
    if not hit():
        print("❌ Miss!")
        return

    dmg = base_damage()

    if crit():
        print("💥 CRITICAL HIT!")
        dmg *= crit_multiplier

    if enemy["type"] == "tank":
        dmg = int(dmg * 0.7)

    print(f"💥 Hit {enemy['type']} for {dmg}")

    # Apply damage
    if dmg >= enemy["hp"]:
        overflow = dmg - enemy["hp"]
        print(f"☠️ {enemy['type'].upper()} killed")
        enemies.remove(enemy)

        # 🔥 NEW: overflow damage spreads
        if overflow > 0:
            apply_overflow_damage(enemies, overflow)

    else:
        enemy["hp"] -= dmg
# =========================================================
# BLEED SYSTEM
# =========================================================
def apply_bleed():
    global player_hp

    if bleed_stacks > 0:
        dmg = bleed_stacks * 3
        player_hp -= dmg
        print(f"🩸 Bleed deals {dmg}")
        add_log(f"Bleed dealt {dmg}")
        clamp()

def inflict_bleed(chance):
    global bleed_stacks

    if random.randint(1, 100) <= chance:
        bleed_stacks += 1
        print("🩸 Bleed stack +1")
        add_log("Gained bleed stack")

def stop_bleed():
    global bleed_stacks, bandages

    if bandages > 0 and bleed_stacks > 0:
        bandages -= 1
        bleed_stacks = 0
        print("🩹 Bleeding stopped")
        add_log("Stopped bleeding")
    else:
        print("❌ Cannot stop bleeding")

# =========================================================
# RANDOM EVENTS
# =========================================================
def random_event():
    global player_hp, bandages, gun_level, accuracy

    header("🎲 RANDOM EVENT")

    roll = random.randint(1, 8)

    if roll == 1:
        print("🧰 Found supplies (+2 bandages)")
        bandages += 2

    elif roll == 2:
        dmg = random.randint(5, 15)
        print(f"⚠️ Ambush (-{dmg} HP)")
        player_hp -= dmg

    elif roll == 3:
        print("🧍 Survivor helps (+1 bandage)")
        bandages += 1

    elif roll == 4:
        print("🔫 Weapon upgrade")
        gun_level += 1

    elif roll == 5:
        print("💊 Healing (+10 HP)")
        player_hp += 10

    elif roll == 6:
        print("🎯 Accuracy improved")
        accuracy = min(100, accuracy + 5)

    else:
        print("...Nothing happens.")

    clamp()

# =========================================================
# DAY PHASE and order of which it goes in from random events to other stuff
# =========================================================
def day_phase():
    global player_hp, bandages, gun_level

    header("☀️ DAY PHASE")

    print(f"HP: {player_hp}/{max_hp}")
    print(f"Gun: {gun_level} | Bandages: {bandages}")
    print(f"Accuracy: {accuracy}%")

    random_event()

    print("\nDistribute 12 hours:")
    print("Heal Upgrade Loot")
    print("Example: 4 4 4")

    while True:
        inp = input("> ")
        quit_check(inp)

        try:
            h, g, l = map(int, inp.split())
            if h + g + l != 12:
                print("❌ Must equal 12")
                continue
            break
        except:
            print("❌ Invalid input")

    player_hp += h * 20
    clamp()
    print(f"❤️ Healed {h * 20}")

    chance = g * 8
    up = chance // 100
    if random.randint(1, 100) <= chance % 100:
        up += 1

    gun_level += up
    if up:
        print(f"🔫 Gun upgraded by {up}")

    chance = l * 20
    found = chance // 100
    if random.randint(1, 100) <= chance % 100:
        found += 1

    for _ in range(found):
        bandages += 1
        print("🩹 Found bandage")

# =========================================================
# ENEMY SYSTEM
# =========================================================
def spawn_enemies(night):
    enemies = []

    for _ in range(night * 3):
        t = random.choice(list(enemy_types.keys()))
        base = enemy_types[t]

        enemies.append({
            "type": t,
            "hp": base["hp"] + night
        })

    return enemies

def display_enemy_summary(enemies):
    summary = {}

    for e in enemies:
        summary[e["type"]] = summary.get(e["type"], 0) + 1

    print("\n🧟 Enemy Types:")
    for k, v in summary.items():
        print(f"- {k.upper()}: {v}")

def choose_target(enemies):
    print("\n🎯 Choose target:")

    for i, e in enumerate(enemies):
        print(f"{i+1}. {e['type'].upper()} | HP {e['hp']}")

    while True:
        c = input("> ")
        quit_check(c)

        try:
            return enemies[int(c) - 1]
        except:
            print("❌ Invalid")

# =========================================================
# ENEMY TURN
# =========================================================
def enemy_turn(enemies):
    global player_hp

    for e in enemies:
        if dodge():
            print("🕺 Dodged!")
            add_log("Dodged attack")
            continue

        dmg = random.randint(*enemy_types[e["type"]]["dmg"])
        player_hp -= dmg
        print(f"🧟 {e['type']} hits {dmg}")
        add_log(f"{e['type']} hit for {dmg}")

        inflict_bleed(enemy_types[e["type"]]["bleed"])

    clamp()

# =========================================================
# NIGHT PHASE (3 ACTION SYSTEM + LOG OPTION)
# =========================================================
def night_phase(night):
    global player_hp, turn_counter

    header(f"🌙 NIGHT {night}")

    enemies = spawn_enemies(night)

    while enemies and player_hp > 0:
        turn_counter += 1

        line()
        print(f"TURN {turn_counter}")
        print(f"HP: {player_hp} | Bleed: {bleed_stacks}")
        print(f"Enemies: {len(enemies)}")

        display_enemy_summary(enemies)

        for action in range(3):
            if not enemies or player_hp <= 0:
                break

            print(f"\n⚔️ Action {action + 1}/3")
            print("1 Attack  2 Bandage  3 Log  64 Quit")

            c = input("> ")
            quit_check(c)

            apply_bleed()

            if c == "1":
                target = choose_target(enemies)
                player_attack(target, enemies)

                if target["hp"] <= 0:
                    print(f"☠️ {target['type'].upper()} killed")
                    add_log(f"Killed {target['type']}")
                    enemies.remove(target)

            elif c == "2":
                stop_bleed()

            elif c == "3":
                show_log()
                continue

            else:
                print("❌ Invalid action")

        if enemies:
            print("\n🧟 ENEMY TURN")
            enemy_turn(enemies)

        clamp()

    return player_hp > 0

# =========================================================
# ENDINGS
# =========================================================
def lose():
    print("\n💀 the zombies have converted you into the hoard. Now infecting the very survivors you were once with")

def win():
    print("\n🚁 You have survived the hoard. Now you go on out with others to rescue other people and try and end this nightmare")

# =========================================================
# MAIN LOOP
# =========================================================
def main():
    header("🧟 ZOMBIE SURVIVAL GAME")

    for n in range(1, total_nights + 1):
        day_phase()

        if not night_phase(n):
            lose()
            return

    win()

# =========================================================
# RUN
# =========================================================
if __name__ == "__main__":
    main()