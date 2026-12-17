"""Лабораторная работа № 3. Вариант 50 — моделирование лифта."""

from time import perf_counter


class MooreMachine:
    """Автомат Мура: выход зависит только от текущего состояния."""

    def __init__(self):
        self.state = "STOP"
        self.transitions = {
            "STOP": {
                "call_up": "UP",
                "call_down": "DOWN",
                "arrived": "STOP",
                "timer": "STOP",
            },
            "UP": {
                "call_up": "UP",
                "call_down": "UP",
                "arrived": "DOOR",
                "timer": "UP",
            },
            "DOWN": {
                "call_up": "DOWN",
                "call_down": "DOWN",
                "arrived": "DOOR",
                "timer": "DOWN",
            },
            "DOOR": {
                "call_up": "UP",
                "call_down": "DOWN",
                "arrived": "DOOR",
                "timer": "STOP",
            },
        }
        self.outputs = {
            "STOP": "Лифт стоит на этаже",
            "UP": "Лифт едет вверх",
            "DOWN": "Лифт едет вниз",
            "DOOR": "Двери открыты",
        }

    def process(self, event):
        if event not in self.transitions[self.state]:
            raise ValueError(f"Неизвестное событие: {event}")
        self.state = self.transitions[self.state][event]
        return self.get_output()

    def get_output(self):
        return self.outputs[self.state]


class MealyMachine:
    """Автомат Мили: выход зависит от состояния и входного события."""

    def __init__(self):
        self.state = "STOP"
        self.transitions = {
            "STOP": {
                "call_up": ("UP", "Начало движения вверх"),
                "call_down": ("DOWN", "Начало движения вниз"),
                "arrived": ("STOP", "Лифт ожидает"),
                "timer": ("STOP", "Лифт ожидает"),
            },
            "UP": {
                "call_up": ("UP", "Лифт продолжает движение вверх"),
                "call_down": ("UP", "Лифт продолжает движение вверх"),
                "arrived": ("DOOR", "Лифт прибыл, двери открываются"),
                "timer": ("UP", "Лифт продолжает движение вверх"),
            },
            "DOWN": {
                "call_up": ("DOWN", "Лифт продолжает движение вниз"),
                "call_down": ("DOWN", "Лифт продолжает движение вниз"),
                "arrived": ("DOOR", "Лифт прибыл, двери открываются"),
                "timer": ("DOWN", "Лифт продолжает движение вниз"),
            },
            "DOOR": {
                "call_up": ("UP", "Двери закрываются, движение вверх"),
                "call_down": ("DOWN", "Двери закрываются, движение вниз"),
                "arrived": ("DOOR", "Двери остаются открытыми"),
                "timer": ("STOP", "Время ожидания истекло, двери закрываются"),
            },
        }

    def process(self, event):
        if event not in self.transitions[self.state]:
            raise ValueError(f"Неизвестное событие: {event}")
        self.state, output = self.transitions[self.state][event]
        return output


def measure_time(machine_class, events, repeats=20):
    """Среднее время обработки последовательности событий.

    Преобразование events в tuple позволяет безопасно передавать как список,
    так и одноразовый генератор.
    """
    if not isinstance(repeats, int) or isinstance(repeats, bool) or repeats <= 0:
        raise ValueError("Количество повторных прогонов должно быть положительным целым числом")

    events = tuple(events)
    total_time = 0.0
    for _ in range(repeats):
        machine = machine_class()
        start = perf_counter()
        for event in events:
            machine.process(event)
        total_time += perf_counter() - start

    return total_time / repeats


class TuringMachine:
    """Машина Тьюринга, моделирующая один маршрут лифта.

    Головка находится на текущем этаже: движение вправо означает подъём,
    движение влево — спуск. Ячейка ленты соответствует этажу; символ U или D
    фиксирует направление, в котором лифт покинул этот этаж. Состояния UP_k
    и DOWN_k хранят число оставшихся перемещений.
    """

    BLANK = "_"

    def __init__(self, up_floors, down_floors):
        for value, name in ((up_floors, "Подъём"), (down_floors, "Спуск")):
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise ValueError(f"{name}: число этажей должно быть неотрицательным целым числом")

        self.up_floors = up_floors
        self.down_floors = down_floors
        self.start_head = down_floors + 2
        # Каждая ячейка ленты соответствует позиции лифта на отдельном этаже.
        self.tape = [self.BLANK] * (self.start_head + up_floors + 3)
        self.head = self.start_head
        self.state = self._initial_state()
        self.steps = 0
        self.up_completed = 0
        self.down_completed = 0
        self.transitions = self._build_transitions()

    def _initial_state(self):
        if self.up_floors > 0:
            return f"UP_{self.up_floors}"
        if self.down_floors > 0:
            return f"DOWN_{self.down_floors}"
        return "HALT"

    def _build_transitions(self):
        """Строит таблицу правил для заданной последовательности перемещений."""
        rules = {}

        # Каждый переход вверх: записать U и переместить головку вправо.
        for remaining in range(self.up_floors, 0, -1):
            state = f"UP_{remaining}"
            if remaining > 1:
                next_state = f"UP_{remaining - 1}"
            elif self.down_floors > 0:
                next_state = f"DOWN_{self.down_floors}"
            else:
                next_state = "HALT"
            rules[(state, self.BLANK)] = ("U", 1, next_state)

        # Каждый переход вниз: записать D и переместить головку влево.
        # При спуске символ U заменяется на D, фиксируя обратное движение.
        for remaining in range(self.down_floors, 0, -1):
            state = f"DOWN_{remaining}"
            next_state = f"DOWN_{remaining - 1}" if remaining > 1 else "HALT"
            for symbol in (self.BLANK, "U", "D"):
                rules[(state, symbol)] = ("D", -1, next_state)

        return rules

    def run(self):
        """Выполняет один полный маршрут и возвращает итоговые показатели."""
        while self.state != "HALT":
            if not 0 <= self.head < len(self.tape):
                raise RuntimeError("Головка вышла за пределы подготовленной ленты")

            symbol = self.tape[self.head]
            rule = self.transitions.get((self.state, symbol))
            if rule is None:
                raise RuntimeError(
                    f"Нет правила для состояния {self.state} и символа {symbol!r}"
                )

            new_symbol, movement, new_state = rule
            self.tape[self.head] = new_symbol

            if movement > 0:
                self.up_completed += 1
            elif movement < 0:
                self.down_completed += 1

            self.head += movement
            self.state = new_state
            self.steps += 1

        return {
            "up_floors": self.up_completed,
            "down_floors": self.down_completed,
            "total_floors": self.up_completed + self.down_completed,
            "final_floor": self.head - self.start_head,
            "steps": self.steps,
            "state": self.state,
            "tape": self.format_tape(),
        }

    def format_tape(self):
        """Возвращает только использованный участок ленты, выделяя головку."""
        used = [i for i, symbol in enumerate(self.tape) if symbol != self.BLANK]
        if not used:
            return "[_]"

        left = min(min(used), self.head)
        right = max(max(used), self.head)
        cells = []
        for index in range(left, right + 1):
            symbol = self.tape[index]
            cells.append(f"[{symbol}]" if index == self.head else symbol)
        return " ".join(cells)


def signed_floor(value):
    """Форматирует смещение относительно начального этажа."""
    return f"+{value}" if value > 0 else str(value)


def main():
    demo_events = ["call_up", "arrived", "timer", "call_down", "arrived", "timer"]

    print("=== ДЕМОНСТРАЦИЯ АВТОМАТА МУРА ===")
    moore = MooreMachine()
    for event in demo_events:
        print(f"Событие: {event:10} -> {moore.process(event)}")

    print("\n=== ДЕМОНСТРАЦИЯ АВТОМАТА МИЛИ ===")
    mealy = MealyMachine()
    for event in demo_events:
        print(f"Событие: {event:10} -> {mealy.process(event)}")

    base_events = ["call_up", "arrived", "timer", "call_down", "arrived", "timer"]
    events = (base_events * ((10000 + len(base_events) - 1) // len(base_events)))[:10000]
    repeats = 20
    moore_time = measure_time(MooreMachine, events, repeats)
    mealy_time = measure_time(MealyMachine, events, repeats)

    print("\n=== СРАВНЕНИЕ ПРОИЗВОДИТЕЛЬНОСТИ ===")
    print("Количество событий в одном прогоне:", len(events))
    print("Количество повторных прогонов:", repeats)
    print(f"Среднее время автомата Мура: {moore_time:.8f} сек.")
    print(f"Среднее время автомата Мили: {mealy_time:.8f} сек.")
    if moore_time < mealy_time:
        print("В данном запуске быстрее автомат Мура.")
    elif mealy_time < moore_time:
        print("В данном запуске быстрее автомат Мили.")
    else:
        print("В данном запуске время работы автоматов совпало.")

    print("\n=== МАШИНА ТЬЮРИНГА: ОДИН МАРШРУТ ===")
    print("Маршрут: сначала вверх на 5 этажей, затем вниз на 3 этажа")
    tm = TuringMachine(up_floors=5, down_floors=3)
    result = tm.run()
    print("Перемещений вверх:", result["up_floors"])
    print("Перемещений вниз:", result["down_floors"])
    print("Всего пройдено этажных переходов:", result["total_floors"])
    print("Итоговое положение относительно начального этажа:",
          signed_floor(result["final_floor"]))
    print("Количество шагов машины:", result["steps"])
    print("Состояние после выполнения:", result["state"])
    print("Лента (головка выделена квадратными скобками):", result["tape"])


if __name__ == "__main__":
    main()
