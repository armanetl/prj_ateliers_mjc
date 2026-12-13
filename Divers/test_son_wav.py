from time import sleep
from machine import Pin
from wavplayer import WavPlayer

#https://pixabay.com/fr/music/search/genre/jeux%20vid%C3%A9o/
'''
1. Ouvrez votre fichier audio dans Audacity.
2. Allez dans Fichier > Exporter l'audio... (ou appuyez sur Ctrl + Shift + E).
3. Si une petite fenêtre s'ouvre, cliquez sur Exporter vers l'ordinateur.
4. Dans la grande fenêtre de configuration qui apparaît, réglez les options suivantes :
	• Nom du fichier et dossier : Choisissez où enregistrer votre son.
	• Format : Sélectionnez WAV (Microsoft).
	• Canaux : Cochez Mono.
	• Fréquence d'échantillonnage : Sélectionnez 16000 Hz dans la liste déroulante.
	• Encodage : Choisissez Signed 16-bit PCM.
5. Cliquez sur le bouton Exporter en bas à droite.
'''

lecteur = WavPlayer(id=0, sck_pin=Pin(8), ws_pin=Pin(9), sd_pin=Pin(7), ibuf=40000, root="/")
lecteur.set_volume(5)
fichier = "music-16k-16bits-mono.wav"
#fichier = "moodmode-retro-game-arcade-236133_pico_small.wav"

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
