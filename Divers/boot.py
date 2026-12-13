from machine import Pin
from neopixel import Neopixel
from constantes import (
    PIN_BP1,
    PIN_BP2,
    PIN_BP3,
    PIN_BP4,
    PIN_BP5,
    PIN_BP6,
    PIN_BP7,
    PIN_BP8,
    PIN_ELECTRET,
    PIN_NEOPIXEL,
    PIN_SON_I2S_SCK,
    PIN_SON_I2S_SD,
    PIN_SON_I2S_WS,
)


# Mettre les sorties des NeoPixels et du son a un niveau bas au demarrage.
for broche in (PIN_NEOPIXEL, PIN_SON_I2S_SCK, PIN_SON_I2S_WS, PIN_SON_I2S_SD):
    Pin(broche, Pin.OUT, value=0)

# Envoyer du noir aux huit NeoPixels pour les eteindre.
ruban = Neopixel(8, 0, PIN_NEOPIXEL, "GRB")
ruban.clear()
ruban.show()

# Les boutons au repos valent 1 ; une pression les fait passer a 0.
for broche in (PIN_BP1, PIN_BP2, PIN_BP3, PIN_BP4, PIN_BP5, PIN_BP6, PIN_BP7, PIN_BP8):
    Pin(broche, Pin.IN, Pin.PULL_UP)

# L'electret est configure en entree.
Pin(PIN_ELECTRET, Pin.IN)