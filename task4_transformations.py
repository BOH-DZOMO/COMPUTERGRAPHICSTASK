"""Task 4: 3x3 homogeneous transformations, reflection and solar hierarchy."""
import math
from graphics_core import Canvas, line
from task2_ellipses import ellipse, filled_circle

def identity():
    return [[1.0,0.0,0.0],[0.0,1.0,0.0],[0.0,0.0,1.0]]

def translation(tx,ty):
    return [[1.0,0.0,tx],[0.0,1.0,ty],[0.0,0.0,1.0]]

def rotation(degrees):
    a=math.radians(degrees); c=math.cos(a); s=math.sin(a)
    return [[c,-s,0.0],[s,c,0.0],[0.0,0.0,1.0]]

def scaling(sx,sy):
    return [[sx,0.0,0.0],[0.0,sy,0.0],[0.0,0.0,1.0]]

def shear(shx,shy):
    return [[1.0,shx,0.0],[shy,1.0,0.0],[0.0,0.0,1.0]]

def matmul(a,b):
    return [[sum(a[i][k]*b[k][j] for k in range(3))
             for j in range(3)] for i in range(3)]

def apply_matrix(m, point):
    x,y=point
    q=[m[0][0]*x+m[0][1]*y+m[0][2],
       m[1][0]*x+m[1][1]*y+m[1][2],
       m[2][0]*x+m[2][1]*y+m[2][2]]
    if abs(q[2]) < 1e-12:
        raise ZeroDivisionError("Homogeneous coordinate is zero.")
    return (q[0]/q[2],q[1]/q[2])

def inverse3(m):
    """General 3x3 inverse using cofactors."""
    a,b,c=m[0]; d,e,f=m[1]; g,h,i=m[2]
    det=a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
    if abs(det)<1e-12: raise ValueError("Matrix is singular.")
    cof=[
        [e*i-f*h, -(d*i-f*g), d*h-e*g],
        [-(b*i-c*h), a*i-c*g, -(a*h-b*g)],
        [b*f-c*e, -(a*f-c*d), a*e-b*d]
    ]
    return [[cof[j][k]/det for j in range(3)] for k in range(3)]

def inverse_composite(*matrices):
    """Inverse of M1*M2*...*Mn = inv(Mn)*...*inv(M1)."""
    result=identity()
    for m in reversed(matrices):
        result=matmul(result,inverse3(m))
    return result

def reflect_about_line(m,c):
    """Reflect about y=m*x+c using the assignment's stated composite."""
    theta=math.atan(m)
    # Matrix convention: column vectors, rightmost transformation first.
    # Translate line down, rotate it onto x-axis, reflect y, undo rotation/translation.
    return matmul(
        translation(0,c),
        matmul(rotation(math.degrees(theta)),
        matmul([[1,0,0],[0,-1,0],[0,0,1]],
        matmul(rotation(-math.degrees(theta)),translation(0,-c))))
    )

def draw_planet(canvas, x, y, radius, colour):
    filled_circle(canvas,round(x),round(y),radius,colour)

def solar_system_frames(count=36, prefix="solar"):
    """Create at least 36 hierarchical sun/planet/moon frames and an animated GIF."""
    if count < 36:
        raise ValueError("The assignment requires at least 36 frames.")
    frames=[]
    for frame in range(count):
        canvas=Canvas(500,500)
        cx=cy=250
        # Orbit guides are rasterized with sampled line segments.
        for radius in (125,35):
            previous=None
            for deg in range(361):
                a=math.radians(deg)
                p=(round(cx+radius*math.cos(a)),round(cy+radius*math.sin(a)))
                if previous is not None:
                    line(canvas,*previous,*p,(205,205,205))
                previous=p
        filled_circle(canvas,cx,cy,22,(255,190,20))

        # Hierarchy: T(center) * R(planet angle) * T(planet orbit radius)
        planet_angle=frame*360/count
        planet_transform=matmul(translation(cx,cy),
                                matmul(rotation(planet_angle),translation(125,0)))
        px,py=apply_matrix(planet_transform,(0,0))
        draw_planet(canvas,px,py,10,(45,115,220))

        # Moon position is relative to the planet, not the global origin.
        moon_angle=frame*720/count
        moon_transform=matmul(planet_transform,
                              matmul(rotation(moon_angle),translation(35,0)))
        mx,my=apply_matrix(moon_transform,(0,0))
        draw_planet(canvas,mx,my,5,(100,100,100))

        name=f"{prefix}_{frame:03d}.png"
        canvas.save(name)
        frames.append(canvas.pixels.copy())
    from PIL import Image
    images=[Image.fromarray(a,mode="RGB") for a in frames]
    images[0].save(f"{prefix}.gif",save_all=True,append_images=images[1:],
                   duration=100,loop=0)
    return frames

def run_tests():
    m=reflect_about_line(1,1)
    p=apply_matrix(m,(4,1))
    q=apply_matrix(m,p)
    assert all(abs(a-b)<1e-8 for a,b in zip(p,(0,5))),p
    assert all(abs(a-b)<1e-8 for a,b in zip(q,(4,1))),q
    expected=[[0,1,-1],[1,0,1],[0,0,1]]
    assert all(abs(m[i][j]-expected[i][j])<1e-8 for i in range(3) for j in range(3)),m
    # Inverse round trip.
    composite=matmul(translation(3,4),matmul(rotation(30),scaling(2,2)))
    inv=inverse3(composite)
    original=(7,-2)
    recovered=apply_matrix(inv,apply_matrix(composite,original))
    assert all(abs(a-b)<1e-8 for a,b in zip(original,recovered))
    print("Task 4 tests passed.")
    print("Reflection matrix:",m)
    print("(4,1) reflected ->",p,"; reflected again ->",q)

if __name__=="__main__":
    run_tests()
    solar_system_frames(36)
    print("Saved 36 solar-system PNG frames and solar.gif")
