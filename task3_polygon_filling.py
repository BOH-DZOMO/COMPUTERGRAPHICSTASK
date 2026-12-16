"""Task 3: Polygon scan-line filling, fill rules, patterns and span seed fill."""
from collections import defaultdict
from graphics_core import Canvas, line

BLACK = (20,20,20)
BLUE = (40,100,210)
RED = (210,60,60)

def edge_table(vertices):
    """Build ET entries: y_max, x at y_min, inverse slope, winding direction."""
    et = defaultdict(list)
    n = len(vertices)
    for i in range(n):
        x1,y1 = vertices[i]
        x2,y2 = vertices[(i+1)%n]
        if y1 == y2:  # horizontal edges do not contribute to crossings
            continue
        if y1 < y2:
            ymin,ymax,x_at_ymin,inv_slope,wind = y1,y2,x1,(x2-x1)/(y2-y1),1
        else:
            ymin,ymax,x_at_ymin,inv_slope,wind = y2,y1,x2,(x1-x2)/(y1-y2),-1
        et[ymin].append([ymax, float(x_at_ymin), inv_slope, wind])
    return et

def pattern_colour(x, y, pattern, base_colour):
    if pattern == "solid":
        return base_colour
    if pattern == "checker":
        return base_colour if ((x//4 + y//4) % 2 == 0) else (245,245,245)
    if pattern == "hatch":
        return base_colour if ((x+y) % 8 < 2) else (245,245,245)
    raise ValueError("pattern must be solid, checker or hatch")

def scanline_fill(canvas, vertices, colour=BLUE,
                  rule="even-odd", pattern="solid"):
    """Fill polygon with an Edge Table and Active Edge Table."""
    if rule not in ("even-odd", "non-zero"):
        raise ValueError("rule must be even-odd or non-zero")
    et = edge_table(vertices)
    if not et:
        return
    y = min(et)
    y_end = max(v[1] for v in vertices)
    aet = []

    while y < y_end:
        aet.extend(et.get(y, []))
        aet = [e for e in aet if e[0] > y]
        aet.sort(key=lambda e: e[1])

        if rule == "even-odd":
            for i in range(0, len(aet)-1, 2):
                x_start = math_ceil(aet[i][1])
                x_end = math_ceil(aet[i+1][1]) - 1
                for x in range(x_start, x_end+1):
                    canvas.set_pixel(x, y, pattern_colour(x,y,pattern,colour))
        else:
            winding = 0
            start_x = None
            for e in aet:
                previous = winding
                winding += e[3]
                if previous == 0 and winding != 0:
                    start_x = e[1]
                elif previous != 0 and winding == 0 and start_x is not None:
                    for x in range(math_ceil(start_x), math_ceil(e[1])):
                        canvas.set_pixel(x, y, pattern_colour(x,y,pattern,colour))
                    start_x = None

        for e in aet:
            e[1] += e[2]
        y += 1

def math_ceil(value):
    import math
    return math.ceil(value - 1e-10)

def point_in_polygon(x, y, vertices):
    """Even-odd point-in-polygon test used by seed fill."""
    inside = False
    n = len(vertices)
    for i in range(n):
        x1,y1 = vertices[i]
        x2,y2 = vertices[(i+1)%n]
        if (y1 > y) != (y2 > y):
            cross_x = x1 + (y-y1)*(x2-x1)/(y2-y1)
            if x < cross_x:
                inside = not inside
    return inside

def span_seed_fill(canvas, seed, boundary, fill, bounds=None):
    """
    Non-recursive span seed fill. Expands a seed to a horizontal run and
    stores only one seed for each qualifying run above and below.
    The polygon interior is determined by point_in_polygon.
    """
    sx, sy = seed
    if bounds is None:
        bounds = (0, canvas.width-1, 0, canvas.height-1)
    xmin,xmax,ymin,ymax = bounds
    stack = [(sx,sy)]
    visited = set()

    while stack:
        x,y = stack.pop()
        if not (xmin <= x <= xmax and ymin <= y <= ymax):
            continue
        if (x,y) in visited or not point_in_polygon(x+0.5,y+0.5,boundary):
            continue

        left = x
        while left-1 >= xmin and (left-1,y) not in visited and point_in_polygon(left-0.5,y+0.5,boundary):
            left -= 1
        right = x
        while right+1 <= xmax and (right+1,y) not in visited and point_in_polygon(right+1.5,y+0.5,boundary):
            right += 1

        for px in range(left,right+1):
            visited.add((px,y))
            canvas.set_pixel(px,y,fill)

        for ny in (y-1,y+1):
            if ymin <= ny <= ymax:
                run_found = False
                for px in range(left,right+1):
                    if (px,ny) not in visited and point_in_polygon(px+0.5,ny+0.5,boundary):
                        if not run_found:
                            stack.append((px,ny))
                            run_found = True
                    else:
                        run_found = False

def star_vertices(scale=20):
    return [(10*scale,0*scale),(16*scale,18*scale),
            (1*scale,7*scale),(19*scale,7*scale),(4*scale,18*scale)]

def draw_star_comparison(filename="star_fill_rules.png"):
    # Two panels: even-odd on left, non-zero on right.
    canvas = Canvas(820, 440)
    verts = star_vertices(20)
    left = [(x+20,y+20) for x,y in verts]
    right = [(x+420,y+20) for x,y in verts]
    scanline_fill(canvas,left,BLUE,"even-odd","checker")
    scanline_fill(canvas,right,RED,"non-zero","hatch")
    for poly in (left,right):
        for i in range(len(poly)):
            line(canvas,*poly[i],*poly[(i+1)%len(poly)],BLACK)
    canvas.save(filename)
    return canvas

def run_tests():
    # The supplied star has winding number 2 at the centre, so non-zero fills it.
    v = star_vertices(1)
    c_even = Canvas(24,24)
    c_nonzero = Canvas(24,24)
    scanline_fill(c_even,v,BLUE,"even-odd")
    scanline_fill(c_nonzero,v,RED,"non-zero")
    # Pixel centre around (10,9) is expected to distinguish the rules.
    even_pixel = c_even.pixels[c_even.height-1-9,10].tolist()
    nonzero_pixel = c_nonzero.pixels[c_nonzero.height-1-9,10].tolist()
    assert nonzero_pixel == list(RED), (10,9,nonzero_pixel)
    assert even_pixel != list(BLUE), (10,9,even_pixel)
    print("Task 3 star rule test passed.")
    print("Centre pixel (10,9): even-odd =", even_pixel,
          "; non-zero =", nonzero_pixel)

if __name__ == "__main__":
    import math
    run_tests()
    draw_star_comparison()
    print("Saved star_fill_rules.png")
