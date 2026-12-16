"""Task 2: Midpoint ellipse, four-way symmetry, circles and atom illustration."""
import math
from graphics_core import Canvas, line

BLACK = (20, 20, 20)
BLUE = (30, 90, 190)
RED = (190, 45, 45)

def midpoint_ellipse_points(rx, ry):
    """Return first-quadrant points and region decision parameters.

    Uses the standard midpoint ellipse equations. Decision values may be
    fractional; coordinates and all plotted pixels remain integer-valued.
    """
    if rx < 0 or ry < 0:
        raise ValueError("Ellipse radii cannot be negative.")
    if rx == 0:
        return [(0, y) for y in range(ry, -1, -1)], [], []
    if ry == 0:
        return [(x, 0) for x in range(rx + 1)], [], []

    x, y = 0, ry
    rx2, ry2 = rx*rx, ry*ry
    dx, dy = 2*ry2*x, 2*rx2*y
    p1 = ry2 - rx2*ry + 0.25*rx2
    region1, region2 = [], []
    p1_values = []

    while dx < dy:
        region1.append((x, y))
        p1_values.append(p1)
        x += 1
        dx += 2*ry2
        if p1 < 0:
            p1 += dx + ry2
        else:
            y -= 1
            dy -= 2*rx2
            p1 += dx - dy + ry2

    p2 = (ry2*(x + 0.5)**2 +
          rx2*(y - 1)**2 - rx2*ry2)

    while y >= 0:
        region2.append((x, y))
        x_old, y_old = x, y
        y -= 1
        dy -= 2*rx2
        if p2 > 0:
            p2 += rx2 - dy
        else:
            x += 1
            dx += 2*ry2
            p2 += dx - dy + rx2

    return region1 + region2, p1_values, [p1_values[0] if p1_values else None]

def ellipse(canvas, xc, yc, rx, ry, colour=BLACK):
    """Draw midpoint ellipse using four-way symmetry."""
    points, _, _ = midpoint_ellipse_points(rx, ry)
    for x, y in points:
        for px, py in ((xc+x,yc+y),(xc-x,yc+y),
                       (xc+x,yc-y),(xc-x,yc-y)):
            canvas.set_pixel(px, py, colour)

def circle(canvas, xc, yc, radius, colour=BLACK):
    ellipse(canvas, xc, yc, radius, radius, colour)

def filled_circle(canvas, xc, yc, radius, colour):
    """Fill a disk using horizontal spans; no shape-fill library is used."""
    if radius < 0:
        raise ValueError("Radius cannot be negative.")
    r2 = radius*radius
    for y in range(-radius, radius+1):
        half = math.isqrt(r2 - y*y)
        for x in range(-half, half+1):
            canvas.set_pixel(xc+x, yc+y, colour)

def rotate_point(x, y, angle_degrees):
    theta = math.radians(angle_degrees)
    return (round(x*math.cos(theta) - y*math.sin(theta)),
            round(x*math.sin(theta) + y*math.cos(theta)))

def rotated_ellipse(canvas, xc, yc, rx, ry, angle, colour=BLACK):
    points, _, _ = midpoint_ellipse_points(rx, ry)
    # Plot all four symmetric points after rotating around the common centre.
    for x, y in points:
        for sx, sy in ((x,y),(-x,y),(x,-y),(-x,-y)):
            tx, ty = rotate_point(sx, sy, angle)
            canvas.set_pixel(xc+tx, yc+ty, colour)

def draw_atom(filename="atom.png"):
    canvas = Canvas(500, 500)
    centre = (250, 250)
    rotated_ellipse(canvas, *centre, 170, 65, 0, BLUE)
    rotated_ellipse(canvas, *centre, 170, 65, 60, RED)
    rotated_ellipse(canvas, *centre, 170, 65, 120, BLACK)
    filled_circle(canvas, *centre, 18, (235, 170, 20))
    canvas.save(filename)
    return canvas

def run_tests():
    points, p1_values, _ = midpoint_ellipse_points(8, 6)
    expected_r1 = [(0,6),(1,6),(2,6),(3,6),(4,5),(5,5),(6,4),(7,3)]
    expected_r2 = [(8,2),(8,1),(8,0)]
    assert points[:len(expected_r1)] == expected_r1, points
    assert points[len(expected_r1):] == expected_r2, points
    assert p1_values[0] == -332, p1_values[0]
    # Circle is the special case rx == ry; symmetry is checked by raster pixels.
    c = Canvas(41, 41)
    circle(c, 20, 20, 10)
    assert c.pixels[20, 30].tolist() == list(BLACK)
    assert c.pixels[20, 10].tolist() == list(BLACK)
    print("Task 2 tests passed. p1 =", p1_values[0])
    print("Region 1 (including initial point):", expected_r1[1:])
    print("Region 2:", expected_r2)

if __name__ == "__main__":
    run_tests()
    draw_atom()
    print("Saved atom.png")
