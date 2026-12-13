"""
Jeu Donkey Konga : pendant 20 secondes, reproduisez les actions indiquees
par les LEDs : appuyer sur le bouton gauche, le bouton droit, les deux boutons,
ou taper dans les mains. Chaque action reussie rapporte un point et un bip
confirme le resultat.
"""

import math
import random
import struct
import time
from machine import I2S, Pin, ADC
from neopixel import Neopixel


# Boutons gauche et droite branches entre les broches et GND.
bouton_gauche = Pin(15, Pin.IN, Pin.PULL_UP)
bouton_droite = Pin(16, Pin.IN, Pin.PULL_UP)

# Micro electret branche sur l'entree analogique 28.
micro = ADC(26)
SEUIL_CLAP = 52463
VITESSE = 1500  # Temps pour reproduire une action, en millisecondes.
DUREE_JEU = 20  # Duree de la partie, en secondes.
ATTENTE_MIN = 200  # Attente minimum avant la prochaine action, en millisecondes.
ATTENTE_MAX = 3000  # Attente maximum avant la prochaine action, en millisecondes.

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

# Deux LEDs NeoPixel branchees sur la broche 13.
leds = Neopixel(2, 1, 14, "GRB")
leds.brightness(15)
leds.clear()
leds.show()

rouge = (255, 0, 0)
jaune = (255, 255, 0)
eteint = (0, 0, 0)
score = 0
total = 0
debut_jeu = time.ticks_ms()

while time.ticks_diff(time.ticks_ms(), debut_jeu) < DUREE_JEU * 1000:
    # Choisir au hasard une action a reproduire.
    action = random.randint(0, 3)
    leds.clear()

    if action == 0:
        # LED gauche rouge : appuyer sur le bouton gauche.
        leds.set_pixel(0, rouge)
    elif action == 1:
        # LED droite rouge : appuyer sur le bouton droit.
        leds.set_pixel(1, rouge)
    elif action == 2:
        # Deux LEDs rouges : appuyer sur les deux boutons.
        leds.fill(rouge)
    else:
        # Deux LEDs jaunes : taper dans les mains.
        leds.fill(jaune)

    leds.show()
    total += 1
    debut = time.ticks_ms()
    reussi = False

    # Reproduire l'action avant la fin du temps imparti.
    while time.ticks_diff(time.ticks_ms(), debut) < VITESSE and time.ticks_diff(time.ticks_ms(), debut_jeu) < DUREE_JEU * 1000:
        if action == 0 and bouton_gauche.value() == 0:
            reussi = True
        elif action == 1 and bouton_droite.value() == 0:
            reussi = True
        elif action == 2 and bouton_gauche.value() == 0 and bouton_droite.value() == 0:
            reussi = True
        elif action == 3 and micro.read_u16() > SEUIL_CLAP:
            reussi = True

        if reussi:
            score += 1
            print("Score :", score)
            son.write(bip_victoire)
            break

        time.sleep_ms(10)

    # Jouer le bip d'echec si le joueur n'a pas reussi a temps.
    if not reussi and time.ticks_diff(time.ticks_ms(), debut_jeu) < DUREE_JEU * 1000:
        son.write(bip_echec)

    # Eteindre les LEDs et attendre un peu avant la prochaine action.
    leds.clear()
    leds.show()
    time.sleep_ms(random.randint(ATTENTE_MIN, ATTENTE_MAX))

leds.clear()
leds.show()
print("Fin du jeu ! Score final :", score, "/", total)
time.sleep_ms(DUREE_BIP)
son.deinit()
