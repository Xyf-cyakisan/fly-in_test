from __future__ import annotations
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .Connection import Connection
from ..utils.MovementError import MovementError
from .Drone import Drone


class Hub:
    def __init__(
        self,
        primary_data: tuple[str, int, int],
        metadata: dict[str, str | int | None] | None,
    ) -> None:
        self.__drones: dict[int, Drone] = {}
        self.__name: str = primary_data[0]
        self.__coordinates: tuple[int, int] = (
            primary_data[1],
            primary_data[2],
        )
        self.__connections: list[Connection] = []
        self.__type: str | None = None
        self.__max_drones: int | None = None
        self.__color: str | None = None

        if metadata is not None:
            for key, value in metadata.items():
                if key == "zone":
                    key = "type"
                if key == "type":
                    if isinstance(value, str):
                        self.set_type(value)
                elif key == "max_drones":
                    if isinstance(value, int):
                        self.set_max_drones(value)
                elif key == "color":
                    if isinstance(value, str):
                        self.set_color(value)
                else:
                    setattr(self, key, value)

    def __getattr__(self, name: str) -> Any:
        if name == "drones":
            return self.get_drones()
        if name == "name":
            return self.get_name()
        if name == "coordinates":
            return self.get_coordinates()
        if name == "connections":
            return self.get_connections()
        if name == "place_type":
            return self.get_place_type()
        if name == "type":
            return self.get_type()
        if name == "max_drones":
            return self.get_max_drones()
        if name == "color":
            return self.get_color()
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "drones":
            self.set_drones(value)
            return
        if name == "name":
            self.set_name(value)
            return
        if name == "coordinates":
            self.set_coordinates(value)
            return
        if name == "connections":
            self.set_connections(value)
            return
        if name == "place_type":
            self.set_place_type(value)
            return
        if name == "type":
            self.set_type(value)
            return
        if name == "max_drones":
            self.set_max_drones(value)
            return
        if name == "color":
            self.set_color(value)
            return
        object.__setattr__(self, name, value)

    def get_drones(self) -> dict[int, Drone]:
        return self.__drones

    def set_drones(self, value: dict[int, Drone]) -> None:
        self.__drones = value

    def get_name(self) -> str:
        return self.__name

    def set_name(self, value: str) -> None:
        self.__name = value

    def get_coordinates(self) -> tuple[int, int]:
        return self.__coordinates

    def set_coordinates(self, value: tuple[int, int]) -> None:
        self.__coordinates = value

    def get_connections(self) -> list[Connection]:
        return self.__connections

    def set_connections(self, value: list[Connection]) -> None:
        self.__connections = value

    def get_type(self) -> str | None:
        return self.__type

    def set_type(self, value: str | None) -> None:
        self.__type = value

    def get_max_drones(self) -> int | None:
        return self.__max_drones

    def set_max_drones(self, value: int | None) -> None:
        self.__max_drones = value

    def get_color(self) -> str | None:
        return self.__color

    def set_color(self, value: str | None) -> None:
        self.__color = value

    def setup_connection(self, connection: Connection) -> None:
        self.get_connections().append(connection)

    def drone_arrival(self, drone: Drone) -> None:
        hub_type = self.get_type()
        if hub_type == "blocked":
            raise MovementError
        max_drones = self.get_max_drones()
        if max_drones is not None and max_drones == len(self.get_drones()):
            raise MovementError
        self.get_drones()[drone.get_id()] = drone
        drone.get_path().pop(0)
        drone.set_place(self)

    def _get_connection(self, drone: Drone) -> bool | int:
        for i, connection in enumerate(self.get_connections()):
            if drone.get_path()[0] in connection.hubs:
                return i
        return False

    def drone_departure(self, drone_id: int) -> None:
        drone = self.get_drones()[drone_id]
        connection = self._get_connection(drone)
        if connection is not False:
            self.get_connections()[connection].drone_passing_through(drone)
            self.get_drones().pop(drone_id)
        else:
            raise ValueError(
                f"Error: drone {drone.get_id()} cannot go to "
                f"{drone.get_path()[0].name} from {self.get_name()}"
            )
