from typing import Any

from .Connection import Connection
from .Hub import Hub


class Pathfinder:
    TYPE_VALUES: dict[str, float] = {
        "restricted": 2.0,
        "normal": 1.0,
        "priority": 1.0,
        "blocked": float("inf"),
    }

    def __init__(
        self,
        start_hub: Hub,
        end_hub: Hub,
        hubs: dict[str, Hub],
        connections: list[Connection],
    ) -> None:
        self.__start_hub: Hub = start_hub
        self.__end_hub: Hub = end_hub
        self.__hubs: dict[str, Hub] = hubs
        self.__connections: list[Connection] = connections
        self.__values: dict[str, float] = {}

    def __getattr__(self, name: str) -> Any:
        if name == "start_hub":
            return self.get_start_hub()
        if name == "end_hub":
            return self.get_end_hub()
        if name == "hubs":
            return self.get_hubs()
        if name == "connections":
            return self.get_connections()
        if name == "values":
            return self.get_values()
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
        if name == "values":
            self.set_values(value)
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

    def get_values(self) -> dict[str, float]:
        return self.__values

    def set_values(self, value: dict[str, float]) -> None:
        self.__values = value

    def find_shortest_path(
        self, og_position: Hub, to_avoid: set[Hub]
    ) -> list[Hub]:
        self._setup_Simulation_values()
        fastest_paths: dict[str, tuple[float, list[Hub]]] = {
            hub.name: (float("inf"), []) for hub in list(self.hubs.values())
        }
        queue: list[tuple[float, Hub, list[Hub]]] = [(0, og_position, [])]
        current_path = []
        while queue:
            cheapest = self._get_cheapest(queue)
            current = queue[cheapest]
            current_path = current[2]
            queue.pop(cheapest)
            if current[0] > fastest_paths[current[1].name][0]:
                continue
            else:
                neighbors = self._get_neighbors_of_hub(
                    current[1], current_path, to_avoid
                )
                for neighbor in neighbors:
                    distance = current[0] + self.values[neighbor.name]
                    if (
                        distance < fastest_paths[neighbor.name][0]
                        or distance == fastest_paths[neighbor.name][0]
                        and self.check_priority_in_path(
                            fastest_paths[neighbor.name][1]
                        )
                        is False
                        and self.check_priority_in_path(
                            current_path + [neighbor]
                        )
                        is True
                    ):
                        queue.append(
                            (distance, neighbor, current_path + [neighbor])
                        )
                        fastest_paths[neighbor.name] = (
                            distance,
                            current_path + [neighbor],
                        )
        return fastest_paths[self.end_hub.name][1]

    def _get_neighbors_of_hub(
        self, hub: Hub, current_path: list[Hub], to_avoid: set[Hub]
    ) -> list[Hub]:
        neighbors = []
        if isinstance(hub, Hub):
            for connection in hub.connections:
                neighbor = (
                    connection.hubs[0]
                    if hub == connection.hubs[1]
                    else connection.hubs[1]
                )
                if neighbor not in current_path and neighbor not in to_avoid:
                    neighbors.append(neighbor)
        return neighbors

    def check_priority_in_path(self, hubs: list[Hub]) -> bool:
        for hub in hubs:
            hub_type = getattr(hub, "type", None)
            if hub_type is None:
                continue
            else:
                if hub_type == "priority":
                    return True
        return False

    def _get_cheapest(self, queue: list[tuple[float, Hub, list[Hub]]]) -> int:
        if self.check_priority_in_path([hub[1] for hub in queue]):
            for _, hub, _ in queue:
                hub_type = getattr(hub, "type", None)
                if hub_type is None:
                    continue
                else:
                    if hub_type == "priority":
                        priorised = hub
                        break
            return [hub[1] for hub in queue].index(priorised)
        else:
            return [hub[0] for hub in queue].index(
                min([hub[0] for hub in queue])
            )

    def _setup_Simulation_values(self) -> None:
        self.values = {}
        for hub_name in self.hubs.keys():
            hub_type = getattr(self.hubs[hub_name], "type", None)
            if hub_type is None:
                self.values[hub_name] = 1.0
            else:
                self.values[hub_name] = self.TYPE_VALUES[hub_type]
