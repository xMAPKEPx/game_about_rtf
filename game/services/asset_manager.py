"""Загрузка и кэширование растровых ресурсов игры.

Все пути строятся относительно файла модуля, поэтому запуск из PyCharm,
VS Code или PowerShell не зависит от текущей рабочей директории.
"""

from pathlib import Path

import pygame


class AssetManager:
    """Единая точка доступа к PNG-ресурсам и статическим слоям текстур."""

    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    IMAGE_ROOT = PROJECT_ROOT / "assets" / "images"
    _images: dict[str, pygame.Surface] = {}
    _scaled_images: dict[tuple[str, tuple[int, int]], pygame.Surface] = {}

    @classmethod
    def load_image(cls, relative_path: str) -> pygame.Surface:
        """Загружает изображение один раз и возвращает кэшированную Surface."""
        normalized = relative_path.replace("\\", "/")
        cached = cls._images.get(normalized)
        if cached is not None:
            return cached

        path = (cls.IMAGE_ROOT / normalized).resolve()
        if not path.is_relative_to(cls.IMAGE_ROOT.resolve()):
            raise ValueError(f"Недопустимый путь к ресурсу: {relative_path}")
        if not path.is_file():
            raise FileNotFoundError(f"Не найден графический ресурс: {path}")

        image = pygame.image.load(str(path))
        # convert_alpha ускоряет вывод, но не требует наличия display для тестов.
        try:
            image = image.convert_alpha()
        except pygame.error:
            pass
        cls._images[normalized] = image
        return image

    @classmethod
    def load_scaled(cls, relative_path: str, size: tuple[int, int]) -> pygame.Surface:
        """Возвращает масштабированную версию изображения из общего кэша."""
        normalized = relative_path.replace("\\", "/")
        key = (normalized, size)
        cached = cls._scaled_images.get(key)
        if cached is not None:
            return cached
        source = cls.load_image(normalized)
        scaled = pygame.transform.smoothscale(source, size)
        cls._scaled_images[key] = scaled
        return scaled

    @classmethod
    def build_tile_layer(
        cls,
        world_size: tuple[int, int],
        areas: list[pygame.Rect],
        primary_tiles: list[str],
        *,
        secondary_tiles: list[str] | None = None,
        tile_size: int = 48,
        base_color: tuple[int, int, int] = (35, 40, 50),
        checkerboard: bool = False,
    ) -> pygame.Surface:
        """Создаёт статический фоновый слой из готовых растровых тайлов."""
        if tile_size <= 0:
            raise ValueError("Размер тайла должен быть положительным")
        if not primary_tiles:
            raise ValueError("Для слоя пола нужен хотя бы один тайл")

        primary = [cls.load_scaled(path, (tile_size, tile_size)) for path in primary_tiles]
        secondary = (
            [cls.load_scaled(path, (tile_size, tile_size)) for path in secondary_tiles]
            if secondary_tiles else None
        )

        layer = pygame.Surface(world_size)
        layer.fill(base_color)
        world_rect = pygame.Rect(0, 0, *world_size)
        previous_clip = layer.get_clip()

        for area in areas:
            clipped_area = area.clip(world_rect)
            if clipped_area.width <= 0 or clipped_area.height <= 0:
                continue
            layer.set_clip(clipped_area)
            rows = (area.height + tile_size - 1) // tile_size
            columns = (area.width + tile_size - 1) // tile_size

            for row in range(rows):
                for column in range(columns):
                    if secondary is not None and checkerboard and (row + column) % 2:
                        tiles = secondary
                        variant = (row * 3 + column * 5) % len(tiles)
                    else:
                        tiles = primary
                        variant = (row * 7 + column * 3) % len(tiles)
                    tile = tiles[variant]
                    layer.blit(tile, (area.x + column * tile_size, area.y + row * tile_size))

        layer.set_clip(previous_clip)
        return layer

    @classmethod
    def blit_stretched(
        cls,
        target: pygame.Surface,
        relative_path: str,
        destination: pygame.Rect,
    ) -> None:
        """Накладывает готовую текстуру на панель мебели без изменения её геометрии."""
        if destination.width <= 0 or destination.height <= 0:
            return
        textured = cls.load_scaled(relative_path, destination.size)
        target.blit(textured, destination)

    @classmethod
    def blit_contained(
        cls,
        target: pygame.Surface,
        relative_path: str,
        destination: pygame.Rect,
        *,
        opacity: int = 255,
    ) -> pygame.Rect:
        """Рисует PNG по центру области, сохраняя исходные пропорции."""
        if destination.width <= 0 or destination.height <= 0:
            return pygame.Rect(destination.topleft, (0, 0))

        source = cls.load_image(relative_path)
        scale = min(destination.width / source.get_width(),
                    destination.height / source.get_height())
        size = (max(1, round(source.get_width() * scale)),
                max(1, round(source.get_height() * scale)))
        image = cls.load_scaled(relative_path, size)
        if opacity < 255:
            image = image.copy()
            image.set_alpha(max(0, min(255, opacity)))

        actual = image.get_rect(center=destination.center)
        target.blit(image, actual)
        return actual
