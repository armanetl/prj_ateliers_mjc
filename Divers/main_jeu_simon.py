"""
Jeu Simon : observez la sequence de LEDs, puis reproduisez-la avec les boutons.
La sequence s'allonge a chaque manche. Une erreur ou une reponse trop lente
termine la partie. Un bip indique si chaque bouton choisi est correct.
"""

import math
import random
import struct
import time
from machine import I2S, Pin
from neopixel import Neopixel


# Nombre de boutons utilises (de 1 a 8).
NOMBRE_BOUTONS = 4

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

if NOMBRE_BOUTONS < 1 or NOMBRE_BOUTONS > len(boutons):
    raise ValueError("NOMBRE_BOUTONS doit etre entre 1 et 8")

# Ruban de huit LEDs NeoPixel branche sur la broche 14.
leds = Neopixel(8, 1, 14, "GRB")
leds.brightness(15)
leds.clear()
leds.show()

# Preparer les bips avant le jeu.
FREQUENCE_ECHANTILLONNAGE = 22050


def creer_bip(frequence, duree, volume):
    nombre_echantillons = FREQUENCE_ECHANTILLONNAGE * duree // 1000
    son_a_jouer = bytearray(nombre_echantillons * 2)
    angle = 0
    pas_angle = 2 * math.pi * frequence / FREQUENCE_ECHANTILLONNAGE

    for numero in range(nombre_echantillons):
        valeur = int(volume * math.sin(angle))
        struct.pack_into("<h", son_a_jouer, numero * 2, valeur)
        angle += pas_angle

    return son_a_jouer


bip_victoire = creer_bip(880, 100, 8000)
bip_echec = creer_bip(220, 200, 8000)

# Module I2S branche comme dans test_son.py.
son = I2S(0, sck=Pin(8), ws=Pin(9), sd=Pin(7), mode=I2S.TX, bits=16, format=I2S.MONO, rate=FREQUENCE_ECHANTILLONNAGE, ibuf=4000)

couleur = (255, 0, 0)
eteint = (0, 0, 0)
VITESSE = 3000  # Temps maximum pour appuyer sur chaque bouton, en millisecondes.
sequence = []
score = 0

while True:
    # Ajouter une LED aleatoire a la sequence.
    sequence.append(random.randint(0, NOMBRE_BOUTONS - 1))
    print("Manche :", len(sequence))

    # Montrer la sequence au joueur.
    for numero_led in sequence:
        leds.set_pixel(numero_led, couleur)
        leds.show()
        time.sleep_ms(500)
        leds.set_pixel(numero_led, eteint)
        leds.show()
        time.sleep_ms(250)

    # Verifier que le joueur reproduit toute la sequence.
    manche_reussie = True
    for numero_attendu in sequence:
        debut = time.ticks_ms()
        numero_appuye = -1

        while time.ticks_diff(time.ticks_ms(), debut) < VITESSE:
            for numero_bouton in range(NOMBRE_BOUTONS):
                if boutons[numero_bouton].value() == 0:
                    numero_appuye = numero_bouton
                    break
            if numero_appuye >= 0:
                break
            time.sleep_ms(10)

        if numero_appuye != numero_attendu:
            manche_reussie = False
            break

        leds.set_pixel(numero_appuye, couleur)
        leds.show()
        son.write(bip_victoire)
        while boutons[numero_appuye].value() == 0:
            time.sleep_ms(10)
        leds.set_pixel(numero_appuye, eteint)
        leds.show()

    if not manche_reussie:
        son.write(bip_echec)
        break

    score = len(sequence)
    time.sleep_ms(500)

leds.clear()
leds.show()
print("Fin du jeu ! Score final :", score)
son.deinit()
