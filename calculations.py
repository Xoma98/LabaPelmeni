"""Расчёт оборудования пельменного цеха.

Только формулы, никакого ввода-вывода — модуль можно импортировать откуда угодно.
"""

import math
from dataclasses import dataclass, asdict


@dataclass
class EquipmentResult:
    """Результат расчёта. Поля — те же, что ключи старого словаря."""

    P_tlp: float  # производительность линии пельменей, т/ч
    P_tlt: float  # производительность линии теста, т/ч
    P_tlf: float  # производительность линии фарша, т/ч
    n_pa: int     # количество пельменных автоматов
    n_tm: int     # количество тестомесильных машин
    n_k: int      # количество куттеров

    def as_dict(self) -> dict:
        return asdict(self)

    # чтобы старый код с result["P_tlp"] тоже не падал
    def __getitem__(self, key):
        return getattr(self, key)


def _positive(name: str, value: float) -> float:
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name}: ожидается число, получено {value!r}")
    if value <= 0:
        raise ValueError(f"{name} должно быть больше нуля, получено {value}")
    return value


def calculate_equipment(Q_sut, t, a_t, p_pa, p_tm, p_k) -> EquipmentResult:
    """Расчёт количества оборудования пельменного цеха.

    Параметры:
        Q_sut : суточная выработка готовой продукции (пельменей), т
        t     : продолжительность рабочей смены, ч
        a_t   : массовая доля теста в готовой продукции, %
        p_pa  : производительность пельменного автомата, т/ч
        p_tm  : производительность тестомесильной машины, т/ч
        p_k   : производительность куттера, т/ч

    Возвращает EquipmentResult с производительностями линий и количеством машин.
    Количество машин округляется вверх до целого (math.ceil).
    """
    Q_sut = _positive("Q_sut", Q_sut)
    t = _positive("t", t)
    p_pa = _positive("p_pa", p_pa)
    p_tm = _positive("p_tm", p_tm)
    p_k = _positive("p_k", p_k)

    a_t = float(a_t)
    if not 0 < a_t < 100:
        raise ValueError(f"a_t должно быть в интервале (0, 100), получено {a_t}")

    # I. Технологическая линия изготовления пельменей (цех работает в две смены)
    # P_тлп = Q_сут / (2 * t)
    P_tlp = Q_sut / (2 * t)
    n_pa = math.ceil(P_tlp / p_pa)

    # II. Технологическая линия подготовки теста
    # P_тлт = a_т * P_тлп / 100
    P_tlt = a_t * P_tlp / 100
    n_tm = math.ceil(P_tlt / p_tm)

    # III. Технологическая линия подготовки фарша
    # a_ф = 100 - a_т; P_тлф = a_ф * P_тлп / 100
    a_f = 100 - a_t
    P_tlf = a_f * P_tlp / 100
    n_k = math.ceil(P_tlf / p_k)

    return EquipmentResult(
        P_tlp=P_tlp,
        P_tlt=P_tlt,
        P_tlf=P_tlf,
        n_pa=n_pa,
        n_tm=n_tm,
        n_k=n_k,
    )


def max_daily_output(a_t, p_pa, p_tm, p_k, t=8.0, limit=3):
    """Какая максимальная суточная выработка, т, при которой машин хватит не больше `limit` штук каждого типа.

    Полезно, чтобы ответить на вопрос «а сколько я вообще могу выпускать этими тремя машинами».
    """
    t = _positive("t", t)
    p_pa, p_tm, p_k = _positive("p_pa", p_pa), _positive("p_tm", p_tm), _positive("p_k", p_k)
    a_t = float(a_t)
    # P_тлп = min(limit*p_па, limit*p_тм*100/a_т, limit*p_к*100/(100-a_т))
    caps = [
        limit * p_pa,
        limit * p_tm * 100 / a_t,
        limit * p_k * 100 / (100 - a_t),
    ]
    return min(caps) * 2 * t
