from typing import Any

from ..utils.MovementError import MovementError
from .Hub import Hub
from .Connection import Connection
from .Drone import Drone
from ..parser.MapConfig import MapConfig
from .Pathfinder import Pathfinder
from ..utils.simulation_funcs import get_path_len


class Simulation:
    def __init__(self, map_config: MapConfig):
        self.__start_hub: Hub = Hub(
            map_config.start_hub,
            map_config.metadata[map_config.start_hub[0]],
        )
        self.__end_hub: Hub = Hub(
            map_config.end_hub,
            map_config.metadata[map_config.end_hub[0]],
        )
        self.__hubs: dict[str, Hub] = {}
        for hub in map_config.hub:
            self.__hubs[hub[0]] = Hub(hub, map_config.metadata[hub[0]])
        self.__hubs.update(
            {
                self.__start_hub.name: self.__start_hub,
                self.__end_hub.name: self.__end_hub,
            }
        )
        self.__connections: list[Connection] = []
        for connection in map_config.connection:
            self.__connections.append(
                Connection(
                    (self.__hubs[connection[0]], self.__hubs[connection[1]]),
                    map_config.metadata[connection[0] + "-" + connection[1]],
                )
            )
            self.__hubs[connection[0]].setup_connection(self.__connections[-1])
            self.__hubs[connection[1]].setup_connection(self.__connections[-1])
        self.__drones: list[Drone] = []
        for id in range(map_config.nb_drones):
            drone = Drone(id + 1, self.__start_hub)
            self.__drones.append(drone)
            self.__start_hub.drones[id + 1] = drone
        self.__turns: int = 0
        self.__tracks: dict[int, list[tuple[str, str] | str]] = {
            drone.id: [] for drone in self.__drones
        }
        self.__capacity: list[dict[str, str]] = [
            {
                place.name: f"{len(place.drones)}/{
                    getattr(place, "max_drones", 1)}"
                for place in list(self.__hubs.values())
            }
        ]
        self.__pathfinder: Pathfinder | None = None

    def __getattr__(self, name: str) -> Any:
        if name == "start_hub":
            return self.get_start_hub()
        if name == "end_hub":
            return self.get_end_hub()
        if name == "hubs":
            return self.get_hubs()
        if name == "connections":
            return self.get_connections()
        if name == "drones":
            return self.get_drones()
        if name == "turns":
            return self.get_turns()
        if name == "tracks":
            return self.get_tracks()
        if name == "capacity":
            return self.get_capacity()
        if name == "pathfinder":
            return self.get_pathfinder()
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "start_hub":
            self.set_start_hub(value)
            return
        if name == "end_hub":
            self.set_end_hub(value)
            return
        if name == "hubs":
            self.set_hubs(value)
            return
        if name == "connections":
            self.set_connections(value)
            return
        if name == "drones":
            self.set_drones(value)
            return
        if name == "turns":
            self.set_turns(value)
            return
        if name == "tracks":
            self.set_tracks(value)
            return
        if name == "capacity":
            self.set_capacity(value)
            return
        if name == "pathfinder":
            self.set_pathfinder(value)
            return
        object.__setattr__(self, name, value)

    def get_start_hub(self) -> Hub:
        return self.__start_hub

    def set_start_hub(self, value: Hub) -> None:
        self.__start_hub = value

    def get_end_hub(self) -> Hub:
        return self.__end_hub

    def set_end_hub(self, value: Hub) -> None:
        self.__end_hub = value

    def get_hubs(self) -> dict[str, Hub]:
        return self.__hubs

    def set_hubs(self, value: dict[str, Hub]) -> None:
        self.__hubs = value

    def get_connections(self) -> list[Connection]:
        return self.__connections

    def set_connections(self, value: list[Connection]) -> None:
        self.__connections = value

    def get_drones(self) -> list[Drone]:
        return self.__drones

    def set_drones(self, value: list[Drone]) -> None:
        self.__drones = value

    def get_turns(self) -> int:
        return self.__turns

    def set_turns(self, value: int) -> None:
        self.__turns = value

    def get_tracks(self) -> dict[int, list[tuple[str, str] | str]]:
        return self.__tracks

    def set_tracks(
        self, value: dict[int, list[tuple[str, str] | str]]
    ) -> None:
        self.__tracks = value

    def get_capacity(self) -> list[dict[str, str]]:
        return self.__capacity

    def set_capacity(self, value: list[dict[str, str]]) -> None:
        self.__capacity = value

    def get_pathfinder(self) -> Pathfinder | None:
        return self.__pathfinder

    def set_pathfinder(self, value: Pathfinder | None) -> None:
        self.__pathfinder = value

    def _set_pathfinder(self) -> None:
        self.pathfinder: Pathfinder = Pathfinder(
            self.start_hub, self.end_hub, self.hubs, self.connections
        )

    def _set_drones_path(self) -> None:
        for drone in self.drones:
            drone.set_path(
                self.pathfinder.find_shortest_path(self.start_hub, set())
            )

    def _switch_path_trial_and_error(self, drone: Drone) -> None:
        original_path = drone.path
        to_avoid = {drone.path[0]}
        if drone.previous_place is not None:
            to_avoid.add(drone.previous_place)
        if isinstance(drone.place, Hub):
            path = self.pathfinder.find_shortest_path(drone.place, to_avoid)
        if path != []:
            if get_path_len(path) <= get_path_len(original_path) + 1:
                drone.set_path(path)
            else:
                to_avoid.add(path[0])
        if path == []:
            drone.set_path(original_path)
            self.tracks[drone.id].append(("", drone.place.name))
        else:
            while True:
                try:
                    move = drone.move()
                    self.tracks[drone.id].append((move, drone.place.name))
                except MovementError:
                    to_avoid.add(drone.path[0])
                    if isinstance(drone.place, Hub):
                        path = self.pathfinder.find_shortest_path(
                            drone.place, to_avoid
                        )
                    if path == []:
                        drone.set_path(original_path)
                        self.tracks[drone.id].append(("", drone.place.name))
                        break
                    if get_path_len(path) <= get_path_len(original_path) + 1:
                        drone.set_path(path)
                    else:
                        to_avoid.add(path[0])
                else:
                    break

    def run_simulation(self) -> None:
        self._set_pathfinder()
        self._set_drones_path()
        while len(self.end_hub.drones) < len(self.drones):
            for drone in self.drones:
                if drone.place == self.end_hub:
                    self.tracks[drone.id].append(("", drone.place.name))
                    continue
                else:
                    try:
                        move = drone.move()
                        self.tracks[drone.id].append((move, drone.place.name))
                    except MovementError:
                        self._switch_path_trial_and_error(drone)
            self.capacity.append(
                {
                    place.name: f"{len(place.drones)}/{getattr(place,
                                                               "max_drones",
                                                               1)}"
                    for place in list(self.hubs.values())
                }
            )
            for connection in self.connections:
                connection.reset()
            self.turns += 1
