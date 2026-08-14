from typing import Any

import pygame


class DroneSprite(pygame.sprite.Sprite):
    def __init__(
        self,
        id: int,
        color: str | tuple[int, int, int],
        width: int,
        height: int,
    ) -> None:
        pygame.sprite.Sprite.__init__(self)
        self.__width: int = width
        self.__height: int = height
        self.__image: pygame.Surface = pygame.Surface([width, height])
        self.__image.fill(color)
        self.__square: pygame.Rect = self.__image.get_rect()
        self.__id: int = id

    def __getattr__(self, name: str) -> Any:
        if name == "width":
            return self.get_width()
        if name == "height":
            return self.get_height()
        if name == "image":
            return self.get_image()
        if name == "square":
            return self.get_square()
        if name == "id":
            return self.get_id()
        raise AttributeError(
            f"{type(self).__name__!r} object has no attribute {name!r}"
        )

    def __setattr__(self, name: str, value: Any) -> None:
        if name == "width":
            self.set_width(value)
            return
        if name == "height":
            self.set_height(value)
            return
        if name == "image":
            self.set_image(value)
            return
        if name == "square":
            self.set_square(value)
            return
        if name == "id":
            self.set_id(value)
            return
        object.__setattr__(self, name, value)

    def get_width(self) -> int:
        return self.__width

    def set_width(self, value: int) -> None:
        self.__width = value

    def get_height(self) -> int:
        return self.__height

    def set_height(self, value: int) -> None:
        self.__height = value

    def get_image(self) -> pygame.Surface:
        return self.__image

    def set_image(self, value: pygame.Surface) -> None:
        self.__image = value

    def get_square(self) -> pygame.Rect:
        return self.__square

    def set_square(self, value: pygame.Rect) -> None:
        self.__square = value

    def get_id(self) -> int:
        return self.__id

    def set_id(self, value: int) -> None:
        self.__id = value

    def draw(
        self,
        coordinates: tuple[float, float],
        screen: pygame.surface.Surface,
        font: pygame.font.Font,
    ) -> None:
        self.get_square().center = (int(coordinates[0]), int(coordinates[1]))
        screen.blit(self.get_image(), self.get_square())
        number = font.render(str(self.get_id()), True, "white")
        screen.blit(
            number,
            (
                coordinates[0] - self.get_width() // 4,
                coordinates[1] - self.get_height() // 4,
            ),
        )
