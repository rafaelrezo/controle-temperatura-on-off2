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

        # 2) Controle (usa polimorfismo do Sensor e dos Actuators)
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

    # Descomente UMA das linhas acima e comente a outra para comparar.
    # Por padrão, vamos usar o sensor com média:
    sensor = AveragingTemperatureSensor(start_c=27.0, window=5, offset=0.0)

    cooler = Fan(cooling_rate_cps=0.4, start_on=False)     # efeito negativo quando ON
    heater = Heater(heating_rate_cps=0.3, start_on=False)  # efeito positivo quando ON

    ctrl = BidirectionalOnOffController(min_c=24.0, max_c=26.0)

    run_simulation(sensor, cooler, heater, ctrl, steps=40)
