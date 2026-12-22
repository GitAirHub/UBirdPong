
import pygame
import random
import math
from pygame._sdl2 import controller as sdl_controller

pygame.init()
pygame.joystick.init()
sdl_controller.init()

# ---------------------------------
# FENSTER
# ---------------------------------

BREITE = 900
HOEHE = 650

fenster = pygame.display.set_mode((BREITE, HOEHE))
pygame.display.set_caption("UBird Pong")

uhr = pygame.time.Clock()

schrift = pygame.font.SysFont(None, 42)
kleine_schrift = pygame.font.SysFont(None, 28)
grosse_schrift = pygame.font.SysFont(None, 90)
banner_schrift = pygame.font.SysFont(None, 23)

# ---------------------------------
# BANNER
# ---------------------------------

BANNER_TEXTE = [
    "Erik schiesst den Vogel ab!",
    "Achtung, Tiefflieger!",
    "Hier kommt ein Vogel!",
    "Nicht den Kopf verlieren!",
    "Flieg nicht so tief!"
]

# ---------------------------------
# CONTROLLER
# ---------------------------------

gamepad = None
rumble_pad = None


def controller_verbinden():
    global gamepad, rumble_pad

    if gamepad is not None:
        return

    if pygame.joystick.get_count() > 0:
        gamepad = pygame.joystick.Joystick(0)
        gamepad.init()

        print("Controller verbunden:", gamepad.get_name())
        print("Anzahl Tasten:", gamepad.get_numbuttons())
        print("Anzahl Achsen:", gamepad.get_numaxes())

        rumble_pad = None

        try:
            if sdl_controller.is_controller(0):
                rumble_pad = sdl_controller.Controller.from_joystick(gamepad)
                print("Vibrationsfunktion bereit!")
            else:
                print("SDL erkennt den Controller nicht als GameController.")

        except Exception as fehler:
            print("Vibrationsverbindung fehlgeschlagen:", fehler)


controller_verbinden()


def controller_vibrieren():
    if rumble_pad is None:
        return

    try:
        erfolg = rumble_pad.rumble(0.8, 1.0, 180)

        if not erfolg:
            print("Vibration konnte nicht gestartet werden.")

    except Exception as fehler:
        print("Vibrationsfehler:", fehler)


def joystick_bereinigen(wert):
    if abs(wert) < 0.15:
        return 0
    return wert


# ---------------------------------
# SPIELWERTE
# ---------------------------------

balken_breite = 160
balken_hoehe = 18
balken_x = BREITE // 2 - balken_breite // 2
balken_y = 595

balken_speed = 0

ball_radius = 12
ball_x = BREITE // 2
ball_y = 400

ANFANGS_SPEED_X = 180
ANFANGS_SPEED_Y = 280

ball_speed_x = random.choice([-ANFANGS_SPEED_X, ANFANGS_SPEED_X])
ball_speed_y = -ANFANGS_SPEED_Y

BESCHLEUNIGUNG = 1.05

punkte = 0
bestpunkte = 0
game_over = False

voegel = []
geschosse = []

vogel_timer = 0
naechster_vogel = random.uniform(1.2, 2.2)

schuss_timer_links = 0
schuss_timer_rechts = 0
schuss_abstand = 0.22


# ---------------------------------
# BALL BESCHLEUNIGEN
# ---------------------------------

def ball_beschleunigen():
    global ball_speed_x, ball_speed_y

    ball_speed_x *= BESCHLEUNIGUNG
    ball_speed_y *= BESCHLEUNIGUNG

    print(
        "Ball wird schneller! Geschwindigkeit:",
        round(math.sqrt(ball_speed_x ** 2 + ball_speed_y ** 2))
    )


# ---------------------------------
# NEUES SPIEL
# ---------------------------------

def neues_spiel():
    global balken_x
    global ball_x, ball_y
    global ball_speed_x, ball_speed_y
    global punkte, game_over
    global voegel, geschosse
    global vogel_timer, naechster_vogel
    global schuss_timer_links, schuss_timer_rechts

    balken_x = BREITE // 2 - balken_breite // 2

    ball_x = BREITE // 2
    ball_y = 400

    ball_speed_x = random.choice([-ANFANGS_SPEED_X, ANFANGS_SPEED_X])
    ball_speed_y = -ANFANGS_SPEED_Y

    punkte = 0
    game_over = False

    voegel = []
    geschosse = []

    vogel_timer = 0
    naechster_vogel = random.uniform(1.2, 2.2)

    schuss_timer_links = 0
    schuss_timer_rechts = 0


# ---------------------------------
# VOGEL ERZEUGEN
# ---------------------------------

def vogel_erzeugen():
    seite = random.choice(["links", "rechts"])

    y = random.randint(60, 230)
    geschwindigkeit = random.randint(130, 230)

    if seite == "links":
        x = -50
        richtung = 1
    else:
        x = BREITE + 50
        richtung = -1

    # Etwa jeder dritte Vogel bekommt ein Banner
    hat_banner = random.random() < 0.33

    if hat_banner:
        banner_text = random.choice(BANNER_TEXTE)
    else:
        banner_text = ""

    voegel.append({
        "x": float(x),
        "y": float(y),
        "richtung": richtung,
        "geschwindigkeit": geschwindigkeit,
        "fallend": False,
        "fall_speed": 0,
        "hat_banner": hat_banner,
        "banner_text": banner_text
    })


# ---------------------------------
# BANNER ZEICHNEN
# ---------------------------------

def banner_zeichnen(vogel):
    if not vogel["hat_banner"]:
        return

    x = int(vogel["x"])
    y = int(vogel["y"])
    richtung = vogel["richtung"]

    banner_text = vogel["banner_text"]

    text_bild = banner_schrift.render(
        banner_text,
        True,
        (30, 30, 30)
    )

    banner_breite = text_bild.get_width() + 20
    banner_hoehe = 30

    # Das Banner hängt immer hinter dem Vogel
    if richtung == 1:
        banner_x = x - 35 - banner_breite
    else:
        banner_x = x + 35

    banner_y = y - 45

    # Bannerstoff
    pygame.draw.rect(
        fenster,
        (255, 245, 190),
        (banner_x, banner_y, banner_breite, banner_hoehe),
        border_radius=4
    )

    # Rand
    pygame.draw.rect(
        fenster,
        (180, 130, 40),
        (banner_x, banner_y, banner_breite, banner_hoehe),
        2,
        border_radius=4
    )

    # Text
    fenster.blit(
        text_bild,
        (banner_x + 10, banner_y + 6)
    )

    # Verbindung zwischen Vogel und Banner
    if richtung == 1:
        start = (x - 22, y - 5)
        ende = (banner_x + banner_breite, banner_y + banner_hoehe // 2)
    else:
        start = (x + 22, y - 5)
        ende = (banner_x, banner_y + banner_hoehe // 2)

    pygame.draw.line(
        fenster,
        (230, 220, 180),
        start,
        ende,
        2
    )


# ---------------------------------
# VOGEL ZEICHNEN
# ---------------------------------

def vogel_zeichnen(vogel):
    x = int(vogel["x"])
    y = int(vogel["y"])

    pygame.draw.ellipse(
        fenster,
        (255, 210, 40),
        (x - 20, y - 10, 40, 22)
    )

    pygame.draw.circle(
        fenster,
        (255, 230, 80),
        (x + vogel["richtung"] * 15, y - 5),
        10
    )

    pygame.draw.circle(
        fenster,
        (0, 0, 0),
        (x + vogel["richtung"] * 18, y - 8),
        2
    )

    schnabel_x = x + vogel["richtung"] * 27

    pygame.draw.polygon(
        fenster,
        (255, 100, 30),
        [
            (schnabel_x, y - 5),
            (schnabel_x + vogel["richtung"] * 12, y),
            (schnabel_x, y + 3)
        ]
    )

    pygame.draw.polygon(
        fenster,
        (220, 150, 20),
        [
            (x - 5, y - 5),
            (x - 18, y - 20),
            (x + 8, y - 8)
        ]
    )


# ---------------------------------
# GESCHOSS ERZEUGEN
# ---------------------------------

def schuss_erzeugen(seite):
    if seite == "links":
        x = balken_x + 20
    else:
        x = balken_x + balken_breite - 20

    y = balken_y

    geschosse.append({
        "x": float(x),
        "y": float(y),
        "speed": 650
    })


# ---------------------------------
# SPIELSCHLEIFE
# ---------------------------------

laeuft = True

while laeuft:

    dt = uhr.tick(60) / 1000
    dt = min(dt, 0.03)

    # ---------------------------------
    # EREIGNISSE
    # ---------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            laeuft = False

        if event.type == pygame.JOYDEVICEADDED:
            if gamepad is None:
                controller_verbinden()

        if event.type == pygame.JOYDEVICEREMOVED:
            if gamepad is not None:
                if event.instance_id == gamepad.get_instance_id():

                    if rumble_pad is not None:
                        try:
                            rumble_pad.quit()
                        except Exception:
                            pass

                        rumble_pad = None

                    gamepad.quit()
                    gamepad = None

                    print("Controller getrennt")

        if event.type == pygame.JOYBUTTONDOWN:
            print("Controller-Taste gedrückt:", event.button)

        if event.type == pygame.KEYDOWN:
            if game_over:
                neues_spiel()

    if game_over:
        fenster.fill((15, 20, 40))

        text = grosse_schrift.render(
            "GAME OVER",
            True,
            (255, 70, 70)
        )
        fenster.blit(
            text,
            (BREITE // 2 - text.get_width() // 2, 230)
        )

        text = schrift.render(
            "Punkte: " + str(punkte),
            True,
            (255, 255, 255)
        )
        fenster.blit(
            text,
            (BREITE // 2 - text.get_width() // 2, 330)
        )

        text = kleine_schrift.render(
            "Beliebige Taste zum Neustarten",
            True,
            (220, 220, 220)
        )
        fenster.blit(
            text,
            (BREITE // 2 - text.get_width() // 2, 400)
        )

        pygame.display.flip()
        continue

    # ---------------------------------
    # TASTATUR
    # ---------------------------------

    tasten = pygame.key.get_pressed()

    tastatur_speed = 0

    if tasten[pygame.K_LEFT]:
        tastatur_speed -= 500

    if tasten[pygame.K_RIGHT]:
        tastatur_speed += 500

    # ---------------------------------
    # CONTROLLER-STEUERUNG
    # ---------------------------------

    links_gedrueckt = False
    rechts_gedrueckt = False

    controller_speed = 0

    if gamepad is not None:

        if gamepad.get_numaxes() > 2:

            linker_stick = joystick_bereinigen(
                gamepad.get_axis(0)
            )

            rechter_stick = joystick_bereinigen(
                gamepad.get_axis(2)
            )

            joystick_summe = linker_stick + rechter_stick
            controller_speed = joystick_summe * 500

        anzahl_tasten = gamepad.get_numbuttons()

        linke_tasten = [4, 9]
        rechte_tasten = [5, 10]

        for taste in linke_tasten:
            if anzahl_tasten > taste:
                if gamepad.get_button(taste):
                    links_gedrueckt = True

        for taste in rechte_tasten:
            if anzahl_tasten > taste:
                if gamepad.get_button(taste):
                    rechts_gedrueckt = True

        if gamepad.get_numaxes() > 5:

            linker_trigger = gamepad.get_axis(4)
            rechter_trigger = gamepad.get_axis(5)

            if linker_trigger > 0.3:
                links_gedrueckt = True

            if rechter_trigger > 0.3:
                rechts_gedrueckt = True

        if gamepad.get_numaxes() > 1:
            linker_stick_vorne = gamepad.get_axis(1) < -0.6

            if linker_stick_vorne:
                links_gedrueckt = True

        if gamepad.get_numaxes() > 3:
            rechter_stick_vorne = gamepad.get_axis(3) < -0.6

            if rechter_stick_vorne:
                rechts_gedrueckt = True

    balken_speed = controller_speed + tastatur_speed
    balken_speed = max(-1000, min(1000, balken_speed))

    balken_x += balken_speed * dt

    balken_x = max(
        0,
        min(BREITE - balken_breite, balken_x)
    )

    # ---------------------------------
    # SCHIESSEN
    # ---------------------------------

    schuss_timer_links -= dt
    schuss_timer_rechts -= dt

    if links_gedrueckt and schuss_timer_links <= 0:
        schuss_erzeugen("links")
        schuss_timer_links = schuss_abstand

    if rechts_gedrueckt and schuss_timer_rechts <= 0:
        schuss_erzeugen("rechts")
        schuss_timer_rechts = schuss_abstand

    # ---------------------------------
    # BALL BEWEGEN
    # ---------------------------------

    ball_x += ball_speed_x * dt
    ball_y += ball_speed_y * dt

    if ball_x - ball_radius < 0:
        ball_x = ball_radius
        ball_speed_x = abs(ball_speed_x)

    if ball_x + ball_radius > BREITE:
        ball_x = BREITE - ball_radius
        ball_speed_x = -abs(ball_speed_x)

    if ball_y - ball_radius < 0:
        ball_y = ball_radius
        ball_speed_y = abs(ball_speed_y)

    # ---------------------------------
    # BALL TRIFFT BALKEN
    # ---------------------------------

    balken_rect = pygame.Rect(
        balken_x,
        balken_y,
        balken_breite,
        balken_hoehe
    )

    ball_rect = pygame.Rect(
        int(ball_x - ball_radius),
        int(ball_y - ball_radius),
        ball_radius * 2,
        ball_radius * 2
    )

    if ball_speed_y > 0 and ball_rect.colliderect(balken_rect):

        ball_y = balken_y - ball_radius

        abstand = (
            ball_x - (balken_x + balken_breite / 2)
        )

        ball_speed_x = abstand * 3 + balken_speed * 0.35
        ball_speed_y = -max(280, abs(ball_speed_y))

    if ball_y - ball_radius > HOEHE:
        game_over = True

    # ---------------------------------
    # VÖGEL ERZEUGEN
    # ---------------------------------

    vogel_timer += dt

    if vogel_timer >= naechster_vogel:
        vogel_erzeugen()
        vogel_timer = 0
        naechster_vogel = random.uniform(1.2, 2.2)

    # ---------------------------------
    # VÖGEL BEWEGEN
    # ---------------------------------

    for vogel in voegel:

        if vogel["fallend"]:

            vogel["fall_speed"] += 500 * dt
            vogel["y"] += vogel["fall_speed"] * dt

        else:

            vogel["x"] += (
                vogel["richtung"]
                * vogel["geschwindigkeit"]
                * dt
            )

    # ---------------------------------
    # GESCHOSSE BEWEGEN
    # ---------------------------------

    for geschoss in geschosse:
        geschoss["y"] -= geschoss["speed"] * dt

    geschosse = [
        g for g in geschosse
        if g["y"] > -30
    ]

    # ---------------------------------
    # GESCHOSSE TREFFEN VÖGEL
    # ---------------------------------

    for geschoss in geschosse:

        geschoss_rect = pygame.Rect(
            int(geschoss["x"] - 4),
            int(geschoss["y"] - 18),
            8,
            36
        )

        for vogel in voegel:

            if vogel["fallend"]:
                continue

            # WICHTIG:
            # Nur der Vogel wird geprüft.
            # Das Banner ist KEINE Trefferfläche.
            vogel_rect = pygame.Rect(
                int(vogel["x"] - 25),
                int(vogel["y"] - 20),
                55,
                40
            )

            if geschoss_rect.colliderect(vogel_rect):

                punkte += 10

                controller_vibrieren()
                ball_beschleunigen()

                vogel["fallend"] = True
                vogel["fall_speed"] = 0

                geschoss["y"] = -100

                break

    # ---------------------------------
    # BALL TRIFFT VÖGEL
    # ---------------------------------

    for vogel in voegel:

        if vogel["fallend"]:
            continue

        # Auch hier bleibt die Trefferfläche exakt gleich.
        vogel_rect = pygame.Rect(
            int(vogel["x"] - 25),
            int(vogel["y"] - 20),
            55,
            40
        )

        if ball_rect.colliderect(vogel_rect):

            punkte += 10

            controller_vibrieren()
            ball_beschleunigen()

            vogel["fallend"] = True
            vogel["fall_speed"] = 0

            ball_speed_y = -abs(ball_speed_y)

    # ---------------------------------
    # VÖGEL ENTFERNEN
    # ---------------------------------

    voegel = [
        v for v in voegel
        if v["y"] < HOEHE + 60
        and -100 < v["x"] < BREITE + 100
    ]

    # ---------------------------------
    # ZEICHNEN
    # ---------------------------------

    fenster.fill((15, 20, 40))

    for x in range(20, BREITE, 100):
        for y in range(30, HOEHE, 100):
            pygame.draw.circle(
                fenster,
                (55, 65, 90),
                (x, y),
                2
            )

    # Balken
    pygame.draw.rect(
        fenster,
        (50, 180, 255),
        balken_rect,
        border_radius=8
    )

    # Ball
    pygame.draw.circle(
        fenster,
        (255, 255, 255),
        (int(ball_x), int(ball_y)),
        ball_radius
    )

    pygame.draw.circle(
        fenster,
        (100, 180, 255),
        (int(ball_x), int(ball_y)),
        ball_radius + 5,
        2
    )

    # ---------------------------------
    # BANNER UND VÖGEL ZEICHNEN
    # ---------------------------------

    for vogel in voegel:

        # Banner zuerst zeichnen, damit es hinter dem Vogel liegt
        banner_zeichnen(vogel)

        # Vogel darüber zeichnen
        vogel_zeichnen(vogel)

    # ---------------------------------
    # GESCHOSSE ZEICHNEN
    # ---------------------------------

    for geschoss in geschosse:

        x = int(geschoss["x"])
        y = int(geschoss["y"])

        pygame.draw.line(
            fenster,
            (80, 150, 255),
            (x, y + 15),
            (x, y - 15),
            10
        )

        pygame.draw.line(
            fenster,
            (255, 255, 255),
            (x, y + 15),
            (x, y - 15),
            4
        )

        pygame.draw.circle(
            fenster,
            (255, 255, 255),
            (x, y - 15),
            5
        )

    # ---------------------------------
    # PUNKTE UND REKORD
    # ---------------------------------

    punkte_text = schrift.render(
        "Punkte: " + str(punkte),
        True,
        (255, 255, 255)
    )

    fenster.blit(punkte_text, (20, 20))

    best_text = kleine_schrift.render(
        "Rekord: " + str(max(bestpunkte, punkte)),
        True,
        (255, 220, 80)
    )

    fenster.blit(
        best_text,
        (BREITE - best_text.get_width() - 20, 25)
    )

    bestpunkte = max(bestpunkte, punkte)

    pygame.display.flip()


# ---------------------------------
# AUFRÄUMEN
# ---------------------------------

if rumble_pad is not None:
    try:
        rumble_pad.quit()
    except Exception:
        pass

pygame.quit()
