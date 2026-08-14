from __future__ import annotations
from typing import TYPE_CHECKING, Any

from .Place import Place

if TYPE_CHECKING:
    from .Drone import Drone

from ..utils.MovementError import MovementError
from .Hub import Hub
from ..utils.simulation_funcs import check_restricted_connections


class Connection:
    def __init__(
        self,
        hubs: tuple[Hub, Hub],
        max_link_capacity: dict[str, str | int | None] | None,
    ) -> None:
        self.__name: str = hubs[0].get_name() + "-" + hubs[1].get_name()
        self.__hubs: list[Hub] = list(hubs)
        self.__max_link_capacity: int | str | None = (
            max_link_capacity.get("max_link_capacity")
            if max_link_capacity is not None
            else 1
        )
        self.__drones: dict[int, Drone] = {}
        self.__passed_through: int = 0

    def __getattr__(self, name: str) -> Any:
        if name == "name":
            return self.get_name()
        if name == "hubs":
            return self.get_hubs()
        if name == "max_link_capacity":
            return self.get_max_link_capacity()
        if name == "drones":
            return self.get_drones()
        if name == "passed_through":
            return self.get_passed_through()
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "name":
            self.set_name(value)
            return
        if name == "hubs":
            self.set_hubs(value)
            return
        if name == "max_link_capacity":
            self.set_max_link_capacity(value)
            return
        if name == "drones":
            self.set_drones(value)
            return
        if name == "passed_through":
            self.set_passed_through(value)
            return
        object.__setattr__(self, name, value)

    def get_name(self) -> str:
        return self.__name

    def set_name(self, value: str) -> None:
        self.__name = value

    def get_hubs(self) -> list[Hub]:
        return self.__hubs

    def set_hubs(self, value: list[Hub]) -> None:
        self.__hubs = value

    def get_max_link_capacity(self) -> int | str | None:
        return self.__max_link_capacity

    def set_max_link_capacity(self, value: int | str | None) -> None:
        self.__max_link_capacity = value

    def get_drones(self) -> dict[int, Drone]:
        return self.__drones

    def set_drones(self, value: dict[int, Drone]) -> None:
        self.__drones = value

    def get_passed_through(self) -> int:
        return self.__passed_through

    def set_passed_through(self, value: int) -> None:
        self.__passed_through = value

    def _get_destination(self, drone_zone: Place) -> Place:
        if drone_zone.name == self.get_hubs()[0].get_name():
            hub_type = getattr(self.get_hubs()[1], "type", None)
            if hub_type is None:
                return self.get_hubs()[1]
            if hub_type == "restricted":
                return self
            return self.get_hubs()[1]
        if drone_zone.name == self.get_hubs()[1].get_name():
            hub_type = getattr(self.get_hubs()[0], "type", None)
            if hub_type is None:
                return self.get_hubs()[0]
            if hub_type == "restricted":
                return self
            return self.get_hubs()[0]
        raise ValueError(
            f"Error: {drone_zone.name} is not any of the two linked "
            f"connections ({self.get_hubs()[0].get_name(),
                            self.get_hubs()[1].get_name()})."
        )

    def _destination_accessible(self, drone: Drone) -> bool:
        if self.get_passed_through() == self.get_max_link_capacity():
            return False
        zone = self._get_destination(drone.get_place())
        max_drones = (
            getattr(zone, "max_drones", 1)
            if isinstance(zone, Hub)
            else (
                getattr(zone, "max_link_capacity", 1)
                if isinstance(zone, Connection)
                else 1
            )
        )
        nb_drones = len(zone.drones)
        if not isinstance(zone, Connection):
            return max_drones > nb_drones
        restricted_hub = (
            zone.hubs[0] if drone.get_place() == zone.hubs[1] else zone.hubs[1]
        )
        if check_restricted_connections(restricted_hub) == getattr(
            restricted_hub, "max_drones", 1
        ):
            return False
        return True

    def drone_passing_through(self, drone: Drone) -> None:
        if self._destination_accessible(drone) is False:
            raise MovementError
        self._get_destination(drone.get_place()).drone_arrival(drone)
        self.set_passed_through(self.get_passed_through() + 1)

    def reset(self) -> None:
        self.set_passed_through(len(self.get_drones()))

    def drone_arrival(self, drone: Drone) -> None:
        self.get_drones()[drone.get_id()] = drone
        drone.set_place(self)

    def drone_departure(self, drone_id: int) -> None:
        self.get_drones()[drone_id].get_path()[0].drone_arrival(
            self.get_drones()[drone_id]
        )
        self.get_drones().pop(drone_id)
