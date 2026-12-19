# Simulated Annealment
import math
import random
import json

with open("temp_xp_difficulty.json", "r", encoding="utf-8") as file:
    data = json.load(file)

COUNT_PENALTY = 0.5
TYPE_PENALTY = 0.4

# Simulated Annealing
# What to track:
#   Challenge (either xp or challenge rating (cr))
#   Party Size
#   Character Levels (avg them out, round down)
#   Enemy type (optional)
#   Number of enemies
# alpha = (T_min / T0) ** (1 / n_levels)

def simulated_annealing(monsters, reg, avg_level, temp, cooling_rate, temp_min):
    current = random.choices(monsters, k=reg.num_enemies)
    cur_cost = get_cost(current, reg, avg_level, reg.difficulty, reg.strict)

    cooling_rate = min(0.99, (len(monsters) / 200)) # I chose the cooling rate to be scaled with amount of monster options

    while (temp > temp_min): # Lets experiment and find out the best for what i am looking for
        for _ in range(5): # actually loops through the hill up to 20 times
            neighbor = get_neighbor(current, monsters, reg.num_enemies, 3 * reg.num_players)
            neighbor_cost = get_cost(neighbor, reg, avg_level, reg.difficulty, reg.strict)
            delta = neighbor_cost - cur_cost
            # Adding 10% error for more randomness
            delta = delta * random.gauss(1.0, 0.10)

            if delta < 0 or random.random() < math.exp(-delta / temp):
                current = neighbor
                cur_cost = neighbor_cost

        temp *= cooling_rate

    return {"monsters": current, "cost": cur_cost}


def get_cost(encounter, reg, avg_level, difficulty, strict):
    target = data[difficulty.lower()][avg_level - 1] * reg.num_players
    n_penalty = calculate_multiplier(len(encounter))
    adj_xp = sum(m.experience_points for m in encounter) * n_penalty
    cost = abs(adj_xp - target) / target
    cost += COUNT_PENALTY * (abs(len(encounter) - reg.num_enemies))
    if (strict):
        count = 0
        for m in encounter:
            if m.type != reg.type:
                count += 1
        cost += TYPE_PENALTY * count

    return cost


def calculate_multiplier(n):
    if n == 2:
        penalty = 1.5
    elif n >= 3 and n <= 6:
        penalty = 2
    elif n >= 7 and n <= 10:
        penalty = 2.5
    elif n >= 11 and n <= 14:
        penalty = 3
    elif n >= 15:
        penalty = 4
    else:
        penalty = 1

    return penalty


def get_neighbor(current, monsters, min_n, max_n):
    """ Actually explores neighbors instead of random mix bag """
    neighbor = list(current)
    move = random.choice(["swap", "add", "remove", "add"])

    if move == "swap" or (move == "add" and len(neighbor) >= max_n) or (move == "remove" and len(neighbor) <= min_n):
        neighbor[random.randrange(len(neighbor))] = random.choice(monsters)
    elif move == "add":
        neighbor.append(random.choice(monsters))
    else:
        neighbor.pop(random.randrange(len(neighbor)))

    return neighbor




def testing_simulated_annealing(monsters, reg, avg_level, temp, cooling_rate, temp_min, r):
    current = random.choices(monsters, k=reg.num_enemies)
    cur_cost = get_cost(current, reg, avg_level, reg.difficulty, reg.strict)

    cooling_rate = min(0.99, (len(monsters) / 200)) # I chose the cooling rate to be scaled with amount of monster options

    while (temp > temp_min): # Lets experiment and find out the best for what i am looking for
        for _ in range(r): # actually loops through the hill up to 20 times
            neighbor = get_neighbor(current, monsters, reg.num_enemies, 3 * reg.num_players)
            neighbor_cost = get_cost(neighbor, reg, avg_level, reg.difficulty, reg.strict)
            delta = neighbor_cost - cur_cost

            if delta < 0 or random.random() < math.exp(-delta / temp):
                current = neighbor
                cur_cost = neighbor_cost

        temp *= cooling_rate

    return {"monsters": current, "cost": cur_cost}