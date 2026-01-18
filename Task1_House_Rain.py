

# Task 1: House in Rainfall (PyOpenGL)
# Controls:
#   Left/Right Arrow - bend rain left/right
#   D - transition to day (lighter)
#   N - transition to night (darker)
#
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random, time, math

WIN_W, WIN_H = 600, 600

NUM_RAIN = 200
rain = []
rain_bend = 0.0
bend_step = 0.02

skin_color = [0.2, 0.2, 0.35]
day_color = [0.9, 0.85, 0.7]
night_color = [0.15, 0.15, 0.25]
skin_target = skin_color[:]
skin_step = 0.01

bg_dark = [0.05, 0.05, 0.08]
bg_light = [0.8, 0.9, 1.0]
bg_color = bg_dark[:]
bg_target = bg_color[:]

def init_rain():
    global rain
    rain = []
    for i in range(NUM_RAIN):
        x = random.uniform(0, WIN_W)
        y = random.uniform(0, WIN_H)
        speed = random.uniform(1.0, 3.5)
        length = random.uniform(6, 14)
        rain.append({'x': x, 'y': y, 's': speed, 'len': length})

def draw_house():
    ox, oy, w, h = 150, 100, 300, 200
    glColor3f(*skin_color)
    glBegin(GL_TRIANGLES)
    glVertex2f(ox, oy); glVertex2f(ox+w, oy); glVertex2f(ox, oy+h)
    glVertex2f(ox+w, oy); glVertex2f(ox+w, oy+h); glVertex2f(ox, oy+h)
    glEnd()
    glColor3f(0.55, 0.12, 0.07)
    glBegin(GL_TRIANGLES)
    glVertex2f(ox-20, oy+h); glVertex2f(ox+w+20, oy+h); glVertex2f(ox+w/2, oy+h+100)
    glEnd()
    glColor3f(0.25, 0.12, 0.05)
    dx, dy, dw, dh = ox+0.45*w, oy, 40, 90
    glBegin(GL_TRIANGLES)
    glVertex2f(dx, dy); glVertex2f(dx+dw, dy); glVertex2f(dx, dy+dh)
    glVertex2f(dx+dw, dy); glVertex2f(dx+dw, dy+dh); glVertex2f(dx, dy+dh)
    glEnd()
    glColor3f(0.9, 0.95, 1.0)
    wx, wy, ws = ox+60, oy+90, 50
    glBegin(GL_LINES)
    glVertex2f(wx, wy); glVertex2f(wx+ws, wy)
    glVertex2f(wx, wy+ws); glVertex2f(wx+ws, wy+ws)
    glVertex2f(wx, wy); glVertex2f(wx, wy+ws)
    glVertex2f(wx+ws, wy); glVertex2f(wx+ws, wy+ws)
    glEnd()

def draw_rain():
    glColor3f(0.6, 0.7, 1.0)
    glBegin(GL_LINES)
    for r in rain:
        x = r['x'] + rain_bend * (WIN_H - r['y']) * 0.002
        y = r['y']
        glVertex2f(x, y)
        glVertex2f(x + rain_bend*2, y - r['len'])
    glEnd()

def update(dt):
    global skin_color, bg_color
    for r in rain:
        r['y'] -= r['s'] * dt * 60
        r['x'] += rain_bend * 0.01 * dt * 60
        if r['y'] < 0:
            r['y'] = WIN_H + random.uniform(0, WIN_H*0.5)
            r['x'] = random.uniform(0, WIN_W)
    for i in range(3):
        skin_color[i] += (skin_target[i]-skin_color[i]) * skin_step * dt * 60
        bg_color[i] += (bg_target[i]-bg_color[i]) * skin_step * dt * 60

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glColor3f(*bg_color)
    glBegin(GL_TRIANGLES)
    glVertex2f(0,0); glVertex2f(WIN_W,0); glVertex2f(0,WIN_H)
    glVertex2f(WIN_W,WIN_H); glVertex2f(WIN_W,0); glVertex2f(0,WIN_H)
    glEnd()
    draw_house()
    draw_rain()
    glutSwapBuffers()

last_t = time.time()
def idle():
    global last_t
    t = time.time(); dt = t-last_t; last_t = t
    update(dt)
    glutPostRedisplay()

def keyboard(key,x,y):
    global skin_target,bg_target
    k = key.decode() if isinstance(key,bytes) else key
    if k in ('d','D'):
        skin_target[:] = day_color[:]; bg_target[:] = bg_light[:]
    elif k in ('n','N'):
        skin_target[:] = night_color[:]; bg_target[:] = bg_dark[:]

def special(key,x,y):
    global rain_bend
    if key==GLUT_KEY_LEFT: rain_bend -= bend_step
    elif key==GLUT_KEY_RIGHT: rain_bend += bend_step

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WIN_W, WIN_H)
    glutCreateWindow(b"Task 1 - House in Rainfall")
    glClearColor(0,0,0,1)
    glOrtho(0, WIN_W, 0, WIN_H, -1, 1)
    init_rain()
    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special)
    glutMainLoop()

if __name__ == '__main__':
    main()
