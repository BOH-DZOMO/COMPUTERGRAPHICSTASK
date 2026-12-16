"""Task 5: Cohen-Sutherland, Sutherland-Hodgman and viewports."""
from graphics_core import Canvas, line
from task2_ellipses import filled_circle

INSIDE, LEFT, RIGHT, BOTTOM, TOP = 0, 1, 2, 4, 8

def region_code(x,y,xmin,ymin,xmax,ymax):
    code=INSIDE
    if x<xmin: code|=LEFT
    elif x>xmax: code|=RIGHT
    if y<ymin: code|=BOTTOM
    elif y>ymax: code|=TOP
    return code

def code_string(code):
    return format(code,"04b")

def cohen_sutherland_clip(x1,y1,x2,y2,window,verbose=False):
    xmin,ymin,xmax,ymax=window
    c1=region_code(x1,y1,xmin,ymin,xmax,ymax)
    c2=region_code(x2,y2,xmin,ymin,xmax,ymax)
    if verbose:
        print("Initial region codes:",code_string(c1),code_string(c2))
    while True:
        if not (c1|c2):
            return (x1,y1,x2,y2)
        if c1&c2:
            return None
        out=c1 if c1 else c2
        if out&TOP:
            if y2==y1: return None
            x=x1+(x2-x1)*(ymax-y1)/(y2-y1); y=ymax
        elif out&BOTTOM:
            if y2==y1: return None
            x=x1+(x2-x1)*(ymin-y1)/(y2-y1); y=ymin
        elif out&RIGHT:
            if x2==x1: return None
            y=y1+(y2-y1)*(xmax-x1)/(x2-x1); x=xmax
        else: # LEFT
            if x2==x1: return None
            y=y1+(y2-y1)*(xmin-x1)/(x2-x1); x=xmin
        if out==c1:
            x1,y1=x,y
            c1=region_code(x1,y1,xmin,ymin,xmax,ymax)
        else:
            x2,y2=x,y
            c2=region_code(x2,y2,xmin,ymin,xmax,ymax)

def clip_polygon_edge(poly, edge, boundary):
    result=[]
    if not poly: return result
    def inside(p):
        x,y=p
        if edge=="left": return x>=boundary
        if edge=="right": return x<=boundary
        if edge=="bottom": return y>=boundary
        return y<=boundary
    def intersect(a,b):
        x1,y1=a; x2,y2=b
        if edge in ("left","right"):
            x=boundary
            t=0 if x2==x1 else (x-x1)/(x2-x1)
            return (x,y1+t*(y2-y1))
        y=boundary
        t=0 if y2==y1 else (y-y1)/(y2-y1)
        return (x1+t*(x2-x1),y)
    previous=poly[-1]
    for current in poly:
        pin,cin=inside(previous),inside(current)
        if cin:
            if not pin: result.append(intersect(previous,current))
            result.append(current)
        elif pin:
            result.append(intersect(previous,current))
        previous=current
    return result

def sutherland_hodgman(poly,window,verbose=False):
    xmin,ymin,xmax,ymax=window
    result=list(poly)
    for edge,boundary in (("left",xmin),("right",xmax),
                          ("bottom",ymin),("top",ymax)):
        result=clip_polygon_edge(result,edge,boundary)
        if verbose: print(f"After {edge}={boundary}: {result}")
    return result

def point_clip(point,window):
    x,y=point; xmin,ymin,xmax,ymax=window
    return xmin<=x<=xmax and ymin<=y<=ymax

def window_to_viewport(point,window,viewport):
    x,y=point
    wxmin,wymin,wxmax,wymax=window
    vxmin,vymin,vxmax,vymax=viewport
    if wxmax==wxmin or wymax==wymin:
        raise ValueError("Window must have non-zero width and height.")
    sx=(vxmax-vxmin)/(wxmax-wxmin)
    sy=(vymax-vymin)/(wymax-wymin)
    return (vxmin+(x-wxmin)*sx,vymin+(y-wymin)*sy)

def move_window(window,dx,dy):
    xmin,ymin,xmax,ymax=window
    return (xmin+dx,ymin+dy,xmax+dx,ymax+dy)

def draw_viewports(filename="two_viewports.png", zoom_window=(10,10,30,25)):
    """Show one overview and one zoomed/clipped view of the same scene."""
    canvas=Canvas(900,430)
    scene=[(5,15),(35,30),(25,5),(15,35),(5,15)]
    overview=(0,0,40,40)
    left_vp=(20,20,410,390)
    right_vp=(490,20,880,390)
    # Viewport border rectangles are manually rasterized.
    for vp in (left_vp,right_vp):
        x1,y1,x2,y2=vp
        line(canvas,x1,y1,x2,y1,(80,80,80)); line(canvas,x2,y1,x2,y2,(80,80,80))
        line(canvas,x2,y2,x1,y2,(80,80,80)); line(canvas,x1,y2,x1,y1,(80,80,80))
    # Overview scene.
    for a,b in zip(scene,scene[1:]):
        p=window_to_viewport(a,overview,left_vp)
        q=window_to_viewport(b,overview,left_vp)
        line(canvas,round(p[0]),round(p[1]),round(q[0]),round(q[1]),(35,95,190))
    # Zoom scene: clip each segment, then map to right viewport.
    for a,b in zip(scene,scene[1:]):
        clipped=cohen_sutherland_clip(*a,*b,zoom_window)
        if clipped:
            x1,y1,x2,y2=clipped
            p=window_to_viewport((x1,y1),zoom_window,right_vp)
            q=window_to_viewport((x2,y2),zoom_window,right_vp)
            line(canvas,round(p[0]),round(p[1]),round(q[0]),round(q[1]),(190,55,55))
    canvas.save(filename)
    return canvas

def run_tests():
    window=(10,10,30,25)
    clipped=cohen_sutherland_clip(5,15,35,30,window,True)
    expected=(10,17.5,25,25)
    assert clipped is not None
    assert all(abs(a-b)<1e-8 for a,b in zip(clipped,expected)),clipped
    rejected=cohen_sutherland_clip(0,0,8,30,window,True)
    assert rejected is None,rejected
    triangle=[(15,5),(35,20),(20,30)]
    result=sutherland_hodgman(triangle,window,True)
    expected_poly=[(19,25),(16,10),(21.6666666667,10),
                   (30,16.25),(30,23.3333333333),(27.5,25)]
    # Compare polygon vertices independent of starting point and direction.
    def close_point(a,b):
        return abs(a[0]-b[0])<0.02 and abs(a[1]-b[1])<0.02
    assert len(result)==6,result
    assert all(any(close_point(p,q) for q in expected_poly) for p in result),result
    assert not point_clip((8,12),window)
    assert point_clip((20,20),window)
    mapped=window_to_viewport((10,10),window,(0,0,200,150))
    assert mapped==(0,0),mapped
    print("Task 5 tests passed.")
    print("Clipped segment:",clipped)
    print("Rejected segment:",rejected)
    print("Clipped polygon:",result)

if __name__=="__main__":
    run_tests()
    draw_viewports()
    print("Saved two_viewports.png")
