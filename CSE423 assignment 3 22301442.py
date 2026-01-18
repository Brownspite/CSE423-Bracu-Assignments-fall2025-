from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

cam_pos = (0, 500, 500)
fov_Y = 120
tile_S = 100
grid_H_E = (12.7 * tile_S) / 2
cam_FP = False

p_X = 0
p_Y = 0
p_max_S = 35
p_Ang_D = 0
p_vX = 0
p_vY = 0
accel = 5
frict = 0.9

p_Life = 5
score = 0
b_Miss_C = 0
is_GM_O = False
gm_O_Cuz = ""

init_E_C = 5
e_Locs = []
e_Min_Sep = 100
e_S = 0.4
e_Scale = 1.0
s_Grw = True

projs = []
proj_S = 25.0
proj_Size = 10.0
proj_Max_D = 100000.0

cheat_M = False
auto_Cam = False
cheat_R_S = 5
cheat_B_R = True
aim_Tol_D = 2.0


def spec_Key_Lsnr(key, x, y):
    global cam_pos
    cX, cY, cZ = cam_pos
    
    if key == GLUT_KEY_UP:
        cZ += 10
    if key == GLUT_KEY_DOWN:
        cZ -= 10
    if key == GLUT_KEY_LEFT:
        cX -= 10
    if key == GLUT_KEY_RIGHT:
        cX += 10
        
    cam_pos = (cX, cY, cZ)


def Update_Enemy_Scale_Pulse():
    global e_Scale, s_Grw
    if is_GM_O:
        return
    
    if s_Grw:
        e_Scale += 0.01
        if e_Scale >= 1.5:
            s_Grw = False
    else:
        e_Scale -= 0.01
        if e_Scale <= 1.0:
            s_Grw = True


def Get_Random_Spawn_Point(min_Dist_Plr=150):
    grid_Bnd_Min = -grid_H_E + 50
    grid_Bnd_Max = -grid_H_E + 13 * tile_S - 50
    
    att_cnt = 0
    while att_cnt < 100:
        r_X = random.randint(int(grid_Bnd_Min), int(grid_Bnd_Max))
        r_Y = random.randint(int(grid_Bnd_Min), int(grid_Bnd_Max))
        
        if math.hypot(r_X - p_X, r_Y - p_Y) >= min_Dist_Plr:
            return [r_X, r_Y]
        
        att_cnt += 1
        
    return [grid_Bnd_Min, grid_Bnd_Min]


def Draw_Enemies():
    global e_Scale
    
    e_draw_idx = 0
    while e_draw_idx < len(e_Locs):
        e_X, e_Y = e_Locs[e_draw_idx]

        glPushMatrix()
        glTranslatef(e_X, e_Y, 0)
        glScalef(e_Scale, e_Scale, 1.0)
        glColor3f(1.0, 0.0, 0.0)
        glutSolidSphere(40, 20, 20)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(e_X, e_Y, 40)
        glScalef(e_Scale, e_Scale, 1.0)
        glColor3f(0.0, 0.0, 0.0)
        glutSolidSphere(24, 20, 20)
        glPopMatrix()
        
        e_draw_idx += 1


def Draw_Player():
    glPushMatrix()
    glTranslatef(p_X, p_Y, 0)

    if is_GM_O:
        glRotatef(90, 0, -1, 0)
    else:
        glRotatef(p_Ang_D, 0, 0, 1)

    glPushMatrix()
    glColor3f(0.2, 0.2, 0.9)
    glTranslatef(-10, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 8, 50, 20, 20)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.2, 0.2, 0.9)
    glTranslatef(10, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 8, 50, 20, 20)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(0.0, 0.5, 0.0)
    glTranslatef(0, 0, 75)
    glScalef(0.8, 0.4, 2.0)
    glutSolidCube(30)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(0.7, 0.7, 0.7)
    glTranslatef(0, 0, 90)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 10, 3, 80, 20, 20)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(1.0, 0.8, 0.6)
    glTranslatef(-20, 10, 100)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 8, 3, 40, 20, 20)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(1.0, 0.8, 0.6)
    glTranslatef(20, 10, 100)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 8, 3, 40, 20, 20)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(0.0, 0.0, 0.0)
    glTranslatef(0, 0, 120)
    glutSolidSphere(22, 20, 20)
    glPopMatrix()

    glPopMatrix()


def Update_Projectile_Collisions():
    global projs, e_Locs, score, b_Miss_C, cheat_B_R
    if is_GM_O:
        return

    new_Projs = []
    
    idx = 0
    while idx < len(projs):
        p = projs[idx]
        
        p["x"] += p["dx"]
        p["y"] += p["dy"]
        step_D = math.hypot(p["dx"], p["dy"])
        p["dist"] += step_D

        if not Is_In_Grid(p["x"], p["y"], pad=0) or p["dist"] > proj_Max_D:
            b_Miss_C += 1
            cheat_B_R = True
            if b_Miss_C >= 10:
                Set_Game_Over("miss")
            idx += 1
            continue

        hit_I = -1
        enemy_idx = 0
        while enemy_idx < len(e_Locs):
            e_X, e_Y = e_Locs[enemy_idx]
            if math.hypot(p["x"] - e_X, p["y"] - e_Y) <= 45: 
                hit_I = enemy_idx
                break
            enemy_idx += 1

        if hit_I != -1:
            score += 1
            e_Locs[hit_I] = Get_Random_Spawn_Point(min_Dist_Plr=150)
            cheat_B_R = True
            idx += 1
            continue

        new_Projs.append(p)
        idx += 1

    projs = new_Projs


def Draw_Projectiles():
    
    proj_draw_idx = 0
    while proj_draw_idx < len(projs):
        p = projs[proj_draw_idx]
        glPushMatrix()
        glTranslatef(p["x"], p["y"], 95)
        glColor3f(1.0, 0.0, 0.0)
        glutSolidCube(proj_Size)
        glPopMatrix()
        proj_draw_idx += 1


def Draw_Grid_And_Walls():
    total_S = 13 * tile_S
    wall_H = 100

    i = 0
    while i < 13:
        j = 0
        while j < 13:
            if (i + j) % 2 == 0:
                glColor3f(1.0, 1.0, 1.0)
            else:
                glColor3f(0.6, 0.4, 0.8)
            x = j * tile_S - grid_H_E
            y = i * tile_S - grid_H_E
            glBegin(GL_QUADS)
            glVertex3f(x, y, 0.0)
            glVertex3f(x + tile_S, y, 0.0)
            glVertex3f(x + tile_S, y + tile_S, 0.0)
            glVertex3f(x, y + tile_S, 0.0)
            glEnd()
            j += 1
        i += 1

    L = -grid_H_E
    R = -grid_H_E + total_S
    B = -grid_H_E
    T = -grid_H_E + total_S

    glColor3f(0.3, 1.0, 1.0)
    glBegin(GL_QUADS)
    glVertex3f(L, B, 0.0)
    glVertex3f(R, B, 0.0)
    glVertex3f(R, B, wall_H)
    glVertex3f(L, B, wall_H)
    glEnd()

    glColor3f(0.0, 0.0, 1.0)
    glBegin(GL_QUADS)
    glVertex3f(R, B, 0.0)
    glVertex3f(R, T, 0.0)
    glVertex3f(R, T, wall_H)
    glVertex3f(R, B, wall_H)
    glEnd()
    
    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_QUADS)
    glVertex3f(R, T, 0.0)
    glVertex3f(L, T, 0.0)
    glVertex3f(L, T, wall_H)
    glVertex3f(R, T, wall_H)
    glEnd()
    
    glColor3f(0.0, 1.0, 0.0)
    glBegin(GL_QUADS)
    glVertex3f(L, T, 0.0)
    glVertex3f(L, B, 0.0)
    glVertex3f(L, B, wall_H)
    glVertex3f(L, T, wall_H)
    glEnd()


def Draw_Text_Overlay(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    
    char_idx = 0
    while char_idx < len(text):
        glutBitmapCharacter(font, ord(text[char_idx]))
        char_idx += 1
        
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def Move_Enemies():
    global e_Locs, p_Life, is_GM_O, gm_O_Cuz
    if is_GM_O:
        return

    grid_Min = -grid_H_E
    grid_Max = -grid_H_E + 13 * tile_S

    e_loop_idx = 0
    while e_loop_idx < len(e_Locs):
        e_X, e_Y = e_Locs[e_loop_idx]

        dX_P = p_X - e_X
        dY_P = p_Y - e_Y
        dist_P = math.hypot(dX_P, dY_P)
        
        if dist_P > e_Min_Sep:
            e_X += (dX_P / dist_P) * e_S
            e_Y += (dY_P / dist_P) * e_S

        for j in range(len(e_Locs)):
            if e_loop_idx == j:
                continue
            
            o_X, o_Y = e_Locs[j]
            dX_O = e_X - o_X
            dY_O = e_Y - o_Y
            dist_O = math.hypot(dX_O, dY_O)
            
            if dist_O < e_Min_Sep and dist_O != 0:
                push = (e_Min_Sep - dist_O) / 2.0
                e_X += (dX_O / dist_O) * push
                e_Y += (dY_O / dist_O) * push

        e_X = max(grid_Min + 30, min(e_X, grid_Max))
        e_Y = max(grid_Min + 30, min(e_Y, grid_Max))

        if not is_GM_O and math.hypot(e_X - p_X, e_Y - p_Y) < 100:
            p_Life = max(0, p_Life - 1)
            e_Locs[e_loop_idx] = Get_Random_Spawn_Point(min_Dist_Plr=150)
            if p_Life <= 0:
                Set_Game_Over("life")
            e_loop_idx += 1
            continue

        e_Locs[e_loop_idx] = [e_X, e_Y]
        e_loop_idx += 1


def Cheat_Behavior():
    global p_Ang_D, cheat_B_R

    if not e_Locs:
        return

    p_Ang_D += 5
    p_Ang_D %= 360

    if not cheat_B_R:
        return

    t_E = None
    min_D = float('inf')
    
    i = 0
    while i < len(e_Locs):
        e = e_Locs[i]
        
        dX = e[0] - p_X
        dY = e[1] - p_Y
        dist = math.hypot(dX, dY)

        ang_E = math.degrees(math.atan2(-dX, dY)) % 360
        diff = abs(p_Ang_D - ang_E)
        
        if diff > 180:
            diff = 360 - diff

        if diff < 5 and dist < min_D:
            min_D = dist
            t_E = e
        
        i += 1

    if t_E:
        Fire_Projectile()
        cheat_B_R = False


def Fire_Projectile():
    global p_Ang_D
    if is_GM_O:
        return
    
    rad = math.radians(p_Ang_D)
    dir_X = math.sin(-rad)
    dir_Y = math.cos(rad)

    muz_Off = 60
    b_X = p_X + dir_X * muz_Off
    b_Y = p_Y + dir_Y * muz_Off
    
    if not Is_In_Grid(b_X, b_Y, pad=20):
        b_X, b_Y = p_X, p_Y

    projs.append({
        "x": b_X,
        "y": b_Y,
        "dx": dir_X * proj_S,
        "dy": dir_Y * proj_S,
        "dist": 0.0
    })


def Initialize_Enemies():
    global e_Locs
    e_Locs = []
    
    grid_B_Min = -int(grid_H_E) + 50
    grid_B_Max = int(grid_H_E) - 50
    
    e_cnt_init = 0
    while e_cnt_init < init_E_C:
        e_X = random.randint(grid_B_Min, grid_B_Max)
        e_Y = random.randint(grid_B_Min, grid_B_Max)
        e_Locs.append([e_X, e_Y])
        e_cnt_init += 1

Initialize_Enemies()


def Setup_Camera_View():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fov_Y, 1.25, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    x, y, z = cam_pos

    if cam_FP:
        rad = math.radians(p_Ang_D)
        cX = p_X
        cY = p_Y
        cZ = 175 
        lX = p_X + math.sin(-rad) * 100
        lY = p_Y + math.cos(rad) * 100
        lZ = cZ
        gluLookAt(cX, cY, cZ, lX, lY, lZ, 0, 0, 1)

    elif cheat_M and auto_Cam:
        cX, cY, cZ = 40, 20, 160
        lX, lY, lZ = -20, -20, 150
        gluLookAt(cX, cY, cZ, lX, lY, lZ, 0, 0, 1)

    else: 
        gluLookAt(x, y, z, 0, 0, 0, 0, 0, 1)


def show_Scr():
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    Setup_Camera_View()
    Draw_Grid_And_Walls()

    if not is_GM_O:
        Draw_Text_Overlay(15, 770, f"Life: {p_Life}")
        Draw_Text_Overlay(15, 740, f"Score: {score}")
        Draw_Text_Overlay(15, 710, f"Misses: {b_Miss_C} / 10")
    else:
        Draw_Text_Overlay(15, 770, "GAME OVER")
        reason = "Out of lives!" if gm_O_Cuz == "life" else "Missed 10 bullets!"
        Draw_Text_Overlay(15, 740, reason)
        Draw_Text_Overlay(15, 710, "Press 'R' to Restart")

    Draw_Enemies()
    Draw_Player()
    Draw_Projectiles()

    glutSwapBuffers()


def Set_Game_Over(reason):
    global is_GM_O, gm_O_Cuz
    is_GM_O = True
    gm_O_Cuz = reason


def Is_In_Grid(x, y, pad=0.0):
    grid_Min = -grid_H_E + pad
    grid_Max = -grid_H_E + 13 * tile_S - pad
    return (grid_Min <= x <= grid_Max) and (grid_Min <= y <= grid_Max)


def key_Lsnr(key, x, y):
    global p_vX, p_vY, p_Ang_D
    global cheat_M, auto_Cam

    if is_GM_O:
        if key in (b'R', b'r'):
            Reset_Game()
        return

    rad = math.radians(p_Ang_D)

    if key == b'w':
        p_vX += math.sin(-rad) * accel
        p_vY += math.cos(rad) * accel
    elif key == b's':
        p_vX -= math.sin(-rad) * accel
        p_vY -= math.cos(rad) * accel
    elif key == b'd':
        p_Ang_D -= 15
    elif key == b'a':
        p_Ang_D += 15
    elif key in (b'R', b'r'):
        Reset_Game()
    elif key in (b'C', b'c'):
        cheat_M = not cheat_M
    elif key in (b'V', b'v'):
        auto_Cam = not auto_Cam


def mouse_Lsnr(button, state, x, y):
    global cam_FP
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        Fire_Projectile()
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        cam_FP = not cam_FP


def Reset_Game():
    global p_X, p_Y, p_vX, p_vY, p_Ang_D
    global p_Life, score, b_Miss_C, projs
    global is_GM_O, gm_O_Cuz, cheat_B_R
    global e_Scale, s_Grw
    global cam_FP, cam_pos
    global cheat_M, auto_Cam

    p_X = 0
    p_Y = 0
    p_vX = 0
    p_vY = 0
    p_Ang_D = 0

    p_Life = 5
    score = 0
    b_Miss_C = 0
    projs = []

    is_GM_O = False
    gm_O_Cuz = ""

    e_Scale = 1.0
    s_Grw = True
    Initialize_Enemies()

    cam_FP = False
    cam_pos = (0, 500, 500)

    cheat_M = False
    auto_Cam = False
    cheat_B_R = True


def idle():
    global p_X, p_Y, p_vX, p_vY

    if not is_GM_O:
        p_X += p_vX
        p_Y += p_vY
        p_vX *= frict
        p_vY *= frict

        if cheat_M:
            Cheat_Behavior()
    else:
        p_vX = 0
        p_vY = 0

    grid_Min = -grid_H_E
    grid_Max = -grid_H_E + 13 * tile_S

    if p_X < grid_Min + 20:
        p_X = grid_Min + 20
        p_vX = 0
    elif p_X > grid_Max - 10:
        p_X = grid_Max - 10
        p_vX = 0

    if p_Y < grid_Min + 20:
        p_Y = grid_Min + 20
        p_vY = 0
    elif p_Y > grid_Max - 10:
        p_Y = grid_Max - 10
        p_vY = 0

    Move_Enemies()
    Update_Enemy_Scale_Pulse()
    Update_Projectile_Collisions()
    glutPostRedisplay()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy 3D (Short Vars)")
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glutDisplayFunc(show_Scr)
    glutKeyboardFunc(key_Lsnr)
    glutSpecialFunc(spec_Key_Lsnr)
    glutMouseFunc(mouse_Lsnr)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()