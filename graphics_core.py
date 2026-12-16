"""Shared pixel canvas and integer Bresenham line drawing for COME5101.

Allowed libraries: NumPy (pixel array) and Pillow (image display/save only).
No built-in shape or line drawing functions are used.
"""

from __future__ import annotations

import numpy as np
from PIL import Image

Colour = tuple[int, int, int]


class Canvas:
    """Raster canvas using integer coordinates with y increasing upwards."""

    def __init__(
        self,
        width: int,
        height: int,
        background: Colour = (255, 255, 255),
    ) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Canvas dimensions must be positive.")
        self.width = int(width)
        self.height = int(height)
        self.background = background
        self.pixels = np.empty((self.height, self.width, 3), dtype=np.uint8)
        self.pixels[:, :] = background

    def set_pixel(self, x: int, y: int, colour: Colour) -> None:
        """Set one pixel, converting y-up coordinates to image row index."""
        ix, iy = int(x), int(y)
        if 0 <= ix < self.width and 0 <= iy < self.height:
            image_y = self.height - 1 - iy
            self.pixels[image_y, ix] = colour

    def get_pixel(self, x: int, y: int) -> Colour:
        """Read one pixel colour using y-up coordinates."""
        ix, iy = int(x), int(y)
        if not (0 <= ix < self.width and 0 <= iy < self.height):
            raise IndexError(f"Pixel ({ix}, {iy}) is outside the canvas.")
        image_y = self.height - 1 - iy
        r, g, b = self.pixels[image_y, ix]
        return (int(r), int(g), int(b))

    def save(self, filename: str) -> None:
        Image.fromarray(self.pixels, mode="RGB").save(filename)

    def display(self) -> None:
        Image.fromarray(self.pixels, mode="RGB").show()


def bresenham_with_decisions(
    x1: int, y1: int, x2: int, y2: int
) -> tuple[list[tuple[int, int]], list[int]]:
    """Return ordered Bresenham pixels and decision parameters for all octants.

    Uses integer arithmetic only, following the incremental recurrence from
    the course notes:
      - x-major (dx >= dy): p0 = 2*dy - dx, const1 = 2*dy, const2 = 2*(dy - dx)
      - y-major (dy >  dx): p0 = 2*dx - dy, const1 = 2*dx, const2 = 2*(dx - dy)
    """
    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x2 >= x1 else -1
    sy = 1 if y2 >= y1 else -1

    points: list[tuple[int, int]] = [(x1, y1)]
    decisions: list[int] = []

    if dx == 0 and dy == 0:
        return points, decisions

    x, y = x1, y1
    if dx >= dy:  # x is the major axis
        p = 2 * dy - dx
        const1 = 2 * dy
        const2 = 2 * (dy - dx)
        while x != x2:
            decisions.append(p)
            x += sx
            if p < 0:
                p += const1
            else:
                y += sy
                p += const2
            points.append((x, y))
    else:  # y is the major axis
        p = 2 * dx - dy
        const1 = 2 * dx
        const2 = 2 * (dx - dy)
        while y != y2:
            decisions.append(p)
            y += sy
            if p < 0:
                p += const1
            else:
                x += sx
                p += const2
            points.append((x, y))

    return points, decisions


def bresenham_pixels(x1: int, y1: int, x2: int, y2: int) -> list[tuple[int, int]]:
    """Return ordered integer pixel coordinates along the Bresenham line."""
    points, _ = bresenham_with_decisions(x1, y1, x2, y2)
    return points


def line(
    canvas: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    colour: Colour = (0, 0, 0),
) -> None:
    """Draw a solid 1-pixel Bresenham line onto the canvas."""
    for x, y in bresenham_pixels(x1, y1, x2, y2):
        canvas.set_pixel(x, y, colour)
