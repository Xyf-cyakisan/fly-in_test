import os
from typing import Any
from ..model.Hub import Hub
from ..model.Connection import Connection
from .models import DroneSprite

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
try:
    import pygame
except ImportError:
    import sys

    print(
        "Error: Pygame module not found, please use "
        "the 'make install' before running the program"
    )
    sys.exit(1)


class PygameView:

    __COLORS: dict[str, str | tuple[int, int, int]] = {
        "default": "white",
        "black": (0, 0, 0),
        "darkgrey": (40, 40, 45),
        "blue": (0, 128, 255),
        "brown": (120, 70, 30),
        "crimson": (220, 20, 60),
        "cyan": (43, 220, 255),
        "darkred": (139, 0, 0),
        "gold": (255, 215, 0),
        "green": (50, 200, 80),
        "lime": (150, 255, 50),
        "magenta": (200, 0, 200),
        "maroon": (128, 0, 0),
        "orange": (255, 128, 0),
        "purple": (160, 60, 200),
        "rainbow": (255, 100, 150),
        "red": (220, 50, 50),
        "violet": (130, 80, 220),
        "yellow": (220, 200, 30),
        "grey": (192, 192, 192),
    }

    def __init__(
        self,
        nb_drones: int,
        start_hub: Hub,
        hubs: dict[str, Hub],
        connections: list[Connection],
        tracks: dict[int, list[tuple[str, str] | str]],
        capacity: list[dict[str, str]],
    ) -> None:
        self.__nb_drones: int = nb_drones
        self.__start_hub: Hub = start_hub
        self.__hubs: dict[str, Hub] = hubs
        self.__connections: list[Connection] = connections
        self.__tracks: dict[int, list[tuple[str, str] | str]] = tracks
        self.__capacity: list[dict[str, str]] = capacity
        self.__current_turn: int = -1
        self.__actual_turn: int = 0

    def __getattr__(self, name: str) -> Any:
        if name == "nb_drones":
            return self.get_nb_drones()
        if name == "start_hub":
            return self.get_start_hub()
        if name == "hubs":
            return self.get_hubs()
        if name == "connections":
            return self.get_connections()
        if name == "tracks":
            return self.get_tracks()
        if name == "capacity":
            return self.get_capacity()
        if name == "current_turn":
            return self.get_current_turn()
        if name == "actual_turn":
            return self.get_actual_turn()
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "nb_drones":
            self.set_nb_drones(value)
            return
        if name == "start_hub":
            self.set_start_hub(value)
            return
        if name == "hubs":
            self.set_hubs(value)
            return
        if name == "connections":
            self.set_connections(value)
            return
        if name == "tracks":
            self.set_tracks(value)
            return
        if name == "capacity":
            self.set_capacity(value)
            return
        if name == "current_turn":
            self.set_current_turn(value)
            return
        if name == "actual_turn":
            self.set_actual_turn(value)
            return
        object.__setattr__(self, name, value)

    def get_nb_drones(self) -> int:
        return self.__nb_drones

    def set_nb_drones(self, value: int) -> None:
        self.__nb_drones = value

    def get_start_hub(self) -> Hub:
        return self.__start_hub

    def set_start_hub(self, value: Hub) -> None:
        self.__start_hub = value

    def get_hubs(self) -> dict[str, Hub]:
        return self.__hubs

    def set_hubs(self, value: dict[str, Hub]) -> None:
        self.__hubs = value

    def get_connections(self) -> list[Connection]:
        return self.__connections

    def set_connections(self, value: list[Connection]) -> None:
        self.__connections = value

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

    def get_current_turn(self) -> int:
        return self.__current_turn

    def set_current_turn(self, value: int) -> None:
        self.__current_turn = value

    def get_actual_turn(self) -> int:
        return self.__actual_turn

    def set_actual_turn(self, value: int) -> None:
        self.__actual_turn = value

    def _draw_circle(
        self,
        color: str | tuple[int, int, int],
        coords: tuple[float, float],
        hub_type: str,
    ) -> None:
        hub_type_color = {
            "priority": "blue",
            "normal": "black",
            "restricted": "red",
            "blocked": "brown",
        }
        around = hub_type_color[hub_type]
        pygame.draw.circle(self.__screen, around, coords, 35)
        pygame.draw.circle(self.__screen, color, coords, 30)

    def _draw_connections(self) -> None:
        for connection in self.__connections:
            pygame.draw.line(
                self.__screen,
                self.__COLORS["grey"],
                self.__coords[connection.hubs[0].name],
                self.__coords[connection.hubs[1].name],
                20,
            )

    def _draw_hubs(self) -> None:
        for hub in self.__hubs.values():
            hub_type = getattr(hub, "type", None)
            if hub_type is None:
                hub_type = "normal"
            self._draw_circle(
                self.__COLORS[getattr(hub, "color", "default")],
                self.__coords[hub.name],
                hub_type,
            )

    def _print_names(self) -> None:
        for hub in self.__hubs.values():
            text = self.__font.render(hub.name, True, "white", "black")
            coords = self.__coords[hub.name]
            coords = (coords[0] - 35, coords[1] + 45)
            self.__screen.blit(text, coords)

    def _set_distance_between_hubs(self) -> dict[str, dict[int, float]]:
        min_v = {}
        min_v["x"] = min([hub.coordinates[0] for hub in self.__hubs.values()])
        min_v["y"] = min([hub.coordinates[1] for hub in self.__hubs.values()])
        max_v = {}
        max_v["x"] = max([hub.coordinates[0] for hub in self.__hubs.values()])
        max_v["y"] = max([hub.coordinates[1] for hub in self.__hubs.values()])
        covered_by_map_x = self.__screen_x * 0.85
        covered_by_map_y = self.__screen_y * 0.90
        distance_between = {
            "x": (
                (covered_by_map_x - 35) // abs(max_v["x"] - min_v["x"])
                if abs(max_v["x"] - min_v["x"]) != 0
                else 0
            ),
            "y": (
                (covered_by_map_y - 35) // abs(max_v["y"] - min_v["y"])
                if abs(max_v["y"] - min_v["y"]) != 0
                else 0
            ),
        }
        converted_coordinates: dict[str, dict[int, float]] = {"x": {}, "y": {}}
        counter = 0
        if distance_between["y"] == 0:
            converted_coordinates["y"][min_v["y"]] = self.__screen_y // 2
        else:
            for coord in range(min_v["y"], max_v["y"] + 1):
                converted_coordinates["y"][coord] = (
                    distance_between["y"] * counter + self.__screen_y * 0.05
                    if counter != 0
                    else self.__screen_y * 0.05
                )
                counter += 1
            counter = 0
        if distance_between["x"] == 0:
            converted_coordinates["x"][min_v["y"]] = self.__screen_x // 2
        else:
            for coord in range(min_v["x"], max_v["x"] + 1):
                converted_coordinates["x"][coord] = (
                    distance_between["x"] * counter + self.__screen_x * 0.075
                    if counter != 0
                    else self.__screen_x * 0.075
                )
                counter += 1
        return converted_coordinates

    def _initialize_coords_dict(self) -> None:
        converted_coordinates = self._set_distance_between_hubs()
        self.__coords = {}
        for hub in self.__hubs.values():
            self.__coords[hub.name] = (
                converted_coordinates["x"][hub.coordinates[0]],
                converted_coordinates["y"][hub.coordinates[1]],
            )
        for connection in self.__connections:
            self.__coords[connection.name] = (
                (
                    self.__coords[connection.hubs[0].name][0]
                    + self.__coords[connection.hubs[1].name][0]
                )
                / 2,
                (
                    self.__coords[connection.hubs[0].name][1]
                    + self.__coords[connection.hubs[1].name][1]
                )
                / 2,
            )

    def _initialize_pygame(self) -> None:
        pygame.init()
        pygame.font.init()
        self.__screen_x, self.__screen_y = (
            pygame.display.Info().current_w,
            pygame.display.Info().current_h,
        )
        pygame.display.set_icon(
            pygame.image.load("source/assets/fly-in_icone." "png")
        )
        self.__screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.__clock = pygame.time.Clock()
        pygame.display.set_caption("Fly-in")
        self.__screen.fill(self.__COLORS["darkgrey"])
        self.__font = pygame.font.Font(None, 25)

    def _initialize_drones(self) -> None:
        self.__drones = [
            DroneSprite(id, "blue", 25, 25)
            for id in range(1, self.__nb_drones + 1)
        ]
        for drone in self.__drones:
            drone.draw(
                self.__coords[self.__start_hub.name],
                self.__screen,
                self.__font,
            )

    def _print_places_capacity(self, current_turn: int) -> None:
        for place_name, place_capacity in self.__capacity[
            current_turn
        ].items():
            text = self.__font.render(place_capacity, True, "white", "black")
            self.__screen.blit(
                text,
                (
                    self.__coords[place_name][0] - 17.5,
                    self.__coords[place_name][1] - 60,
                ),
            )

    def _print_next_turn(self) -> None:
        if self.__actual_turn != len(self.__tracks[1]):
            self.__screen.fill(self.__COLORS["darkgrey"])
            self._reset_map()
            self.__current_turn += 1
            self.__actual_turn += 1
            for i, drone in enumerate(self.__drones):
                self.__drones[i].draw(
                    self.__coords[
                        self.__tracks[drone.id][self.__current_turn][1]
                    ],
                    self.__screen,
                    self.__font,
                )
            self._print_places_capacity(self.__actual_turn)
            self._print_turn_number()
            print(f"Turn {self.__current_turn + 1}: ", end="")
            for drone in self.__drones:
                print(
                    self.__tracks[drone.id][self.__current_turn][0],
                    end=(
                        " "
                        if self.__tracks[drone.id][self.__current_turn][0]
                        != ""
                        else ""
                    ),
                )
            print()
            pygame.display.flip()

    def _reset_map(self) -> None:
        self._draw_connections()
        self._draw_hubs()
        self._print_names()

    def _print_turn_number(self) -> None:
        text = self.__font.render(
            "Turn: " + str(self.__actual_turn), True, "white", "black"
        )
        self.__screen.blit(text, (0, 0))

    def _reset_whole_visual(self) -> None:
        self.__actual_turn = 0
        self.__current_turn = -1
        self.__screen.fill(self.__COLORS["darkgrey"])
        self._reset_map()
        self._initialize_drones()
        self._print_turn_number()
        self._print_places_capacity(self.__actual_turn)
        pygame.display.flip()

    def display_simulation(self) -> None:
        self._initialize_pygame()
        self._initialize_coords_dict()
        self._reset_map()
        self._initialize_drones()
        self._print_turn_number()
        self._print_places_capacity(self.__actual_turn)
        pygame.display.flip()
        running = True
        while running:
            self.__clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        self._print_next_turn()
                    elif event.key == pygame.K_r:
                        self._reset_whole_visual()
        pygame.quit()
