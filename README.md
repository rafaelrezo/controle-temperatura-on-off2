# Atividade 2 (Python): Controle Bidirecional com Herança e Polimorfismo

## Contexto
Você continua automatizando o **gabinete industrial**. Agora, além do ventilador (**cooler**), há um **aquecedor** (**heater**).  
Queremos manter a temperatura dentro de uma **banda de histerese** usando dois atuadores:

- Se **está quente demais** → acionar algo que **esfria** (cooler).  
- Se **está frio demais** → acionar algo que **aquece** (heater).

Você terá **dois tipos de sensores** de temperatura (um simples e outro com **média móvel**).  
O controlador deve funcionar **sem saber** qual sensor/atuador concreto está sendo usado (polimorfismo).

---

## Objetivos de aprendizagem
- Modelar **classes-base abstratas** e **classes derivadas** (herança).
- Aplicar **polimorfismo**: trocar implementações concretas sem alterar o controlador.
- Usar atributos “**protegidos**” com **_underscore** (`_offset`, `_on`) e respeitar **encapsulamento** em Python.
- Implementar **histerese bidirecional** simples.

---

## Especificação das classes

### 1) Base: `Sensor` (abstrata)
- Atributos protegidos:
  - `_offset: float`
- Construtor:
  - `__init__(self, offset: float = 0.0)`
- Métodos:
  - `read(self) -> float` (**abstrato**)
  - `set_offset(self, off: float) -> None`
  - `offset(self) -> float`

### 2) `TemperatureSensor(Sensor)`
- Atributos:
  - `_temp_c: float`
- Construtor:
  - `__init__(self, start_c: float = 25.0, offset: float = 0.0)`
- Métodos:
  - `read(self) -> float`
  - `drift(self, delta: float) -> None`
  - `clamp(self, min_c: float, max_c: float) -> None`

### 3) `AveragingTemperatureSensor(Sensor)`
- Atributos:
  - `_temp_c: float`
  - `_window: int`
  - deque de amostras
- Construtor:
  - `__init__(self, start_c: float = 25.0, window: int = 5, offset: float = 0.0)`
- Métodos:
  - `read(self) -> float`
  - `push_sample(self, real_delta: float) -> None`
  - `clamp(self, min_c: float, max_c: float) -> None`

### 4) Base: `Actuator` (abstrata)
- Atributos protegidos:
  - `_on: bool`
- Construtor:
  - `__init__(self, start_on: bool = False)`
- Métodos:
  - `turn_on(self)`, `turn_off(self)`, `is_on(self)`
  - `effect_per_second(self) -> float` (**abstrato**)

### 5) `Fan(Actuator)`
- Atributos:
  - `_cooling_rate_cps: float`
- Construtor:
  - `__init__(self, cooling_rate_cps: float = 0.4, start_on: bool = False)`
- Métodos:
  - `effect_per_second(self) -> float`

### 6) `Heater(Actuator)`
- Atributos:
  - `_heating_rate_cps: float`
- Construtor:
  - `__init__(self, heating_rate_cps: float = 0.3, start_on: bool = False)`
- Métodos:
  - `effect_per_second(self) -> float`

### 7) `BidirectionalOnOffController`
- Atributos:
  - `_min_c: float`, `_max_c: float`
- Construtor:
  - `__init__(self, min_c: float = 24.0, max_c: float = 26.0)`
- Método:
  - `control(self, sensor: Sensor, cooler: Actuator, heater: Actuator) -> None`

---

## Código fornecido (`main.py`)

```python
from abc import ABC, abstractmethod
from collections import deque

# TODO: implemente aqui as classes:
# Sensor (base), TemperatureSensor, AveragingTemperatureSensor,
# Actuator (base), Fan, Heater, e BidirectionalOnOffController.

# --------------- SIMULAÇÃO ---------------
def run_simulation(sensor, cooler, heater, ctrl, steps=40):
    """
    Executa a simulação por 'steps' segundos.
    - Ambiente aquece naturalmente +0.10 °C/s.
    - Efeitos térmicos dos atuadores são aplicados em seguida.
    """
    for t in range(steps):
        # 1) Tendência natural do gabinete: aquece +0.10 °C/s
        if hasattr(sensor, "push_sample"):
            sensor.push_sample(+0.10)  # AveragingTemperatureSensor
            sensor.clamp(0.0, 60.0)
        elif hasattr(sensor, "drift"):
            sensor.drift(+0.10)  # TemperatureSensor
            sensor.clamp(0.0, 60.0)

        # 2) Controle
        ctrl.control(sensor, cooler, heater)

        # 3) Aplicar efeitos térmicos dos atuadores
        dT = cooler.effect_per_second() + heater.effect_per_second()

        if hasattr(sensor, "push_sample"):
            sensor.push_sample(dT)
            sensor.clamp(0.0, 60.0)
        elif hasattr(sensor, "drift"):
            sensor.drift(dT)
            sensor.clamp(0.0, 60.0)

        print(f"t={t:2d}s | T={sensor.read():.2f} °C | Cooler={'ON ' if cooler.is_on() else 'OFF'} | Heater={'ON ' if heater.is_on() else 'OFF'}")


if __name__ == "__main__":
    # EXEMPLO 1: sensor com média móvel (mais estável)
    # sensor = AveragingTemperatureSensor(start_c=27.0, window=5, offset=0.0)

    # EXEMPLO 2: sensor simples
    # sensor = TemperatureSensor(start_c=27.0, offset=0.0)

    # Por padrão, vamos usar o sensor com média:
    sensor = AveragingTemperatureSensor(start_c=27.0, window=5, offset=0.0)

    cooler = Fan(cooling_rate_cps=0.4, start_on=False)     # efeito negativo quando ON
    heater = Heater(heating_rate_cps=0.3, start_on=False)  # efeito positivo quando ON

    ctrl = BidirectionalOnOffController(min_c=24.0, max_c=26.0)

    run_simulation(sensor, cooler, heater, ctrl, steps=40)
```

## Como executar

```bash
python3 main.py
```

## Exemplo de saída (esperada)
```text
t= 0s | T=27.10 °C | Cooler=ON  | Heater=OFF
t= 1s | T=26.80 °C | Cooler=ON  | Heater=OFF
t= 5s | T=25.90 °C | Cooler=OFF | Heater=OFF
t=11s | T=24.00 °C | Cooler=OFF | Heater=ON
t=19s | T=26.10 °C | Cooler=ON  | Heater=OFF

```