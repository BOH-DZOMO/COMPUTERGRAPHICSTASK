# COME5101 Computer Graphics Systems — Task 1: Styled Lines

## Contents
- `graphics_core.py`: shared pixel canvas module (`Canvas` with `set_pixel(x, y, colour)` and y-up convention) and integer Bresenham line core used across all tasks.
- `task1_styled_lines.py`: Task 1 implementation (all-octant integer Bresenham lines, dashed/dotted bit-pattern line styles, thick lines via parallel spans, 20 × 20 graph paper, and verification tests).
- `requirements.txt`: required Python packages (`numpy`, `pillow`).

## Rules Compliance
- **Language**: Python 3.
- **Libraries**: NumPy is used only for the pixel array and Pillow (`Image.fromarray(...).save()` / `.show()`) only to save or display the image. No built-in drawing functions (such as `PIL.ImageDraw`) are used.
- **Coordinate convention**: Integer coordinates `(x, y)` with `y` increasing upwards; `Canvas.set_pixel` maps `y` to image row `height - 1 - y`.

## Setup

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## How to Run

### Run all Task 1 tests and print decision parameters

```bash
python task1_styled_lines.py --test
```

This verifies:
1. The required exact test case `(5, 5)` to `(17, 12)` (`dx = 12`, `dy = 7`, `p0 = 2`), printing all pixels and decision parameters.
2. Shared `Canvas` y-up coordinate mapping and bounds safety.
3. Bresenham's integer algorithm across all eight octants plus horizontal, vertical, 45° diagonal, and single-point cases.
4. Bit-pattern line styles: dashed (`11110000` repeated) and dotted (`10` repeated).
5. Thick lines of width `w` using `w` parallel spans perpendicular to the major axis (both x-major and y-major).
6. The generated 20 × 20 dotted graph paper with solid, 3-pixel-thick x and y axes.

### Generate the graph-paper image

```bash
python task1_styled_lines.py
```

This creates `graph_paper.png` in the current directory.

Optional flags:
- `--show`: open the generated image after saving.
- `--output <filename>`: save the image to a custom filename.

```bash
python task1_styled_lines.py --output my_graph_paper.png --show
```

## Algorithm Overview & Pseudocode (Task 1)

### 1. Shared Canvas (y-up convention)
```text
PROCEDURE set_pixel(x, y, colour):
    IF 0 <= x < width AND 0 <= y < height THEN
        image_y <- height - 1 - y
        pixels[image_y, x] <- colour
    END IF
```

### 2. Integer Bresenham's Line Algorithm (All 8 Octants)
Following the course notes (`p = (D2 - D1) * major_length`, integer arithmetic only):

```text
FUNCTION bresenham(x1, y1, x2, y2):
    dx <- |x2 - x1|
    dy <- |y2 - y1|
    sx <- +1 if x2 >= x1 else -1
    sy <- +1 if y2 >= y1 else -1
    x <- x1, y <- y1
    PLOT (x, y)

    IF dx >= dy THEN                     # x is the major axis
        p <- 2 * dy - dx                 # p0
        const1 <- 2 * dy
        const2 <- 2 * (dy - dx)
        WHILE x != x2:
            RECORD p
            x <- x + sx
            IF p < 0 THEN
                p <- p + const1
            ELSE
                y <- y + sy
                p <- p + const2
            END IF
            PLOT (x, y)
    ELSE                                 # y is the major axis
        p <- 2 * dx - dy                 # p0
        const1 <- 2 * dx
        const2 <- 2 * (dx - dy)
        WHILE y != y2:
            RECORD p
            y <- y + sy
            IF p < 0 THEN
                p <- p + const1
            ELSE
                x <- x + sx
                p <- p + const2
            END IF
            PLOT (x, y)
```

### 3. Dashed and Dotted Line Styles (Bit Pattern)
```text
PROCEDURE patterned_line(x1, y1, x2, y2, colour, pattern):
    points <- bresenham(x1, y1, x2, y2)
    FOR i FROM 0 TO length(points) - 1:
        IF pattern[i mod length(pattern)] == '1' THEN
            set_pixel(points[i].x, points[i].y, colour)
        END IF
```
- Dashed example: `pattern = "11110000"` repeated.
- Dotted example: `pattern = "10"` repeated.

### 4. Thick Lines (Width `w` Parallel Spans)
```text
PROCEDURE thick_line(x1, y1, x2, y2, colour, w):
    dx <- |x2 - x1|
    dy <- |y2 - y1|
    first_offset <- -(w // 2)
    FOR k FROM 0 TO w - 1:
        offset <- first_offset + k
        IF dx >= dy THEN                 # perpendicular to x-major: shift y
            bresenham_line(x1, y1 + offset, x2, y2 + offset, colour)
        ELSE                             # perpendicular to y-major: shift x
            bresenham_line(x1 + offset, y1, x2 + offset, y2, colour)
        END IF
```

### 5. Graph Paper (20 × 20 Grid)
- Uses 21 vertical and 21 horizontal dotted lines (`"10"`) spaced by `cell_size = 21` pixels (`421 × 421` canvas) to form 20 × 20 cells.
- Draws solid, 3-pixel-thick x and y axes centred at `x = 210` and `y = 210` using `thick_line(..., width=3)`.

## Required Test Case (Exact Match)

Input: `(5, 5)` to `(17, 12)`
- `dx = 12`, `dy = 7`
- `p0 = 2 * 7 - 12 = 2`
- `const1 = 2 * 7 = 14`, `const2 = 2 * (7 - 12) = -10`

Expected and verified pixels:
```text
(5,5) (6,6) (7,6) (8,7) (9,7) (10,8) (11,9) (12,9) (13,10) (14,10) (15,11) (16,11) (17,12)
```

Printed decision parameters (`p0` through `p11`):
```text
[2, -8, 6, -4, 10, 0, -10, 4, -6, 8, -2, 12]
```
