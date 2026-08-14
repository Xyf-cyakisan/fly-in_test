from __future__ import annotations
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .Hub import Hub
    from .Place import Place


class Drone:
    def __init__(self, d_id: int, start_hub: Hub) -> None:
        self.__id: int = d_id
        self.__place: Place = start_hub
        self.__previous_place: None | Hub = None
        self.__path: list[Hub] = []

    def __getattr__(self, name: str) -> Any:
        if name == "id":
            return self.get_id()
        if name == "place":
            return self.get_place()
        if name == "previous_place":
            return self.get_previous_place()
        if name == "path":
            return self.get_path()
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "id":
            self.set_id(value)
            return
        if name == "place":
            self.set_place(value)
            return
        if name == "previous_place":
            self.set_previous_place(value)
            return
        if name == "path":
            self.set_path(value)
            return
        object.__setattr__(self, name, value)

    def get_id(self) -> int:
        return self.__id

    def set_id(self, value: int) -> None:
        self.__id = value

    def get_place(self) -> Place:
        return self.__place

    def set_place(self, value: Place) -> None:
        self.__place = value

    def get_previous_place(self) -> None | Hub:
        return self.__previous_place

    def set_previous_place(self, value: None | Hub) -> None:
        self.__previous_place = value

    def get_path(self) -> list[Hub]:
        return self.__path

    def set_path(self, path: list[Hub]) -> None:
        self.__path = path

    def move(self) -> str:
        from .Hub import Hub

        place = self.get_place()
        previous_place: Hub | None
        if isinstance(place, Hub):
            previous_place = place
        else:
            previous_place = self.get_previous_place()

        movement = self._get_move()
        place.drone_departure(self.get_id())
        self.set_previous_place(previous_place)
        return movement

    def _get_move(self) -> str:
        from ..model.Connection import Connection

        place = self.__place
        if isinstance(place, Connection):
            next_hub = self.__path[0]
            if next_hub.name == place.hubs[1].name:
                return f"D{str(self.__id)}-" + str(place.hubs[1].name)
            return f"D{str(self.__id)}-" + str(place.__hubs[0].name)

        next_hub_type = self.get_path()[0].get_type()
        if next_hub_type is None:
            return f"D{str(self.__id)}-" + str(self.path[0].name)
        if next_hub_type == "restricted":
            return (
                f"D{str(self.__id)}-"
                + place.name
                + "-"
                + str(self.__path[0].name))
        return f"D{str(self.__id)}-" + str(self.__path[0].name)
