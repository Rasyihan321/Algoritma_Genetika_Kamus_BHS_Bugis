# ============================================================
# ALGORITMA GENETIKA - PENCARIAN KATA KAMUS BAHASA BUGIS
# Tugas Algoritma Genetika
# Andi Rasyihan Jawahir - 105841111524
# ============================================================

import random
import string

# Seed agar hasil perhitungan dapat direproduksi di laporan
random.seed(47)

# ------------------------------------------------------------
# DATASET: Kamus Bahasa Bugis - Indonesia (minimal 10 kata)
# ------------------------------------------------------------
kamus = [
    {"bugis": "manre",   "indo": "makan"},
    {"bugis": "tinro",   "indo": "tidur"},
    {"bugis": "minung",  "indo": "minum"},
    {"bugis": "lao",     "indo": "pergi"},
    {"bugis": "lisu",    "indo": "pulang"},
    {"bugis": "tudang",  "indo": "duduk"},
    {"bugis": "tettong", "indo": "berdiri"},
    {"bugis": "ambo",    "indo": "ayah"},
    {"bugis": "indo",    "indo": "ibu"},
    {"bugis": "bola",    "indo": "rumah"},
    {"bugis": "wae",     "indo": "air"},
    {"bugis": "esso",    "indo": "hari"},
]

POPULATION_SIZE = 8
MUTATION_RATE = 0.2
JUMLAH_ELIT = 2      # elitisme: individu terbaik dibawa ke generasi baru
MAX_GENERASI = 1000

TARGET_WORD = ""

# Log detail Generasi ke-1 (untuk menu 4-9 dan laporan)
log_populasi_awal = []
log_fitness = []
log_seleksi = {}
log_crossover = []
log_mutasi = []
log_generasi_baru = []
log_fitness_baru = []


def generate_individu(panjang):
    """Membangkitkan individu acak (kromosom huruf a-z)."""
    return ''.join(random.choice(string.ascii_lowercase) for _ in range(panjang))


def calculate_fitness(individu, target):
    """Fitness = jumlah karakter yang cocok pada posisi yang sama."""
    return sum(1 for i, c in enumerate(individu) if c == target[i])


def roulette_wheel_selection(population, fitness_scores, log=None):
    """Seleksi roulette wheel: peluang terpilih sebanding dengan fitness."""
    total = sum(fitness_scores)
    if total == 0:
        pilihan = random.choice(population)
        if log is not None:
            log.append({"r": None, "terpilih": pilihan})
        return pilihan

    r = random.random()
    kumulatif = 0.0
    for ind, fit in zip(population, fitness_scores):
        kumulatif += fit / total
        if r <= kumulatif:
            if log is not None:
                log.append({"r": r, "terpilih": ind})
            return ind
    if log is not None:
        log.append({"r": r, "terpilih": population[-1]})
    return population[-1]


def crossover(parent1, parent2):
    """Single-point crossover: potong di titik acak lalu silangkan."""
    point = random.randint(1, len(parent1) - 1)
    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]
    return child1, child2, point


def mutate(individu, rate):
    """Mutasi: setiap gen berpeluang `rate` diganti huruf acak."""
    hasil = ""
    detail = []
    for i, c in enumerate(individu):
        if random.random() < rate:
            baru = random.choice(string.ascii_lowercase)
            hasil += baru
            detail.append((i + 1, c, baru))
        else:
            hasil += c
    return hasil, detail


def run_ga():
    global log_populasi_awal, log_fitness, log_seleksi
    global log_crossover, log_mutasi, log_generasi_baru, log_fitness_baru

    if not TARGET_WORD:
        print("Silakan cari kata terlebih dahulu (Menu 2).")
        return

    print(f"\n[Menjalankan Algoritma Genetika untuk target: '{TARGET_WORD}']")

    population = [generate_individu(len(TARGET_WORD))
                  for _ in range(POPULATION_SIZE)]
    generation = 1

    log_populasi_awal.clear(); log_fitness.clear(); log_seleksi.clear()
    log_crossover.clear(); log_mutasi.clear()
    log_generasi_baru.clear(); log_fitness_baru.clear()

    while generation <= MAX_GENERASI:
        fitness_scores = [calculate_fitness(ind, TARGET_WORD)
                          for ind in population]

        if generation == 1:
            log_populasi_awal[:] = population
            log_fitness[:] = fitness_scores

        if max(fitness_scores) == len(TARGET_WORD):
            idx = fitness_scores.index(max(fitness_scores))
            print(f"Target '{TARGET_WORD}' ditemukan pada generasi {generation}!")
            print(f"Individu terbaik: {population[idx]}")
            return

        # --- Perhitungan Seleksi Roulette (dicatat pada generasi 1) ---
        if generation == 1:
            total = sum(fitness_scores)
            probs = [f / total if total > 0 else 0 for f in fitness_scores]
            intervals, kum = [], 0.0
            for p in probs:
                intervals.append((kum, kum + p))
                kum += p
            log_seleksi.update({"fitness": list(fitness_scores),
                                "total": total, "probs": probs,
                                "intervals": intervals, "spins": []})

        # Elitisme: individu terbaik langsung dibawa ke generasi baru
        urut = sorted(range(len(population)),
                      key=lambda i: fitness_scores[i], reverse=True)
        new_population = [population[i] for i in urut[:JUMLAH_ELIT]]

        for _ in range((POPULATION_SIZE - JUMLAH_ELIT) // 2):
            spins = log_seleksi["spins"] if generation == 1 else None
            parent1 = roulette_wheel_selection(population, fitness_scores, spins)
            parent2 = roulette_wheel_selection(population, fitness_scores, spins)

            child1, child2, point = crossover(parent1, parent2)
            mut1, det1 = mutate(child1, MUTATION_RATE)
            mut2, det2 = mutate(child2, MUTATION_RATE)
            new_population.extend([mut1, mut2])

            if generation == 1:
                log_crossover.append((parent1, parent2, child1, child2, point))
                log_mutasi.append({"awal": child1, "akhir": mut1, "detail": det1})
                log_mutasi.append({"awal": child2, "akhir": mut2, "detail": det2})

        if generation == 1:
            log_generasi_baru[:] = new_population
            log_fitness_baru[:] = [calculate_fitness(ind, TARGET_WORD)
                                   for ind in new_population]

        population = new_population
        generation += 1

    print(f"Batas {MAX_GENERASI} generasi tercapai, target belum ditemukan.")


def butuh_ga(data):
    if not data:
        print("Jalankan GA (Menu 3) terlebih dahulu.")
        return True
    return False


def menu():
    global TARGET_WORD
    while True:
        print("\n=== Kamus Bahasa Daerah (Bugis) ===")
        print("1. Tampilkan Kamus")
        print("2. Cari Kata")
        print("3. Jalankan Algoritma Genetika")
        print("4. Tampilkan Populasi")
        print("5. Hasil Fitness")
        print("6. Seleksi Roulette")
        print("7. Cross Over")
        print("8. Mutasi")
        print("9. Generasi Baru")
        print("10. Keluar")

        pilihan = input("Pilih menu (1-10): ").strip()

        if pilihan == "1":
            print("\n--- DATASET: Kamus Bugis - Indonesia ---")
            for i, data in enumerate(kamus, 1):
                print(f"{i:2}. {data['bugis']:<10} = {data['indo']}")

        elif pilihan == "2":
            kata = input("\nMasukkan kata (Bugis/Indonesia): ").lower().strip()
            for data in kamus:
                if kata in (data["bugis"], data["indo"]):
                    TARGET_WORD = data["bugis"]
                    print(f"Kata ditemukan! Target GA: '{TARGET_WORD}' "
                          f"(artinya: {data['indo']})")
                    break
            else:
                print("Kata tidak ada dalam kamus.")

        elif pilihan == "3":
            run_ga()

        elif pilihan == "4":
            if butuh_ga(log_populasi_awal): continue
            print(f"\n--- Populasi Awal (Generasi 1) | Target: {TARGET_WORD} ---")
            for i, ind in enumerate(log_populasi_awal, 1):
                print(f"Individu {i}: {ind}")

        elif pilihan == "5":
            if butuh_ga(log_fitness): continue
            print(f"\n--- Perhitungan Fitness (Generasi 1) | Target: {TARGET_WORD} ---")
            for i, (ind, fit) in enumerate(zip(log_populasi_awal, log_fitness), 1):
                cocok = ''.join('V' if c == TARGET_WORD[j] else '.'
                                for j, c in enumerate(ind))
                print(f"Individu {i}: {ind} | pola cocok: {cocok} | Fitness = {fit}")
            print(f"Total Fitness = {sum(log_fitness)}")

        elif pilihan == "6":
            if butuh_ga(log_seleksi): continue
            print("\n--- Perhitungan Seleksi Roulette Wheel (Generasi 1) ---")
            print(f"Total Fitness: {log_seleksi['total']}")
            for i, (ind, fit, prob, itv) in enumerate(
                    zip(log_populasi_awal, log_seleksi['fitness'],
                        log_seleksi['probs'], log_seleksi['intervals']), 1):
                print(f"Individu {i} ({ind}): Fitness={fit} | "
                      f"P={prob:.4f} | Interval {itv[0]:.4f} - {itv[1]:.4f}")
            print("\nPutaran roulette (bilangan acak r -> parent terpilih):")
            for i, spin in enumerate(log_seleksi["spins"], 1):
                r = f"{spin['r']:.4f}" if spin["r"] is not None else "acak"
                print(f"Putaran {i}: r = {r} -> terpilih '{spin['terpilih']}'")

        elif pilihan == "7":
            if butuh_ga(log_crossover): continue
            print("\n--- Perhitungan Cross Over Satu Titik (Generasi 1) ---")
            for i, (p1, p2, c1, c2, pt) in enumerate(log_crossover, 1):
                print(f"Pasangan {i}: titik potong = {pt}")
                print(f"  Parent 1: {p1}  ->  Child 1: {c1}")
                print(f"  Parent 2: {p2}  ->  Child 2: {c2}")

        elif pilihan == "8":
            if butuh_ga(log_mutasi): continue
            print(f"\n--- Perhitungan Mutasi (Generasi 1) | rate = {MUTATION_RATE} ---")
            for i, m in enumerate(log_mutasi, 1):
                if m["detail"]:
                    ket = ", ".join(f"posisi {p}: '{a}'->'{b}'"
                                    for p, a, b in m["detail"])
                else:
                    ket = "tidak ada gen yang bermutasi"
                print(f"Child {i}: {m['awal']} -> {m['akhir']} | {ket}")

        elif pilihan == "9":
            if butuh_ga(log_generasi_baru): continue
            print(f"\n--- Hasil Generasi ke-1 (Populasi Baru) | Target: {TARGET_WORD} ---")
            for i, (ind, fit) in enumerate(
                    zip(log_generasi_baru, log_fitness_baru), 1):
                ket = " (elit)" if i <= JUMLAH_ELIT else ""
                print(f"Individu {i}: {ind} | Fitness = {fit}{ket}")
            print(f"Total Fitness Baru = {sum(log_fitness_baru)} "
                  f"(sebelumnya {sum(log_fitness)})")

        elif pilihan == "10":
            print("Keluar dari program. Kurru sumange'! (Terima kasih!)")
            break
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    menu()
