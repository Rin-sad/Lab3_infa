from time import perf_counter


class MooreMachine:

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
    if repeats <= 0:
        raise ValueError("Количество повторных прогонов должно быть положительным")

    total_time = 0.0
    for _ in range(repeats):
        machine = machine_class()
        start = perf_counter()
        for event in events:
            machine.process(event)
        total_time += perf_counter() - start

    return total_time / repeats


class TuringMachine:


    def __init__(self, floors, direction):
        if not isinstance(floors, int) or isinstance(floors, bool) or floors < 0:
            raise ValueError("Количество этажей должно быть неотрицательным целым числом")
        if direction not in ("+", "-"):
            raise ValueError("Направление должно быть '+' или '-'")

        self.tape = [direction] + ["1"] * floors + ["_"]
        self.head = 0
        self.state = "START"
        self.steps = 0
        self.transitions = {
            ("START", "+"): ("+", 1, "MOVE_UP"),
            ("START", "-"): ("-", 1, "MOVE_DOWN"),
            ("MOVE_UP", "1"): ("1", 1, "MOVE_UP"),
            ("MOVE_DOWN", "1"): ("1", 1, "MOVE_DOWN"),
            ("MOVE_UP", "_"): ("_", 0, "HALT"),
            ("MOVE_DOWN", "_"): ("_", 0, "HALT"),
        }

    def run(self):
        while self.state != "HALT":
            if not 0 <= self.head < len(self.tape):
                raise RuntimeError("Головка вышла за пределы ленты")

            symbol = self.tape[self.head]
            rule = self.transitions.get((self.state, symbol))
            if rule is None:
                raise RuntimeError(
                    f"Нет правила для состояния {self.state} и символа {symbol}"
                )

            new_symbol, move, new_state = rule
            self.tape[self.head] = new_symbol
            self.head += move
            self.state = new_state
            self.steps += 1

        return {
            "direction": "вверх" if self.tape[0] == "+" else "вниз",
            "floors": self.tape.count("1"),
            "steps": self.steps,
            "tape": "".join(self.tape),
        }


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


    print("\n=== МАШИНА ТЬЮРИНГА ===")
    for floors, direction in ((5, "+"), (3, "-")):
        tm = TuringMachine(floors, direction)
        result = tm.run()
        print(f"Направление: {result['direction']}")
        print(f"Количество пройденных этажей: {result['floors']}")
        print(f"Количество шагов машины: {result['steps']}")
        print(f"Лента после выполнения: {result['tape']}\n")


if __name__ == "__main__":
    main()
