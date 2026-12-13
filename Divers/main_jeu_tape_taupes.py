"""
Jeu Tape-taupe : pendant 20 secondes, une taupe s'allume au hasard sur une
des huit LEDs. Appuyez sur le bouton correspondant avant qu'elle disparaisse
pour marquer un point. Un bip indique si la reponse est bonne ou trop tardive.
"""

import math
import random
import struct
import time
from machine import I2S, Pin
from neopixel import Neopixel


# Boutons branches entre les broches et GND.
boutons = [
    Pin(15, Pin.IN, Pin.PULL_UP),
    Pin(16, Pin.IN, Pin.PULL_UP),
    Pin(17, Pin.IN, Pin.PULL_UP),
    Pin(18, Pin.IN, Pin.PULL_UP),
    Pin(19, Pin.IN, Pin.PULL_UP),
    Pin(20, Pin.IN, Pin.PULL_UP),
    Pin(21, Pin.IN, Pin.PULL_UP),
    Pin(22, Pin.IN, Pin.PULL_UP),
]

# Ruban de huit LEDs NeoPixel branche sur la broche 14.
leds = Neopixel(8, 0, 14, "GRB")
leds.brightness(15)
leds.clear()
leds.show()

# Preparer les deux bips avant le jeu pour ne pas les calculer pendant la partie.
FREQUENCE_ECHANTILLONNAGE = 22050
DUREE_BIP = 100


def creer_bip(frequence):
    nombre_echantillons = FREQUENCE_ECHANTILLONNAGE * DUREE_BIP // 1000
    son_a_jouer = bytearray(nombre_echantillons * 2)
    angle = 0
    pas_angle = 2 * math.pi * frequence / FREQUENCE_ECHANTILLONNAGE

    for numero in range(nombre_echantillons):
        valeur = int(8000 * math.sin(angle))
        struct.pack_into("<h", son_a_jouer, numero * 2, valeur)
        angle += pas_angle

    return son_a_jouer


bip_victoire = creer_bip(880)
bip_echec = creer_bip(220)

# Module I2S branche comme dans test_son.py.
son = I2S(0, sck=Pin(8), ws=Pin(9), sd=Pin(7), mode=I2S.TX, bits=16, format=I2S.MONO, rate=FREQUENCE_ECHANTILLONNAGE, ibuf=4000)

score = 0
total = 0
taupe = (255, 0, 0)
eteint = (0, 0, 0)
VITESSE = 1000
DUREE_JEU = 20  # Duree de la partie, en secondes.
ATTENTE_MIN = 200  # Attente minimum avant la prochaine action, en millisecondes.
ATTENTE_MAX = 3000  # Attente maximum avant la prochaine action, en millisecondes.
debut_jeu = time.ticks_ms()

while time.ticks_diff(time.ticks_ms(), debut_jeu) < DUREE_JEU * 1000:
    # Une taupe apparait au hasard sur une des huit LEDs.
    numero_led = random.randint(0, 7)
    total += 1
    leds.set_pixel(numero_led, taupe)
    leds.show()
    debut = time.ticks_ms()
    reussi = False

    # Appuyer sur le bouton correspondant avant la fin du temps imparti.
    while time.ticks_diff(time.ticks_ms(), debut) < VITESSE and time.ticks_diff(time.ticks_ms(), debut_jeu) < DUREE_JEU * 1000:
        if boutons[numero_led].value() == 0:
            reussi = True
            score += 1
            print("Score :", score)
            son.write(bip_victoire)

            # Attendre que le bouton soit relache.
            while boutons[numero_led].value() == 0:
                time.sleep_ms(10)
            break
        time.sleep_ms(10)

    # Jouer le bip d'echec seulement si le temps de jeu n'est pas termine.
    if not reussi and time.ticks_diff(time.ticks_ms(), debut_jeu) < DUREE_JEU * 1000:
        son.write(bip_echec)

    # Eteindre la taupe avant le tour suivant.
    leds.set_pixel(numero_led, eteint)
    leds.show()
    time.sleep_ms(random.randint(ATTENTE_MIN, ATTENTE_MAX))

leds.clear()
leds.show()
print("Fin du jeu ! Score final :", score, "/", total)
son.deinit()
