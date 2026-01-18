from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random


paused = False
cheat_mode = False
game_over = False

drop_x = 0
drop_y = 430
drop_speed = 1.2      

bar_x = 0
score = 0

def random_bright_color():
    base = 0.4
    return (base + random.random() * (1 - base),
            base + random.random() * (1 - base),
            base + random.random() * (1 - base))

col_r, col_g, col_b = random_bright_color()

def find_zone(a1, b1, a2, b2):
    dx = a2 - a1
    dy = b2 - b1
    if abs(dx) >= abs(dy):
        if dx >= 0 and dy >= 0: return 0
        if dx < 0 and dy >= 0: return 3
        if dx < 0 and dy < 0: return 4
        return 7
    else:
        if dx >= 0 and dy >= 0: return 1
        if dx < 0 and dy >= 0: return 2
        if dx < 0 and dy < 0: return 5
        return 6


def to_zone0(x, y, z):
    table = [
        ( x,  y),
        ( y,  x),
        ( y, -x),
        (-x,  y),
        (-x, -y),
        (-y, -x),
        (-y,  x),
        ( x, -y)
    ]
    return table[z]


def from_zone0(x, y, z):
    table = [
        ( x,  y),
        ( y,  x),
        (-y,  x),
        (-x,  y),
        (-x, -y),
        (-y, -x),
        ( y, -x),
        ( x, -y)
    ]
    return table[z]

def draw_line_m(x1, y1, x2, y2):
   
    zone = find_zone(x1, y1, x2, y2)
    sx, sy = to_zone0(x1, y1, zone)
    ex, ey = to_zone0(x2, y2, zone)

    if sx > ex:
        sx, ex = ex, sx
        sy, ey = ey, sy

    dx = ex - sx
    dy = ey - sy
    d_val = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)
    cx, cy = sx, sy

    glBegin(GL_POINTS)
    while cx <= ex:
        ox, oy = from_zone0(cx, cy, zone)
        glVertex2f(ox, oy)

        if d_val < 0:
            d_val += incE
        else:
            d_val += incNE
            cy += 1

        cx += 1
    glEnd()

def has_collided(box1, box2):
    return (
        box1["x"] < box2["x"] + box2["w"] and
        box1["x"] + box1["w"] > box2["x"] and
        box1["y"] < box2["y"] + box2["h"] and
        box1["y"] + box1["h"] > box2["y"]
    )

def draw_object():

    if game_over:
        return

    glColor3f(col_r, col_g, col_b)
    w = 25
    h = 40  

    draw_line_m(drop_x - w, drop_y, drop_x,       drop_y + h)
    draw_line_m(drop_x,       drop_y + h, drop_x + w, drop_y)
    draw_line_m(drop_x + w, drop_y,       drop_x,     drop_y - h)
    draw_line_m(drop_x,       drop_y - h, drop_x - w, drop_y)


def draw_catcher():
    
    if game_over:
        glColor3f(1, 0, 0)
    else:
        glColor3f(1, 1, 1)

    half = 150
    height = 35
    top_y = -400

    L = bar_x - half
    R = bar_x + half
    T = top_y
    B = top_y - height

   
    draw_line_m(L,      T, R,      T)
    draw_line_m(R,      T, R - 25, B)
    draw_line_m(R - 25, B, L + 25, B)
    draw_line_m(L + 25, B, L,      T)


def draw_buttons():
    
    glColor3f(1, 0.8, 0) 
    if paused:
      
        draw_line_m(-20, 440, 20, 410)
        draw_line_m(20, 410, -20, 380)
        draw_line_m(-20, 380, -20, 440)
    else:
       
        draw_line_m(-20, 440, -20, 380)
        draw_line_m(20,  440,  20, 380)

    glColor3f(0, 1, 1)
    draw_line_m(-330, 410, -300, 440)
    draw_line_m(-330, 410, -300, 380)
    draw_line_m(-330, 410, -270, 410)

    glColor3f(1, 0, 0)
    draw_line_m(270, 440, 310, 380)
    draw_line_m(270, 380, 310, 440)


def reset_diamond():
    global drop_x, drop_y, col_r, col_g, col_b
    drop_y = 470
    drop_x = random.randint(-320, 320)
    col_r, col_g, col_b = random_bright_color()


def animate():
    global drop_y, drop_x, score, game_over, col_r, col_g, col_b, bar_x, drop_speed

    if paused or game_over:
        return

    drop_y -= drop_speed

    diamond_bottom = drop_y + 80

    if diamond_bottom < -420:
        game_over = True
        print("GAME OVER | Final Score:", score)
        glutPostRedisplay()
        return

    catcher_top = -400
    L = bar_x - 150
    R = bar_x + 150

    if drop_y <= catcher_top:
        if L <= drop_x <= R:
            score += 1
            print("Score:", score)
            drop_y = 470
            drop_x = random.randint(-320, 320)
            col_r, col_g, col_b = random.random(), random.random(), random.random()

    if cheat_mode:
        if bar_x < drop_x:
            bar_x += 2.2
        elif bar_x > drop_x:
            bar_x -= 2.2

    drop_speed = min(drop_speed + 0.0000000000001, 8)

    glutPostRedisplay()



def keyboard_listener(key, x, y):
    global cheat_mode
    if key == b'c':
        cheat_mode = not cheat_mode
        print("Cheat Mode:", cheat_mode)


def mouse_listener(button, state, x, y):
    global paused, score, drop_x, drop_y, game_over, drop_speed, bar_x, col_r, col_g, col_b

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:

      
        world_x = x - 350
        world_y = (900 - y) - 450

        if -20 <= world_x <= 20 and 380 <= world_y <= 440:

            if not game_over:
                paused = not paused
                print("Paused:", paused)

        if -330 <= world_x <= -270 and 380 <= world_y <= 440:

            score = 0
            drop_speed = 1.2
            game_over = False
            paused = False
            bar_x = 0
            reset_diamond()
            print("Starting Over")


        if 270 <= world_x <= 310 and 380 <= world_y <= 440:
            print("Goodbye | Final Score:", score)
            glutLeaveMainLoop()

    glutPostRedisplay()


def special_key_listener(key, x, y):
    global bar_x


    if paused or game_over:
        return

    move = 25
    if key == GLUT_KEY_LEFT:
        bar_x -= move
    elif key == GLUT_KEY_RIGHT:
        bar_x += move

 
    bar_x = max(-200, min(200, bar_x))
    glutPostRedisplay()



def setup_projection():
    glViewport(0, 0, 700, 900)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-350, 350, -450, 450, -1, 1)
    glMatrixMode(GL_MODELVIEW)


def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()

    draw_object()
    draw_catcher()
    draw_buttons()

    glutSwapBuffers()


def main():
    glutInit()
    glutInitWindowSize(700, 900)
    glutInitDisplayMode(GLUT_RGBA)
    glutCreateWindow(b"Diamond Catch")

    glutDisplayFunc(display)
    glutIdleFunc(animate)

    glutMouseFunc(mouse_listener)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)

    glutMainLoop()


if __name__ == "__main__":
    main()
