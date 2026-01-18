# Task 2 
import random
import time
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

WINDOW_WIDTH, WINDOW_HEIGHT = 1800, 900

dots = []
motion_speed = 0.1
is_paused = False
is_blinking = False
visible = True
last_blink_time = time.time()

def create_dot(x, y):
    direction_x = random.choice([-1, 1])
    direction_y = random.choice([-1, 1])
    color_r = random.random()
    color_g = random.random()
    color_b = random.random()
    return [x, y, direction_x, direction_y, color_r, color_g, color_b]

def spawn_dots(num):
    collection = []
    for _ in range(num):
        px = random.uniform(-WINDOW_WIDTH / 2, WINDOW_WIDTH / 2)
        py = random.uniform(-WINDOW_HEIGHT / 2, WINDOW_HEIGHT / 2)
        collection.append(create_dot(px, py))
    return collection

def render_dots():
    glPointSize(10)
    glBegin(GL_POINTS)
    for x, y, dx, dy, r, g, b in dots:
        if is_blinking and not visible:
            glColor3f(0, 0, 0)
        else:
            glColor3f(r, g, b)
        glVertex2f(x, y)
    glEnd()

def mouse_listener(button, state, x, y):
    global is_blinking
    if state != GLUT_DOWN:
        return
    if button == GLUT_RIGHT_BUTTON:
        pos_x = x - WINDOW_WIDTH / 2
        pos_y = WINDOW_HEIGHT / 2 - y
        dots.append(create_dot(pos_x, pos_y))
    elif button == GLUT_LEFT_BUTTON:
        is_blinking = not is_blinking
    glutPostRedisplay()

def keyboard_listener(key, x, y):
    global is_paused
    if key == b' ':
        is_paused = not is_paused
    glutPostRedisplay()

def special_key_listener(key, x, y):
    global motion_speed
    if key == GLUT_KEY_UP:
        motion_speed += 0.01
    elif key == GLUT_KEY_DOWN:
        motion_speed = max(0, motion_speed - 0.01)
    glutPostRedisplay()

def animate():
    global visible, last_blink_time
    if is_paused:
        glutPostRedisplay()
        return

    if is_blinking and time.time() - last_blink_time >= 0.5:
        visible = not visible
        last_blink_time = time.time()

    for dot in dots:
        dot[0] += dot[2] * motion_speed
        dot[1] += dot[3] * motion_speed

        if abs(dot[0]) >= WINDOW_WIDTH / 2:
            dot[2] *= -1
        if abs(dot[1]) >= WINDOW_HEIGHT / 2:
            dot[3] *= -1

    glutPostRedisplay()

def setup_view():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-WINDOW_WIDTH/2, WINDOW_WIDTH/2, -WINDOW_HEIGHT/2, WINDOW_HEIGHT/2, 0.0, 1.0)
    glMatrixMode(GL_MODELVIEW)

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_view()
    render_dots()
    glutSwapBuffers()

def main():
    global dots
    dots = spawn_dots(0)

    glutInit()
    glutInitDisplayMode(GLUT_RGBA)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"OpenGL Interactive Animation")

    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutMouseFunc(mouse_listener)

    glutMainLoop()

if __name__ == "__main__":
    main()
