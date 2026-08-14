from typing import Any


class MapConfig:

    COLORS: list[str] = [
        "red",
        "blue",
        "yellow",
        "green",
        "orange",
        "purple",
        "cyan",
        "maroon",
        "brown",
        "lime",
        "magenta",
        "gold",
        "black",
        "darkred",
        "violet",
        "crimson",
        "rainbow",
    ]

    POSSIBLE_VALUES: list[str] = [
        "nb_drones",
        "start_hub",
        "hub",
        "end_hub",
        "connection",
    ]

    VALID_METADATA: dict[str, dict[str, list[str] | None]] = {
        "hub": {
            "color": COLORS,
            "max_drones": None,
            "zone": ["restricted", "priority", "normal", "blocked"],
        },
        "start_hub": {
            "color": COLORS,
            "max_drones": None,
            "zone": ["normal", "priority", "restricted"],
        },
        "end_hub": {
            "color": COLORS,
            "max_drones": None,
            "zone": ["normal", "priority", "restricted"],
        },
        "connection": {"max_link_capacity": None},
    }

    def __init__(
        self,
        nb_drones: int,
        start_hub: tuple[str, int, int],
        end_hub: tuple[str, int, int],
        hub: list[tuple[str, int, int]],
        connection: list[tuple[str, str]],
        metadata: dict[str, dict[str, str | int | None] | None],
    ) -> None:
        self.__nb_drones: int = nb_drones
        self.__start_hub: tuple[str, int, int] = start_hub
        self.__end_hub: tuple[str, int, int] = end_hub
        self.__hub: list[tuple[str, int, int]] = hub
        self.__connection: list[tuple[str, str]] = connection
        self.__metadata: dict[str, dict[str, str | int | None] | None] = (
            metadata
        )

    def __getattr__(self, name: str) -> Any:
        if name == "nb_drones":
            return self.get_nb_drones()
        if name == "start_hub":
            return self.get_start_hub()
        if name == "end_hub":
            return self.get_end_hub()
        if name == "hub":
            return self.get_hub()
        if name == "connection":
            return self.get_connection()
        if name == "metadata":
            return self.get_metadata()
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def __setattr__(self: "MapConfig", name: str, value: Any) -> None:
        if name == "nb_drones":
            self.set_nb_drones(value)
            return
        if name == "start_hub":
            self.set_start_hub(value)
            return
        if name == "end_hub":
            self.set_end_hub(value)
            return
        if name == "hub":
            self.set_hub(value)
            return
        if name == "connection":
            self.set_connection(value)
            return
        if name == "metadata":
            self.set_metadata(value)
            return
        object.__setattr__(self, name, value)

    def get_nb_drones(self) -> int:
        return self.__nb_drones

    def set_nb_drones(self, value: int) -> None:
        self.__nb_drones = value

    def get_start_hub(self) -> tuple[str, int, int]:
        return self.__start_hub

    def set_start_hub(self, value: tuple[str, int, int]) -> None:
        self.__start_hub = value

    def get_end_hub(self) -> tuple[str, int, int]:
        return self.__end_hub

    def set_end_hub(self, value: tuple[str, int, int]) -> None:
        self.__end_hub = value

    def get_hub(self) -> list[tuple[str, int, int]]:
        return self.__hub

    def set_hub(self, value: list[tuple[str, int, int]]) -> None:
        self.__hub = value

    def get_connection(self) -> list[tuple[str, str]]:
        return self.__connection

    def set_connection(self, value: list[tuple[str, str]]) -> None:
        self.__connection = value

    def get_metadata(self) -> dict[str, dict[str, str | int | None] | None]:
        return self.__metadata

    def set_metadata(
        self, value: dict[str, dict[str, str | int | None] | None]
    ) -> None:
        self.__metadata = value

    @classmethod
    def parse(cls, map_name: str | None) -> "MapConfig":
        content, lines = cls._read_file(map_name)
        raw_data = cls._convert_content_to_dict(content, lines)
        cls._all_data_types_covered(raw_data)
        raw_data = cls._convert_nb_drones_value_type(raw_data)
        raw_data = cls._convert_hubs_value_type(raw_data)
        raw_data = cls._convert_connections_value_type(raw_data)
        cls._check_hub_names(raw_data)
        cls._check_connections_duplicate(raw_data)
        cls._check_metadata_type(raw_data)
        cls._check_coordinates_duplicate(raw_data)
        cls._check_if_possible_map(raw_data)
        raw_data.pop("lines")
        return cls(**raw_data)

    @staticmethod
    def _read_file(map_name: str | None) -> tuple[list[str], list[str]]:
        if not isinstance(map_name, str):
            raise FileNotFoundError(
                "Error: Map not found, "
                "please run the program like "
                "so: 'make run MAP='<map_file_path>''"
            )
        content = []
        lines = []
        try:
            with open(map_name, "r") as map:
                for i, line in enumerate(map):
                    if line.startswith("#") or line == "\n":
                        continue
                    else:
                        content.append(line.strip("\n"))
                        lines.append(str(i + 1))
        except FileNotFoundError:
            raise FileNotFoundError(
                "Error: Map not found, "
                "please run the program like "
                "so: 'make run MAP='<map_file_path>''"
            )
        except PermissionError:
            raise PermissionError(
                f"Error: map: '{map_name}' cannot be "
                "read because of permissions."
            )
        else:
            return content, lines

    @staticmethod
    def _check_mandatory_data(line: list[str], line_number: str) -> list[str]:
        str_data = line[1][
            : (line[1].find("[") if line[1].find("[") != -1 else len(line[1]))
        ]
        list_data = [value for value in str_data.split(" ") if value != ""]
        if "hub" in line[0] and len(list_data) != 3:
            raise ValueError(
                f"Error (line {line_number}): {line[0]} "
                "must have 3 values (<name> <x> <y>)"
            )
        elif "connection" in line[0]:
            if len(list_data) != 1:
                raise ValueError(
                    f"Error (line {line_number}): {line[0]} "
                    "must have 1 value (<zone_name1-zone_name2>)"
                )
            list_data = list_data[0].split("-")
            if len(list_data) != 2:
                raise ValueError(
                    f"Error (line {line_number}): {line[0]} "
                    "must have 1 value (<zone_name1-zone_name2>)"
                )
        elif "nb_drones" in line[0] and len(list_data) != 1:
            raise ValueError(
                f"Error (line {line_number}): {line[0]} "
                "must have 1 value (<non_zero_integer>)"
            )
        return list_data

    @classmethod
    def _check_metadata(
        cls, line: list[str], line_number: str
    ) -> dict[str, str] | None:
        brackets = (line[1].find("["), line[1].find("]"))
        if brackets[0] == -1 and brackets[1] == -1:
            return None
        if (
            brackets[0] == -1
            or brackets[1] == -1
            or len(line[1]) > brackets[1] + 1
        ):
            raise ValueError(
                f"Error (line {line_number}): metadata "
                "syntax is [metadata1=value1 metadata2=value2] "
                "at the end of the line"
            )
        str_metadata = line[1][brackets[0] + 1: brackets[1]]
        list_metadata = [
            value for value in str_metadata.split(" ") if value != ""
        ]
        if list_metadata == []:
            raise ValueError(
                f"Error (line {line_number}): metadata "
                "syntax is [metadata1=value1 metadata2=value2] "
                "at the end of the line"
            )
        dict_metadata = {}
        for one_line_metadata in list_metadata:
            metadata = one_line_metadata.split("=")
            if len(metadata) != 2:
                raise ValueError(
                    f"Error (line {line_number}): metadata "
                    "syntax is [metadata1=value1 metadata2=value2] "
                    "at the end of the line"
                )
            else:
                if (
                    line[0] not in cls.VALID_METADATA.keys()
                    or metadata[0] not in cls.VALID_METADATA[line[0]].keys()
                ):
                    raise ValueError(
                        f"Error (line {line_number}): this metadata type "
                        f"is not possible ({metadata[0]}={metadata[1]})"
                    )
                allowed_values = cls.VALID_METADATA[line[0]][metadata[0]]
                if (
                    allowed_values is not None
                    and metadata[1] not in allowed_values
                ):
                    if (
                        metadata[0] == "color"
                        and len(metadata[1].split(" ")) == 1
                    ):
                        metadata[1] = "default"
                    else:
                        raise ValueError(
                            f"Error (line {line_number}): this metadata type "
                            f"is not possible ({metadata[0]}={metadata[1]})"
                        )
                dict_metadata[metadata[0]] = metadata[1]
        return dict_metadata

    @staticmethod
    def _check_hub_names(dict_content: dict[str, Any]) -> None:
        names = []
        if "-" in dict_content["start_hub"][0]:
            raise ValueError(
                "Error (line "
                f"{dict_content['lines'][dict_content['start_hub'][0]]}): name"
                f" '{dict_content['start_hub'][0]}' should not have the "
                "'-' character in them"
            )
        names.append(dict_content["start_hub"][0])
        if dict_content["end_hub"][0] in names:
            raise ValueError(
                "Error (line "
                f"{dict_content['lines'][dict_content['end_hub'][0]]}): "
                f"name '{dict_content['end_hub'][0]}' already exists"
            )
        elif "-" in dict_content["end_hub"][0]:
            raise ValueError(
                "Error (line "
                f"{dict_content['lines'][dict_content['end_hub'][0]]})"
                f": name '{dict_content['end_hub'][0]}' should not have the "
                "'-' character in them"
            )
        names.append(dict_content["end_hub"][0])
        for name, _, _ in dict_content["hub"]:
            if name in names:
                raise ValueError(
                    f"Error (line {dict_content['lines'][name]}): name "
                    f"'{name}' already exists"
                )
            elif "-" in name:
                raise ValueError(
                    f"Error (line {dict_content['lines'][name]}): name "
                    f"'{name}' should not have the '-' character in them"
                )
            names.append(name)
        for connection in dict_content["connection"]:
            if connection[0] not in names or connection[1] not in names:
                not_present = (
                    connection[0]
                    if connection[0] not in names
                    else connection[1] if connection[1] not in names else ""
                )
                raise ValueError(
                    "Error (line "
                    + dict_content["lines"][
                        connection[0] + "-" + connection[1]
                    ]
                    + f"): '{not_present}' does not exists"
                )

    @staticmethod
    def _check_connections_duplicate(dict_content: dict[str, Any]) -> None:
        for i, connection_to_check in enumerate(dict_content["connection"]):
            for y, connection in enumerate(dict_content["connection"]):
                if i != y and set(connection) == set(connection_to_check):
                    raise ValueError(
                        "Error (line "
                        + dict_content["lines"][
                            connection[0] + "-" + connection[1]
                        ]
                        + f"): '{connection[0] + '-' + connection[1]}' "
                        + "this connection already exists"
                    )

    @classmethod
    def _all_data_types_covered(cls, dict_content: dict[str, Any]) -> None:
        values_to_pass: dict[str, bool] = {
            "nb_drones": False,
            "start_hub": False,
            "hub": False,
            "end_hub": False,
            "connection": False,
        }
        for key in cls.POSSIBLE_VALUES:
            if dict_content.get(key, None):
                values_to_pass[key] = True
        not_passed = [
            key
            for key in values_to_pass.keys()
            if values_to_pass[key] is False
        ]
        if not_passed != []:
            raise ValueError(
                f"Error: these value_type are missing "
                f"{not_passed} in map file."
            )
        else:
            dict_content["start_hub"] = dict_content["start_hub"].pop()
            dict_content["end_hub"] = dict_content["end_hub"].pop()

    @staticmethod
    def _convert_nb_drones_value_type(
        dict_content: dict[str, Any],
    ) -> dict[str, Any]:
        try:
            dict_content["nb_drones"] = int(dict_content["nb_drones"])
            if dict_content["nb_drones"] <= 0:
                raise ValueError
        except ValueError:
            raise ValueError(
                f"Error (line {dict_content['lines']['nb_drones']}): "
                "nb_drones needs to be a positive integer higher than 0"
            )
        return dict_content

    @staticmethod
    def _convert_hubs_value_type(
        dict_content: dict[str, Any],
    ) -> dict[str, Any]:
        try:
            dict_content["start_hub"][1] = int(dict_content["start_hub"][1])
            dict_content["start_hub"][2] = int(dict_content["start_hub"][2])
            dict_content["start_hub"] = tuple(dict_content["start_hub"])
        except ValueError:
            raise ValueError(
                "Error (line "
                f"{dict_content['lines'][dict_content['start_hub'][0]]}): "
                "coordinates x and y need to be integers"
            )
        try:
            dict_content["end_hub"][1] = int(dict_content["end_hub"][1])
            dict_content["end_hub"][2] = int(dict_content["end_hub"][2])
            dict_content["end_hub"] = tuple(dict_content["end_hub"])
        except ValueError:
            raise ValueError(
                "Error (line "
                f"{dict_content['lines'][dict_content['end_hub'][0]]}): "
                "coordinates x and y need to be integers"
            )
        try:
            for i in range(len(dict_content["hub"])):
                dict_content["hub"][i][1] = int(dict_content["hub"][i][1])
                dict_content["hub"][i][2] = int(dict_content["hub"][i][2])
                dict_content["hub"][i] = tuple(dict_content["hub"][i])
        except ValueError:
            raise ValueError(
                "Error (line "
                f"{dict_content['lines'][dict_content['hub'][i][0]]}): "
                "coordinates x and y need to be integers"
            )
        return dict_content

    @staticmethod
    def _convert_connections_value_type(
        dict_content: dict[str, Any],
    ) -> dict[str, Any]:
        for i in range(len(dict_content["connection"])):
            dict_content["connection"][i] = tuple(
                dict_content["connection"][i]
            )
        return dict_content

    @classmethod
    def _convert_content_to_dict(
        cls, content: list[str], lines: list[str]
    ) -> dict[str, Any]:
        dict_content: dict[str, Any] = {
            "nb_drones": None,
            "start_hub": [],
            "end_hub": [],
            "hub": [],
            "connection": [],
            "metadata": {},
            "lines": {},
        }
        if content[0].split(":")[0].strip(" ") != "nb_drones":
            raise ValueError(
                "Error: first non-commentary and non-empty line must "
                "be nb_drones."
            )
        for i, str_line in zip(lines, content):
            if str_line.count(":") == 0:
                raise ValueError(
                    f"Error (line {i}): syntax is <value_type>: "
                    "<value> (depends on value_type) [metadata] "
                    "(depends on value_type)"
                )
            else:
                line = str_line.split(":")
                line[0].strip(" ")
                if len(line) != 2 or line[0] not in cls.POSSIBLE_VALUES:
                    raise ValueError(
                        f"Error: (line {i}): value_type can "
                        "ONLY be one of these parameters "
                        f"{[cls.POSSIBLE_VALUES]} "
                        "and syntax has to be like this: "
                        "<value_type>:<value> (depends on"
                        " value_type) [metadata] "
                        "(depends on value_type)"
                    )
                else:
                    line_content = cls._check_mandatory_data(line, i)
                    metadata = cls._check_metadata(line, i)
                    if line[0] == "nb_drones":
                        dict_content["nb_drones"] = line_content[0]
                        dict_content["lines"]["nb_drones"] = i
                        dict_content["metadata"]["nb_drones"] = metadata

                    else:
                        type = line[0]
                        if line[0] not in "connection":
                            dict_content["metadata"][
                                line_content[0]
                            ] = metadata
                            dict_content["lines"][line_content[0]] = i
                        else:
                            dict_content["metadata"][
                                line_content[0] + "-" + line_content[1]
                            ] = metadata
                            dict_content["lines"][
                                line_content[0] + "-" + line_content[1]
                            ] = i
                        dict_content[type].append(line_content)
                    if (
                        len(dict_content["start_hub"]) > 1
                        or len(dict_content["end_hub"]) > 1
                    ):
                        raise ValueError(
                            f"Error (line {i}): Only 1 start_hub and end_hub"
                        )
        return dict_content

    @staticmethod
    def _check_metadata_type(dict_content: dict[str, Any]) -> None:
        if isinstance(
            dict_content["metadata"][dict_content["start_hub"][0]], dict
        ) and dict_content["metadata"][dict_content["start_hub"][0]].get(
            "max_drones", None
        ):
            try:
                dict_content["metadata"][dict_content["start_hub"][0]][
                    "max_drones"
                ] = int(
                    dict_content["metadata"][dict_content["start_hub"][0]][
                        "max_drones"
                    ]
                )
            except ValueError:
                raise ValueError(
                    "Error (line "
                    + dict_content["lines"][dict_content["start_hub"][0]]
                    + "): max_drones for start_hub should be a positive "
                    "integer"
                )
            else:
                dict_content["metadata"][dict_content["start_hub"][0]][
                    "max_drones"
                ] = dict_content["nb_drones"]
        else:
            if isinstance(
                dict_content["metadata"][dict_content["start_hub"][0]], dict
            ):
                dict_content["metadata"][dict_content["start_hub"][0]][
                    "max_drones"
                ] = dict_content["nb_drones"]
            else:
                dict_content["metadata"][dict_content["start_hub"][0]] = {
                    "max_drones": dict_content["nb_drones"]
                }
        if isinstance(
            dict_content["metadata"][dict_content["end_hub"][0]], dict
        ) and dict_content["metadata"][dict_content["end_hub"][0]].get(
            "max_drones", None
        ):
            try:
                dict_content["metadata"][dict_content["end_hub"][0]][
                    "max_drones"
                ] = int(
                    dict_content["metadata"][dict_content["end_hub"][0]][
                        "max_drones"
                    ]
                )
            except ValueError:
                raise ValueError(
                    "Error (line "
                    f"{dict_content['lines'][dict_content['end_hub'][0]]})"
                    ": max_drones for end_hub should be a positive integer"
                )
            else:
                dict_content["metadata"][dict_content["end_hub"][0]][
                    "max_drones"
                ] = dict_content["nb_drones"]
        else:
            if isinstance(
                dict_content["metadata"][dict_content["end_hub"][0]], dict
            ):
                dict_content["metadata"][dict_content["end_hub"][0]][
                    "max_drones"
                ] = dict_content["nb_drones"]
            else:
                dict_content["metadata"][dict_content["end_hub"][0]] = {
                    "max_drones": dict_content["nb_drones"]
                }
        for hub in dict_content["hub"]:
            if isinstance(
                dict_content["metadata"][hub[0]], dict
            ) and dict_content["metadata"][hub[0]].get("max_drones", None):
                try:
                    dict_content["metadata"][hub[0]]["max_drones"] = int(
                        dict_content["metadata"][hub[0]]["max_drones"]
                    )
                    if dict_content["metadata"][hub[0]]["max_drones"] <= 0:
                        raise ValueError
                except ValueError:
                    raise ValueError(
                        f"Error (line {dict_content['lines'][hub[0]]}): "
                        "max_drones for hub should be a positive integer "
                        "higher than at least 0"
                    )
            else:
                if isinstance(dict_content["metadata"][hub[0]], dict):
                    dict_content["metadata"][hub[0]]["max_drones"] = 1
                else:
                    dict_content["metadata"][hub[0]]["max_drones"] = {
                        "max_drones": 1
                    }
        for connection in dict_content["connection"]:
            if isinstance(
                dict_content["metadata"][connection[0] + "-" + connection[1]],
                dict,
            ) and dict_content["metadata"][
                connection[0] + "-" + connection[1]
            ].get(
                "max_link_capacity", None
            ):
                try:
                    dict_content["metadata"][
                        connection[0] + "-" + connection[1]
                    ]["max_link_capacity"] = int(
                        dict_content["metadata"][
                            connection[0] + "-" + connection[1]
                        ]["max_link_capacity"]
                    )
                    if (
                        dict_content["metadata"][
                            connection[0] + "-" + connection[1]
                        ]["max_link_capacity"]
                        <= 0
                    ):
                        raise ValueError
                except ValueError:
                    raise ValueError(
                        "Error (line "
                        + dict_content["lines"][
                            connection[0] + "-" + connection[1]
                        ]
                        + "): max_link_capacity for connection should be a "
                        "positive integer higher than at least 0"
                    )
            else:
                dict_content["metadata"][
                    connection[0] + "-" + connection[1]
                ] = {"max_link_capacity": 1}

    @staticmethod
    def _check_coordinates_duplicate(
        dict_content: dict[str, Any],
    ) -> dict[str, Any]:
        if (
            dict_content["start_hub"][1] == dict_content["end_hub"][1]
            and dict_content["start_hub"][2] == dict_content["end_hub"][2]
        ):
            raise ValueError(
                "Error (line :"
                f"{dict_content['lines'][dict_content['end_hub'][0]]}"
                f"): '{dict_content['end_hub'][0]}' is set at the same"
                f" coordinates as '{dict_content['start_hub'][0]}'"
            )
        for hub_to_check in dict_content["hub"]:
            if (
                hub_to_check[1] == dict_content["start_hub"][1]
                and hub_to_check[2] == dict_content["start_hub"][2]
            ):
                raise ValueError(
                    f"Error (line {dict_content['lines'][hub_to_check[0]]}): "
                    f"'{hub_to_check[0]}' is set at the same coordinates as "
                    f"'{dict_content['start_hub'][0]}'"
                )
            elif (
                hub_to_check[1] == dict_content["end_hub"][1]
                and hub_to_check[2] == dict_content["end_hub"][2]
            ):
                raise ValueError(
                    f"Error (line {dict_content['lines'][hub_to_check[0]]}): "
                    f"'{hub_to_check[0]}' is set at the same coordinates as "
                    f"'{dict_content['end_hub'][0]}'"
                )
            for hub in dict_content["hub"]:
                if (
                    hub_to_check[1] == hub[1]
                    and hub_to_check[2] == hub[2]
                    and hub[0] != hub_to_check[0]
                ):
                    raise ValueError(
                        f"Error (line {dict_content['lines'][hub[0]]}): "
                        f"'{hub[0]}' is set at the same coordinates as "
                        f"'{hub_to_check[0]}'"
                    )
        return dict_content

    @staticmethod
    def _get_connection_for_hub(
        dict_content: dict[str, Any], hub_name: str, linked: set[str]
    ) -> list[str]:
        connected = []
        for connection in dict_content["connection"]:
            if hub_name in connection:
                if hub_name == connection[0] and connection[1] not in linked:
                    other = connection[1]
                    if (
                        dict_content["metadata"][hub_name] is None
                        or dict_content["metadata"][hub_name].get("zone")
                        != "blocked"
                        and dict_content["metadata"][other] is None
                        or dict_content["metadata"][other].get("zone")
                        != "blocked"
                    ):
                        connected.append(other)
                elif hub_name == connection[1] and connection[0] not in linked:
                    other = connection[0]
                    if (
                        dict_content["metadata"][hub_name] is None
                        or dict_content["metadata"][hub_name].get("zone")
                        != "blocked"
                        and dict_content["metadata"][other] is None
                        or dict_content["metadata"][other].get("zone")
                        != "blocked"
                    ):
                        connected.append(other)
            else:
                continue
        return connected

    @classmethod
    def _check_if_possible_map(cls, dict_content: dict[str, Any]) -> None:
        queue = [dict_content["start_hub"][0]]
        linked = set(dict_content["start_hub"][0])
        while queue:
            connected = MapConfig._get_connection_for_hub(
                dict_content, queue[0], linked
            )
            queue.pop(0)
            for hub in connected:
                linked.add(hub)
                queue.append(hub)
            if dict_content["end_hub"][0] in linked:
                break
        if dict_content["end_hub"][0] not in linked:
            raise ValueError(
                "Error: This map is impossible, please change "
                "the configuration"
            )


if __name__ == "__main__":
    try:
        parsed = MapConfig.parse("maps/challenger/01_the_impossible_dream.txt")
    except Exception as e:
        print(e)
    else:
        print(
            "START: ",
            parsed.start_hub,
            "metadata: ",
            parsed.metadata[parsed.start_hub[0]],
        )
        print(
            "end: ",
            parsed.end_hub,
            "metadata: ",
            parsed.metadata[parsed.end_hub[0]],
        )
        print(
            "drones: ",
            parsed.nb_drones,
            "metadata: ",
            parsed.metadata["nb_drones"],
        )
        print()
        for hub in parsed.hub:
            print(
                "hub:",
                hub[0],
                hub[1],
                hub[2],
                "metadata: ",
                parsed.metadata[hub[0]],
            )
        print()
        for connection in parsed.connection:
            print(
                "connection:",
                connection[0],
                connection[1],
                "metadata: ",
                parsed.metadata[connection[0] + "-" + connection[1]],
            )
