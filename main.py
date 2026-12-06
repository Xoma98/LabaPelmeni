"""Точка входа: ввод исходных данных, расчёт, вывод результата."""

from calculations import calculate_equipment, max_daily_output

DEFAULTS = {
    "Q_sut": 2.0,
    "t": 8.0,
    "a_t": 60.0,
    "p_pa": 0.5,
    "p_tm": 0.3,
    "p_k": 0.4,
}

PROMPTS = {
    "Q_sut": "Суточная выработка пельменей, т",
    "t": "Продолжительность смены, ч",
    "a_t": "Массовая доля теста, %",
    "p_pa": "Производительность пельменного автомата, т/ч",
    "p_tm": "Производительность тестомесильной машины, т/ч",
    "p_k": "Производительность куттера, т/ч",
}


def ask(prompt: str, default: float) -> float:
    """Спрашивает число. Пустой ввод (или мусор) — берём значение по умолчанию."""
    try:
        raw = input(f"{prompt} [{default}]: ")
    except EOFError:  # запуск без интерактива / через пайп — не падаем
        print(f"{prompt} [{default}]: {default}")
        return default
    raw = raw.strip().replace(",", ".")
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        print(f"  «{raw}» — это не число, беру {default}")
        return default


def main() -> None:
    print("=== Расчёт оборудования пельменного цеха ===")
    print("Enter без ввода — значение по умолчанию из примера.\n")

    data = {key: ask(PROMPTS[key], DEFAULTS[key]) for key in PROMPTS}

    try:
        r = calculate_equipment(**data)
    except ValueError as e:
        print(f"\nОшибка в исходных данных: {e}")
        return

    print("\nРезультаты расчёта:")
    print(f"  Производительность линии пельменей : {r.P_tlp:.3f} т/ч")
    print(f"  Производительность линии теста     : {r.P_tlt:.3f} т/ч")
    print(f"  Производительность линии фарша     : {r.P_tlf:.3f} т/ч")
    print(f"  Количество пельменных автоматов    : {r.n_pa}")
    print(f"  Количество тестомесильных машин    : {r.n_tm}")
    print(f"  Количество куттеров                : {r.n_k}")

    total = r.n_pa + r.n_tm + r.n_k
    print(f"  Всего машин                        : {total}")
    if max(r.n_pa, r.n_tm, r.n_k) > 3:
        print("\n⚠ Больше 3 машин одного типа — проверь исходные данные, похоже на перебор.")
    else:
        cap = max_daily_output(data["a_t"], data["p_pa"], data["p_tm"], data["p_k"], data["t"])
        print(f"\nЗапас: до {cap:.2f} т/сут при максимуме 3 машины каждого типа.")


if __name__ == "__main__":
    main()
