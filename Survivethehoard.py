import random
import sys

# -------------------------
# Player Setup
# -------------------------
player_hp = 100
max_hp = 100
gun_level = 1
bandages = 0
bleeding = False

# -------------------------
# Game Settings
# -------------------------
total_nights = 10


def get_damage():
    return 5 + (gun_level - 1) * 4


def apply_bleed():
    global player_hp
    if bleeding:
        print("🩸 You are bleeding and lose 5 HP!")
        player_hp -= 5


def stop_bleeding():
    global bleeding, bandages
    if bleeding and bandages > 0:
        bandages -= 1
        bleeding = False
        print("🩹 You used a bandage and stopped bleeding!")
    else:
        print("❌ No bandage or not bleeding.")


# -------------------------
# DAY PHASE
# -------------------------
def day_phase():
    global player_hp, bandages, gun_level

    print("\n--- DAY PHASE ---")
    print(f"HP: {player_hp}/{max_hp} | Gun Level: {gun_level}")
    print(f"Bandages: {bandages}")

    print("\nDistribute your 12 hours:")
    print("Format: HealWounds UpgradeGun FindBandages (must add to 12)")
    print("Heal wounds = 5 HP per hour")
    print("Upgrade gun = 8% chance per hour")
    print("Find bandages = 20% chance per hour")
    print("Enter 8 anytime to quit")
    print("Example: 4 4 4")

    while True:
        user_input = input("> ").strip()

        # Quit option
        if user_input == "8":
            print("👋 Rocks fall and you died.")
            sys.exit()

        try:
            heal, gun, loot = map(int, user_input.split())

            if heal + gun + loot != 12:
                print("❌ Total must equal 12.")
                continue
            break
        except:
            print("❌ Invalid input.")

    # Heal wounds
    heal_amount = heal * 5
    player_hp = min(max_hp, player_hp + heal_amount)
    print(f"❤️ You treated your wounds and recovered {heal_amount} HP")

    # Upgrade gun
    gun_chance = gun * 8
    upgrades = gun_chance // 100
    if random.randint(1, 100) <= gun_chance % 100:
        upgrades += 1

    if upgrades > 0:
        gun_level += upgrades
        print(f"🔫 You improved your weapon by {upgrades} level(s)")

    # Find bandages
    loot_chance = loot * 20
    items = loot_chance // 100
    if random.randint(1, 100) <= loot_chance % 100:
        items += 1

    for _ in range(items):
        bandages += 1
        print("🩹 You found a bandage")


# -------------------------
# NIGHT PHASE
# -------------------------
def night_phase(night):
    global player_hp, bleeding

    print(f"\n🌙 --- NIGHT {night} ---")

    zombie_count = night * 3
    zombie_hp = zombie_count * 10

    print(f"{zombie_count} zombies approach!")

    while zombie_hp > 0 and player_hp > 0:
        print(f"\nYour HP: {player_hp} | Zombies HP: {zombie_hp}")
        print("1. Attack")
        print("2. Use Bandage")
        print("8. Quit Game")

        choice = input("Choose action: ").strip()

        # Quit option
        if choice == "8":
            print("👋 You chose to quit the game.")
            sys.exit()

        apply_bleed()

        if player_hp <= 0:
            break

        if choice == "1":
            dmg = get_damage()
            zombie_hp -= dmg
            print(f"💥 You deal {dmg} damage!")

        elif choice == "2":
            stop_bleeding()

        else:
            print("❌ Invalid action.")
            continue

        # Zombies attack
        if zombie_hp > 0:
            damage = random.randint(5, 12)
            player_hp -= damage
            print(f"🧟 Zombies hit you for {damage} damage!")

            if random.randint(1, 100) <= 5:
                bleeding = True
                print("🩸 You are bleeding!")

    if player_hp <= 0:
        return False

    print(f"✅ You survived night {night}!")
    return True


# -------------------------
# MAIN LOOP
# -------------------------
print("🧟 ZOMBIE SURVIVAL GAME 🧟")
print("Press 8 at any time to quit\n")

for night in range(1, total_nights + 1):
    day_phase()
    survived = night_phase(night)

    if not survived:
        print("\n💀 the zombies have converted you into the hoard. Now infecting the very survivors you were once with")
        break

else:
    print("\n🚁 You have survived the hoard. Now you go on out with others to rescue other people and try and end this nightmare")