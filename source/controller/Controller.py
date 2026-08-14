from typing import Any
from ..model.Simulation import Simulation
from ..parser.MapConfig import MapConfig
from ..view.PygameView import PygameView


class Controller:
    def __init__(self, map_config_file: str | None):
        self.__map_config_file: str | None = map_config_file
        self.__map_config: MapConfig | None = None
        self.__simulation: Simulation | None = None
        self.__view: PygameView | None = None

    def __getattr__(self, name: str) -> Any:
        if name == "map_config_file":
            return self.get_map_config_file()
        if name == "map_config":
            return self.get_map_config()
        if name == "simulation":
            return self.get_simulation()
        if name == "view":
            return self.get_view()
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "map_config_file":
            self.set_map_config_file(value)
            return
        if name == "map_config":
            self.set_map_config(value)
            return
        if name == "simulation":
            self.set_simulation(value)
            return
        if name == "view":
            self.set_view(value)
            return
        object.__setattr__(self, name, value)

    def get_map_config_file(self) -> str | None:
        return self.__map_config_file

    def set_map_config_file(self, value: str | None) -> None:
        self.__map_config_file = value

    def get_map_config(self) -> MapConfig | None:
        return self.__map_config

    def set_map_config(self, value: MapConfig | None) -> None:
        self.__map_config = value

    def get_simulation(self) -> Simulation | None:
        return self.__simulation

    def set_simulation(self, value: Simulation | None) -> None:
        self.__simulation = value

    def get_view(self) -> PygameView | None:
        return self.__view

    def set_view(self, value: PygameView | None) -> None:
        self.__view = value

    def __set_config(self) -> None:
        self.set_map_config(MapConfig.parse(self.get_map_config_file()))

    def __set_Simulation(self) -> None:
        map_config = self.get_map_config()
        if map_config is None:
            raise ValueError("Map config was not initialized.")
        self.set_simulation(Simulation(map_config))

    def __set_view(self) -> None:
        simulation = self.get_simulation()
        if simulation is None:
            raise ValueError("Simulation was not initialized.")
        self.set_view(
            PygameView(
                len(simulation.drones),
                simulation.start_hub,
                simulation.hubs,
                simulation.connections,
                simulation.tracks,
                simulation.capacity,
            )
        )

    def run(self) -> None:
        self.__set_config()
        self.__set_Simulation()
        self.__set_view()
        simulation = self.get_simulation()
        view = self.get_view()
        if simulation is None or view is None:
            raise ValueError("Simulation or view is not initialized.")
        simulation.run_simulation()
        view.display_simulation()
