"""GUI для расчёта оборудования пельменного цеха.

Стек: Tkinter (стандартная библиотека Python, лицензия PSF/MIT-совместимая) + ttk.
Сторонних зависимостей нет — ничего ставить не надо.

Запуск:  python gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox

from calculations import calculate_equipment, max_daily_output

FIELDS = [
    # (ключ, подпись, ед.изм., по умолчанию)
    ("Q_sut", "Суточная выработка пельменей", "т", 2.0),
    ("t", "Продолжительность смены", "ч", 8.0),
    ("a_t", "Массовая доля теста", "%", 60.0),
    ("p_pa", "Производительность пельменного автомата", "т/ч", 0.5),
    ("p_tm", "Производительность тестомесильной машины", "т/ч", 0.3),
    ("p_k", "Производительность куттера", "т/ч", 0.4),
]

RESULTS = [
    ("P_tlp", "Производительность линии пельменей", "{:.3f} т/ч"),
    ("P_tlt", "Производительность линии теста", "{:.3f} т/ч"),
    ("P_tlf", "Производительность линии фарша", "{:.3f} т/ч"),
    ("n_pa", "Количество пельменных автоматов", "{} шт"),
    ("n_tm", "Количество тестомесильных машин", "{} шт"),
    ("n_k", "Количество куттеров", "{} шт"),
]


class App(ttk.Frame):
    def __init__(self, master: tk.Tk):
        super().__init__(master, padding=12)
        self.master = master
        self.vars: dict[str, tk.StringVar] = {}
        self.last: dict[str, float] | None = None

        master.title("Расчёт оборудования пельменного цеха")
        master.minsize(560, 620)
        self.pack(fill="both", expand=True)

        self._build_inputs()
        self._build_buttons()
        self._build_results()

        self.calculate()  # сразу посчитать на дефолтах

    # ---------- построение интерфейса ----------

    def _build_inputs(self) -> None:
        box = ttk.LabelFrame(self, text="Исходные данные", padding=10)
        box.pack(fill="x")
        box.columnconfigure(1, weight=1)

        for row, (key, label, unit, default) in enumerate(FIELDS):
            ttk.Label(box, text=label).grid(row=row, column=0, sticky="w", pady=3, padx=(0, 8))
            var = tk.StringVar(value=str(default))
            self.vars[key] = var
            entry = ttk.Entry(box, textvariable=var, width=12, justify="right")
            entry.grid(row=row, column=1, sticky="e", pady=3)
            ttk.Label(box, text=unit, width=5).grid(row=row, column=2, sticky="w", padx=(6, 0))
            entry.bind("<Return>", lambda _e: self.calculate())

    def _build_buttons(self) -> None:
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=10)
        ttk.Button(bar, text="Рассчитать", command=self.calculate).pack(side="left")
        ttk.Button(bar, text="Сбросить", command=self.reset).pack(side="left", padx=6)
        ttk.Button(bar, text="Копировать результат", command=self.copy_result).pack(side="left")

    def _build_results(self) -> None:
        box = ttk.LabelFrame(self, text="Результаты расчёта", padding=10)
        box.pack(fill="both", expand=True)
        box.columnconfigure(1, weight=1)

        self.result_labels: dict[str, ttk.Label] = {}
        for row, (key, label, _fmt) in enumerate(RESULTS):
            ttk.Label(box, text=label).grid(row=row, column=0, sticky="w", pady=3)
            val = ttk.Label(box, text="—", font=("Segoe UI", 10, "bold"))
            val.grid(row=row, column=1, sticky="e", pady=3)
            self.result_labels[key] = val

        ttk.Separator(box).grid(row=len(RESULTS), column=0, columnspan=2, sticky="ew", pady=8)
        self.total_label = ttk.Label(box, text="Всего машин: —")
        self.total_label.grid(row=len(RESULTS) + 1, column=0, columnspan=2, sticky="w")

        # просто набор label'ов вместо Text — не нужен лишний фон и лишние пиксели
        self.note_frame = ttk.Frame(box)
        self.note_frame.grid(row=len(RESULTS) + 2, column=0, columnspan=2, sticky="ew", pady=(8, 0))

    # ---------- логика ----------

    def _read_inputs(self) -> dict[str, float] | None:
        data = {}
        for key, label, unit, _default in FIELDS:
            raw = self.vars[key].get().strip().replace(",", ".")
            try:
                data[key] = float(raw)
            except ValueError:
                messagebox.showerror("Некорректный ввод", f"«{label}» ({unit}): ожидается число, а не «{raw}».")
                return None
        return data

    def calculate(self) -> None:
        data = self._read_inputs()
        if data is None:
            return
        try:
            r = calculate_equipment(**data)
        except ValueError as e:
            messagebox.showerror("Ошибка в исходных данных", str(e))
            return

        for key, _label, fmt in RESULTS:
            self.result_labels[key].configure(text=fmt.format(getattr(r, key)))

        total = r.n_pa + r.n_tm + r.n_k
        self.total_label.configure(text=f"Всего машин: {total}")
        self.last = {"data": data, "result": r}  # type: ignore[dict-item]

        lines = []
        worst = max(r.n_pa, r.n_tm, r.n_k)
        if worst > 3:
            lines.append(f"⚠ Больше 3 машин одного типа ({worst} шт) — проверь исходные данные.")
        else:
            cap = max_daily_output(data["a_t"], data["p_pa"], data["p_tm"], data["p_k"], data["t"])
            lines.append(f"Запас: до {cap:.2f} т/сут при максимуме 3 машины каждого типа.")

        # подскажем, какой узел лимитирует — нагляднее, чем просто цифры
        throughputs = {
            "пельменный автомат": r.n_pa * data["p_pa"],
            "тестомесильная машина": r.n_tm * data["p_tm"],
            "куттер": r.n_k * data["p_k"],
        }
        bottle = min(throughputs, key=throughputs.get)
        lines.append(f"Узкое место: {bottle} ({throughputs[bottle]:.3f} т/ч).")

        self._set_note(lines)

    def _set_note(self, lines: list[str]) -> None:
        for child in self.note_frame.winfo_children():
            child.destroy()
        for i, line in enumerate(lines):
            ttk.Label(self.note_frame, text=line, wraplength=500, justify="left").grid(
                row=i, column=0, sticky="w", pady=1
            )

    def reset(self) -> None:
        for key, _label, _unit, default in FIELDS:
            self.vars[key].set(str(default))
        self.calculate()

    def copy_result(self) -> None:
        if not self.last:
            return
        r = self.last["result"]
        lines = ["Результаты расчёта:"]
        for key, label, fmt in RESULTS:
            lines.append(f"  {label:<40}: {fmt.format(getattr(r, key))}")
        lines.append(f"  {'Всего машин':<40}: {r.n_pa + r.n_tm + r.n_k}")
        self.master.clipboard_clear()
        self.master.clipboard_append("\n".join(lines))
        messagebox.showinfo("Готово", "Результат скопирован в буфер обмена.")


def main() -> None:
    root = tk.Tk()
    try:
        ttk.Style().theme_use("vista")  # на Windows выглядит человечнее
    except tk.TclError:
        pass
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
