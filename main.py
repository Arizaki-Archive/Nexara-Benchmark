import time
import hashlib
import os
from tkinter import Tk, Button, Label, Frame, messagebox

# Configuration intégrée
COMPRESSION_RATIO = 38.0  # Ratio de compression, exemple : 3.0 pour 1 Go → 3 Go après décompression
BASE_FILE_SIZE_GB = 24.0  # Taille du fichier compressé en Go, exemple : 1.0 Go
GAME_NAME = "City Bus Manager"  # Nom du jeu pour lequel le test est conçu

def cpu_benchmark():
    """
    Effectue un benchmark CPU simple en calculant des hachages SHA-256 sur des données de 10 Mo.
    Retourne le temps nécessaire pour effectuer l'opération.
    """
    start_time = time.time()
    data = b"x" * (1024 * 1024 * 10)  # 10 Mo de données
    for _ in range(100):  # Simulation de charge CPU
        hashlib.sha256(data).digest()
    end_time = time.time()
    
    # Temps pris pour l'opération (plus il est bas, plus le CPU est rapide)
    return end_time - start_time

def disk_benchmark():
    """
    Mesure la vitesse d'écriture et de lecture du disque en utilisant un fichier de test de 100 Mo.
    Retourne la vitesse d'écriture et de lecture en Mo/s.
    """
    test_file = 'test_speed.tmp'
    data = b'x' * (1024 * 1024 * 100)  # 100 Mo de données pour le test

    # Test d'écriture
    start_write = time.time()
    with open(test_file, 'wb') as f:
        f.write(data)
    end_write = time.time()
    
    # Test de lecture
    start_read = time.time()
    with open(test_file, 'rb') as f:
        f.read()
    end_read = time.time()

    # Supprimer le fichier temporaire
    os.remove(test_file)
    
    write_speed = 100 / (end_write - start_write)  # Mo/s
    read_speed = 100 / (end_read - start_read)    # Mo/s
    
    return write_speed, read_speed

def estimate_decompression_time(cpu_score, write_speed, read_speed, compression_ratio, base_file_size_gb):
    """
    Estime le temps nécessaire pour décompresser un fichier en fonction de la performance du CPU
    et des vitesses d'écriture/lecture du disque.
    
    - cpu_score : temps pris par le benchmark CPU (en secondes, plus petit est mieux)
    - write_speed : vitesse d'écriture du disque en Mo/s
    - read_speed : vitesse de lecture du disque en Mo/s
    - compression_ratio : ratio de compression (défini dans la configuration)
    - base_file_size_gb : taille du fichier compressé en Go (défini dans la configuration)
    
    Retourne une estimation en secondes.
    """
    # Facteurs pondérés pour CPU et disque (ajustables selon des tests réels)
    cpu_factor = 1.5
    disk_factor = 0.8
    
    # Conversion de Go en Mo pour les calculs
    base_file_size_mb = base_file_size_gb * 1024
    decompressed_size_mb = base_file_size_mb * compression_ratio

    # Calcul de l'estimation
    estimated_time = (cpu_factor * cpu_score) + (disk_factor * (decompressed_size_mb / write_speed + base_file_size_mb / read_speed))
    
    return estimated_time

def show_info():
    """
    Affiche une fenêtre d'information avec des détails sur le logiciel.
    """
    messagebox.showinfo(
        title="À propos de l'estimation",
        message=("Ce logiciel estime le temps nécessaire pour décompresser un repack basé sur les performances CPU "
                 "et disque de votre machine. Les résultats sont donnés à titre indicatif et peuvent varier en fonction "
                 "des performances réelles de votre processeur et du disque. Le logiciel est conçu spécifiquement pour "
                 f"{GAME_NAME}. Les temps calculés ne sont qu'une estimation et peuvent varier selon les conditions de "
                 "charge et la température du système.")
    )

def start_test():
    """
    Lance les benchmarks et affiche le temps estimé de décompression dans l'interface.
    """
    result_label.config(text="Benchmark en cours...")  # Message temporaire pendant les tests
    app.update_idletasks()  # Mise à jour de l'interface

    # Effectuer les benchmarks
    cpu_score = cpu_benchmark()
    write_speed, read_speed = disk_benchmark()

    # Calcul de l'estimation avec les paramètres configurés
    estimated_time = estimate_decompression_time(cpu_score, write_speed, read_speed, COMPRESSION_RATIO, BASE_FILE_SIZE_GB)
    
    # Afficher le résultat
    result_label.config(text=f"Temps estimé : {estimated_time:.2f} secondes")

# Interface utilisateur avec tkinter
app = Tk()
app.title(f"Estimation du Temps de Décompression - {GAME_NAME}")
app.iconbitmap("setup.exe")  # Définir l'icône ici

# Styles pour une meilleure présentation
app.configure(bg="#f0f0f0")  # Couleur de fond plus douce
main_font = ("Helvetica", 12)
bold_font = ("Helvetica", 12, "bold")

# En-tête avec le nom du jeu et description
header_frame = Frame(app, bg="#f0f0f0", pady=20)
header_frame.pack(fill="x")

# Titre principal
title_label = Label(header_frame, text=f"Nexara Benchmark pour {GAME_NAME}", font=("Helvetica", 16, "bold"), bg="#f0f0f0")
title_label.pack()

# Espace entre les éléments
Label(app, text="", bg="#f0f0f0").pack()

# Instructions et informations supplémentaires
description_label = Label(
    app, 
    text="Ce test utilise les performances de votre CPU et de votre disque pour estimer le temps nécessaire\n"
         "pour décompresser notre repack. Notez que les résultats peuvent varier selon l'utilisation\n"
         "actuelle de votre machine et d'autres facteurs environnementaux.",
    font=main_font,
    bg="#f0f0f0",
    justify="center"
)
description_label.pack(padx=20, pady=10)

# Espace entre les éléments
Label(app, text="", bg="#f0f0f0").pack()

# Bouton pour lancer le test
start_button = Button(app, text="Lancer le test", command=start_test, font=bold_font, bg="#4CAF50", fg="white", padx=10, pady=5)
start_button.pack(pady=10)

# Label pour afficher le résultat
result_label = Label(app, text="", font=bold_font, bg="#f0f0f0")
result_label.pack(pady=15)

# Bouton pour afficher les informations sur le test
info_button = Button(app, text="À propos", command=show_info, font=main_font, bg="#2196F3", fg="white", padx=10, pady=5)
info_button.pack(pady=5)

# Espace pour aérer la fin de la fenêtre
Label(app, text="", bg="#f0f0f0").pack()

# Lancer la fenêtre principale
app.mainloop()
