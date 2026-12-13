from time import sleep
from machine import Pin
from wavplayer import WavPlayer


lecteur = WavPlayer(id=0, sck_pin=Pin(8), ws_pin=Pin(9), sd_pin=Pin(7), ibuf=40000, root="/")
fichier = "music-16k-16bits-mono.wav"

# Lecture normale du fichier WAV pendant 2 secondes.
lecteur.play(fichier)
sleep(2)

# Mettre le son en pause, puis reprendre la lecture.
if lecteur.isplaying():
    lecteur.pause()
    sleep(2)
    lecteur.resume()

# Attendre la fin de la lecture.
while lecteur.isplaying():
    sleep(0.1)

# Lire le fichier en boucle pendant quelques secondes, puis arreter.
lecteur.play(fichier, loop=True)
sleep(5)
lecteur.stop()

# Attendre la fin de l'arret.
while lecteur.isplaying():
    sleep(0.1)
