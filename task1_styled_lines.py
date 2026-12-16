"""
COME5101 Computer Graphics Systems - Task 1: Styled Lines

Implements:
- Uses the shared pixel canvas (`graphics_core.Canvas`) with y-up coordinates.
- Bresenham's line algorithm for all eight octants (integer arithmetic only).
- Dashed and dotted lines controlled by repeating bit patterns.
- Thick lines drawn as w parallel spans perpendicular to the major axis.
- A 20 x 20 dotted graph-paper grid with solid, 3-pixel-thick x and y axes.

Allowed libraries: NumPy (pixel array) and Pillow (image display/save only),
encapsulated inside `graphics_core.py`. No built-in shape/line drawing
functions are used.
"""

from __future__ import annotations

import argparse

from graphics_core import Canvas, Colour, bresenham_with_decisions

BLACK: Colour = (0, 0, 0)
WHITE: Colour = (255, 255, 255)

DASHED_PATTERN = "11110000"
DOTTED_PATTERN = "10"


def bresenham_pixels(
    x1: int, y1: int, x2: int, y2: int
) -> tuple[list[tuple[int, int]], list[int]]:
    """
    Return ordered Bresenham pixels and decision parameters for all octants.

    Delegates to the shared integer implementation in `graphics_core`.
    """
    return bresenham_with_decisions(x1, y1, x2, y2)


def bresenham_line(
    canvas: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    colour: Colour = BLACK,
    print_decisions: bool = False,
) -> list[tuple[int, int]]:
    """Draw a solid Bresenham line and return its plotted coordinates."""
    points, decisions = bresenham_pixels(x1, y1, x2, y2)
    for x, y in points:
        canvas.set_pixel(x, y, colour)

    if print_decisions:
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        p0 = decisions[0] if decisions else None
        print(f"Line ({x1}, {y1}) -> ({x2}, {y2}): dx={dx}, dy={dy}, p0={p0}")
        print("Pixels:", " ".join(f"({x},{y})" for x, y in points))
        print("Decision parameters:", decisions)

    return points


def patterned_line(
    canvas: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    colour: Colour,
    pattern: str,
) -> list[tuple[int, int]]:
    """
    Draw a dashed/dotted line using a repeating bit pattern of '1' and '0'.
    A '1' plots a pixel; a '0' skips it. Returns the plotted coordinates.
    """
    if not pattern or any(bit not in "01" for bit in pattern):
        raise ValueError("Pattern must be a non-empty string of 0s and 1s.")

    points, _ = bresenham_pixels(x1, y1, x2, y2)
    plotted: list[tuple[int, int]] = []
    for index, (x, y) in enumerate(points):
        if pattern[index % len(pattern)] == "1":
            canvas.set_pixel(x, y, colour)
            plotted.append((x, y))
    return plotted


def dashed_line(
    canvas: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    colour: Colour = BLACK,
    pattern: str = DASHED_PATTERN,
) -> list[tuple[int, int]]:
    """Draw a dashed line using a repeating bit pattern (default 11110000)."""
    return patterned_line(canvas, x1, y1, x2, y2, colour, pattern)


def dotted_line(
    canvas: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    colour: Colour = BLACK,
    pattern: str = DOTTED_PATTERN,
) -> list[tuple[int, int]]:
    """Draw a dotted line using a repeating bit pattern (default 10)."""
    return patterned_line(canvas, x1, y1, x2, y2, colour, pattern)


def thick_line(
    canvas: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    colour: Colour,
    width: int,
) -> None:
    """
    Draw a thick line of width w pixels using w parallel spans perpendicular
    to the major axis, as specified in the assignment.

    - For x-major lines (|dx| >= |dy|), spans are offset vertically (along y).
    - For y-major lines (|dy| >  |dx|), spans are offset horizontally (along x).
    """
    if width <= 0:
        raise ValueError("Line width must be a positive integer.")

    dx = abs(x2 - x1)
    dy = abs(y2 - y1)

    # Centre the w parallel spans around the original line.
    first_offset = -(width // 2)

    for offset_index in range(width):
        offset = first_offset + offset_index
        if dx >= dy:
            bresenham_line(canvas, x1, y1 + offset, x2, y2 + offset, colour)
        else:
            bresenham_line(canvas, x1 + offset, y1, x2 + offset, y2, colour)


def draw_graph_paper(
    filename: str = "graph_paper.png",
    cells: int = 20,
    cell_size: int = 21,
) -> Canvas:
    """Draw a 20 x 20 dotted grid with solid, 3-pixel-thick x and y axes."""
    if cells <= 0 or cell_size <= 0:
        raise ValueError("cells and cell_size must be positive.")

    # There are cells + 1 grid lines in each direction, including boundaries.
    extent = cells * cell_size
    canvas = Canvas(extent + 1, extent + 1, background=WHITE)

    for i in range(cells + 1):
        position = i * cell_size
        dotted_line(canvas, position, 0, position, extent, BLACK, DOTTED_PATTERN)
        dotted_line(canvas, 0, position, extent, position, BLACK, DOTTED_PATTERN)

    centre = extent // 2
    thick_line(canvas, 0, centre, extent, centre, BLACK, 3)
    thick_line(canvas, centre, 0, centre, extent, BLACK, 3)

    canvas.save(filename)
    return canvas


def _test_required_case() -> tuple[list[tuple[int, int]], list[int]]:
    """Verify the exact assignment test case: (5, 5) -> (17, 12)."""
    x1, y1, x2, y2 = 5, 5, 17, 12
    expected_pixels = [
        (5, 5), (6, 6), (7, 6), (8, 7), (9, 7), (10, 8),
        (11, 9), (12, 9), (13, 10), (14, 10), (15, 11),
        (16, 11), (17, 12),
    ]
    expected_decisions = [2, -8, 6, -4, 10, 0, -10, 4, -6, 8, -2, 12]

    actual_pixels, decisions = bresenham_pixels(x1, y1, x2, y2)
    assert abs(x2 - x1) == 12
    assert abs(y2 - y1) == 7
    assert actual_pixels == expected_pixels, (
        f"Expected {expected_pixels}, got {actual_pixels}"
    )
    assert decisions == expected_decisions, (
        f"Expected decisions {expected_decisions}, got {decisions}"
    )
    assert decisions[0] == 2, f"Expected p0=2, got {decisions[0]}"
    return actual_pixels, decisions


def _test_canvas_y_up() -> None:
    """Verify shared Canvas uses integer coordinates with y increasing upwards."""
    canvas = Canvas(10, 8, background=WHITE)
    red: Colour = (255, 0, 0)
    blue: Colour = (0, 0, 255)

    # Bottom-left (0, 0) must map to the last image row (height - 1).
    canvas.set_pixel(0, 0, red)
    assert tuple(int(c) for c in canvas.pixels[7, 0]) == red
    assert canvas.get_pixel(0, 0) == red

    # Top-right (9, 7) must map to the first image row (0).
    canvas.set_pixel(9, 7, blue)
    assert tuple(int(c) for c in canvas.pixels[0, 9]) == blue
    assert canvas.get_pixel(9, 7) == blue

    # Out-of-bounds pixels are silently ignored without raising.
    canvas.set_pixel(-1, 0, red)
    canvas.set_pixel(10, 0, red)
    canvas.set_pixel(0, -1, red)
    canvas.set_pixel(0, 8, red)


def _test_all_eight_octants() -> None:
    """Verify Bresenham accuracy, connectedness, and length across all 8 octants."""
    start = (20, 20)
    octant_endpoints = [
        (32, 27),  # Octant 1: dx > dy > 0
        (27, 32),  # Octant 2: dy > dx > 0
        (13, 32),  # Octant 3: dy > -dx > 0
        (8, 27),   # Octant 4: -dx > dy > 0
        (8, 13),   # Octant 5: -dx > -dy > 0
        (13, 8),   # Octant 6: -dy > -dx > 0
        (27, 8),   # Octant 7: -dy > dx > 0
        (32, 13),  # Octant 8: dx > -dy > 0
    ]

    for end in octant_endpoints:
        points, decisions = bresenham_pixels(*start, *end)
        dx = abs(end[0] - start[0])
        dy = abs(end[1] - start[1])
        sx = 1 if end[0] >= start[0] else -1
        sy = 1 if end[1] >= start[1] else -1

        assert points[0] == start
        assert points[-1] == end
        assert len(points) == max(dx, dy) + 1
        assert len(decisions) == max(dx, dy)

        # Every coordinate must be an integer, 8-connected, monotonic, and
        # within 0.5 pixel of the true line along the minor axis.
        for idx, (x, y) in enumerate(points):
            assert isinstance(x, int) and isinstance(y, int)
            if idx > 0:
                px, py = points[idx - 1]
                step_x, step_y = x - px, y - py
                assert step_x in (0, sx) and step_y in (0, sy)
                assert abs(step_x) <= 1 and abs(step_y) <= 1
            if dx >= dy:
                exact_y = start[1] + (end[1] - start[1]) * (x - start[0]) / (end[0] - start[0])
                assert abs(y - exact_y) <= 0.5 + 1e-9
            else:
                exact_x = start[0] + (end[0] - start[0]) * (y - start[1]) / (end[1] - start[1])
                assert abs(x - exact_x) <= 0.5 + 1e-9

    # Axis-aligned, 45-degree diagonal, and single-point edge cases.
    assert bresenham_pixels(2, 4, 7, 4)[0] == [(x, 4) for x in range(2, 8)]
    assert bresenham_pixels(7, 4, 2, 4)[0] == [(x, 4) for x in range(7, 1, -1)]
    assert bresenham_pixels(3, 1, 3, 6)[0] == [(3, y) for y in range(1, 7)]
    assert bresenham_pixels(3, 6, 3, 1)[0] == [(3, y) for y in range(6, 0, -1)]
    assert bresenham_pixels(1, 1, 5, 5)[0] == [(i, i) for i in range(1, 6)]
    assert bresenham_pixels(5, 1, 1, 5)[0] == [(5 - i, 1 + i) for i in range(5)]
    assert bresenham_pixels(4, 4, 4, 4) == ([(4, 4)], [])


def _test_line_styles() -> None:
    """Verify bit-pattern dashed and dotted lines."""
    canvas = Canvas(20, 10, background=WHITE)

    # Dashed line with the assignment's example pattern "11110000" repeated.
    plotted_dashed = dashed_line(canvas, 0, 5, 15, 5, BLACK, DASHED_PATTERN)
    expected_dashed = [(x, 5) for x in (0, 1, 2, 3, 8, 9, 10, 11)]
    assert plotted_dashed == expected_dashed
    for x in range(16):
        expected_colour = BLACK if x in (0, 1, 2, 3, 8, 9, 10, 11) else WHITE
        assert canvas.get_pixel(x, 5) == expected_colour

    # Dotted line with pattern "10" repeated.
    plotted_dotted = dotted_line(canvas, 0, 2, 9, 2, BLACK, DOTTED_PATTERN)
    expected_dotted = [(x, 2) for x in (0, 2, 4, 6, 8)]
    assert plotted_dotted == expected_dotted
    for x in range(10):
        expected_colour = BLACK if x % 2 == 0 else WHITE
        assert canvas.get_pixel(x, 2) == expected_colour

    # Invalid patterns must raise ValueError.
    for bad_pattern in ("", "102", "abc"):
        try:
            patterned_line(canvas, 0, 0, 5, 0, BLACK, bad_pattern)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Expected ValueError for pattern {bad_pattern!r}")


def _test_thick_lines() -> None:
    """Verify w parallel spans perpendicular to the major axis."""
    canvas = Canvas(20, 20, background=WHITE)

    # x-major line (horizontal) of width 3 -> spans at y = 9, 10, 11.
    thick_line(canvas, 2, 10, 12, 10, BLACK, 3)
    for x in range(2, 13):
        assert canvas.get_pixel(x, 8) == WHITE
        assert canvas.get_pixel(x, 9) == BLACK
        assert canvas.get_pixel(x, 10) == BLACK
        assert canvas.get_pixel(x, 11) == BLACK
        assert canvas.get_pixel(x, 12) == WHITE

    # y-major line (vertical) of width 3 -> spans at x = 14, 15, 16.
    thick_line(canvas, 15, 2, 15, 12, BLACK, 3)
    for y in range(2, 13):
        assert canvas.get_pixel(13, y) == WHITE
        assert canvas.get_pixel(14, y) == BLACK
        assert canvas.get_pixel(15, y) == BLACK
        assert canvas.get_pixel(16, y) == BLACK
        assert canvas.get_pixel(17, y) == WHITE

    # Non-positive width must raise ValueError.
    try:
        thick_line(canvas, 0, 0, 5, 5, BLACK, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for width=0")


def _test_graph_paper(canvas: Canvas, cells: int = 20, cell_size: int = 21) -> None:
    """Verify graph-paper dimensions, 3-px axes, and dotted grid lines."""
    extent = cells * cell_size
    centre = extent // 2
    assert canvas.width == extent + 1 and canvas.height == extent + 1

    # Solid 3-pixel-thick x-axis (y = centre-1, centre, centre+1) and y-axis.
    for coord in range(extent + 1):
        for offset in (-1, 0, 1):
            assert canvas.get_pixel(coord, centre + offset) == BLACK
            assert canvas.get_pixel(centre + offset, coord) == BLACK

    # Verify dotted pattern along an interior grid line away from the axes.
    grid_x = cell_size  # first interior vertical grid line
    for y in range(1, cell_size):
        expected_colour = BLACK if y % 2 == 0 else WHITE
        assert canvas.get_pixel(grid_x, y) == expected_colour


def run_tests() -> None:
    """Run all Task 1 verification tests and print required test output."""
    actual_pixels, decisions = _test_required_case()
    _test_canvas_y_up()
    _test_all_eight_octants()
    _test_line_styles()
    _test_thick_lines()

    print("All Task 1 tests passed.")
    print("Required test case: Bresenham from (5, 5) to (17, 12)")
    print("  dx = 12, dy = 7, p0 = 2")
    print("  Pixels:", " ".join(f"({x},{y})" for x, y in actual_pixels))
    print("  Decision parameters:", decisions)


def main() -> None:
    parser = argparse.ArgumentParser(description="COME5101 Task 1 styled lines")
    parser.add_argument(
        "--output",
        default="graph_paper.png",
        help="Output image filename (default: graph_paper.png)",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run the assignment test cases",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Open the generated graph-paper image",
    )
    args = parser.parse_args()

    if args.test:
        run_tests()

    canvas = draw_graph_paper(args.output)
    if args.test:
        _test_graph_paper(canvas)
        print("Graph paper verification passed.")

    print(f"Graph paper saved to: {args.output}")

    if args.show:
        canvas.display()


if __name__ == "__main__":
    main()
