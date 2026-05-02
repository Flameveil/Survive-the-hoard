import tkinter as tk
from tkinter import messagebox
import random

class ZombieGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Zombie Survival")
        self.root.geometry("600x500")

        # Player stats
        self.max_hp = 100
        self.hp = 100
        self.gun_level = 1
        self.medkits = 0
        self.bandages = 0
        self.bleeding = False

        # Game state
        self.night = 1
        self.total_nights = 10

        self.create_day_ui()

    # -------------------------
    # Utility
    # -------------------------
    def get_damage(self):
        return 5 + (self.gun_level - 1) * 4

    def update_stats(self):
        self.stats_label.config(
            text=f"HP: {self.hp}/{self.max_hp} | Gun: {self.gun_level} | Medkits: {self.medkits} | Bandages: {self.bandages}"
        )

    # -------------------------
    # DAY PHASE UI
    # -------------------------
    def create_day_ui(self):
        self.clear_screen()

        self.hours = {"heal": 0, "gun": 0, "loot": 0}
        self.remaining = 12

        tk.Label(self.root, text=f"DAY BEFORE NIGHT {self.night}", font=("Arial", 16)).pack()

        self.stats_label = tk.Label(self.root, text="")
        self.stats_label.pack()
        self.update_stats()

        self.remaining_label = tk.Label(self.root, text="Hours Remaining: 12")
        self.remaining_label.pack()

        self.create_option("Heal (10 HP/hour)", "heal")
        self.create_option("Upgrade Gun (8%/hour)", "gun")
        self.create_option("Scavenge (20%/hour)", "loot")

        tk.Button(self.root, text="Start Night", command=self.start_night).pack(pady=20)

    def create_option(self, text, key):
        frame = tk.Frame(self.root)
        frame.pack(pady=5)

        tk.Label(frame, text=text).pack(side="left")

        tk.Button(frame, text="-", command=lambda: self.adjust(key, -1)).pack(side="left")
        label = tk.Label(frame, text="0")
        label.pack(side="left")
        tk.Button(frame, text="+", command=lambda: self.adjust(key, 1)).pack(side="left")

        self.hours[key + "_label"] = label

    def adjust(self, key, amount):
        if amount == 1 and self.remaining <= 0:
            return
        if amount == -1 and self.hours[key] <= 0:
            return

        self.hours[key] += amount
        self.remaining -= amount

        self.hours[key + "_label"].config(text=str(self.hours[key]))
        self.remaining_label.config(text=f"Hours Remaining: {self.remaining}")

    def start_night(self):
        if self.remaining != 0:
            messagebox.showerror("Error", "You must use all 12 hours!")
            return

        # Apply healing
        self.hp = min(self.max_hp, self.hp + self.hours["heal"] * 10)

        # Gun upgrades
        chance = self.hours["gun"] * 8
        upgrades = chance // 100
        if random.randint(1, 100) <= chance % 100:
            upgrades += 1
        self.gun_level += upgrades

        # Loot
        chance = self.hours["loot"] * 20
        items = chance // 100
        if random.randint(1, 100) <= chance % 100:
            items += 1

        for _ in range(items):
            if random.choice(["medkit", "bandage"]) == "medkit":
                self.medkits += 1
            else:
                self.bandages += 1

        self.create_night_ui()

    # -------------------------
    # NIGHT PHASE UI
    # -------------------------
    def create_night_ui(self):
        self.clear_screen()

        self.zombies = self.night * 3
        self.zombie_hp = self.zombies * 10

        tk.Label(self.root, text=f"NIGHT {self.night}", font=("Arial", 16)).pack()

        self.stats_label = tk.Label(self.root, text="")
        self.stats_label.pack()

        self.enemy_label = tk.Label(self.root, text="")
        self.enemy_label.pack()

        self.log = tk.Text(self.root, height=10, width=60)
        self.log.pack()

        self.update_stats()
        self.update_enemy()

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Attack", command=self.attack).grid(row=0, column=0)
        tk.Button(btn_frame, text="Use Medkit", command=self.use_medkit).grid(row=0, column=1)
        tk.Button(btn_frame, text="Use Bandage", command=self.use_bandage).grid(row=0, column=2)

    def update_enemy(self):
        self.enemy_label.config(text=f"Zombies HP: {self.zombie_hp}")

    def log_msg(self, msg):
        self.log.insert(tk.END, msg + "\n")
        self.log.see(tk.END)

    def apply_bleed(self):
        if self.bleeding:
            self.hp -= 5
            self.log_msg("You bleed for 5 damage!")

    def zombie_attack(self):
        if self.zombie_hp <= 0:
            return

        dmg = random.randint(5, 12)
        self.hp -= dmg
        self.log_msg(f"Zombies hit you for {dmg}")

        if random.randint(1, 100) <= 5:
            self.bleeding = True
            self.log_msg("You are bleeding!")

    def check_end(self):
        if self.hp <= 0:
            messagebox.showinfo("Game Over",
                "the zombies have converted you into the hoard. Now infecting the very survivors you were once with")
            self.root.destroy()
            return True

        if self.zombie_hp <= 0:
            self.night += 1
            if self.night > self.total_nights:
                messagebox.showinfo("Victory",
                    "You have survived the hoard. Now you go on out with others to rescue other people and try and end this nightmare")
                self.root.destroy()
            else:
                self.create_day_ui()
            return True

        return False

    # -------------------------
    # Actions
    # -------------------------
    def attack(self):
        self.apply_bleed()

        dmg = self.get_damage()
        self.zombie_hp -= dmg
        self.log_msg(f"You deal {dmg} damage!")

        self.zombie_attack()

        self.update_stats()
        self.update_enemy()
        self.check_end()

    def use_medkit(self):
        if self.medkits > 0:
            self.medkits -= 1
            self.hp = min(self.max_hp, self.hp + 30)
            self.log_msg("Used medkit (+30 HP)")
        else:
            self.log_msg("No medkits!")

        self.zombie_attack()

        self.update_stats()
        self.check_end()

    def use_bandage(self):
        if self.bandages > 0 and self.bleeding:
            self.bandages -= 1
            self.bleeding = False
            self.log_msg("Bleeding stopped!")
        else:
            self.log_msg("No bandage or not bleeding")

        self.zombie_attack()

        self.update_stats()
        self.check_end()

    # -------------------------
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()


# -------------------------
# Run Game
# -------------------------
root = tk.Tk()
game = ZombieGame(root)
root.mainloop()