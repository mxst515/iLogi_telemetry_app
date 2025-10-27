import json
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog
import os

def load_and_plot(filename):
    """Wczytuje i rysuje dane telemetryczne z podanego pliku JSON."""
    
    # --- 1. Wczytanie danych z pliku JSON ---
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: No file found {filename}")
        return
    except json.JSONDecodeError:
        print(f"Error: File {filename} is not proper JSON.")
        return

    if not data:
        print("File is empty. Nothing to draw")
        return

    # --- 2. Przetwarzanie danych ---
    # "Rozpakowujemy" listę słowników na osobne listy dla każdej osi
    timestamps = [entry['timestamp'] for entry in data]
    gas_data = [entry['gas'] for entry in data]
    brake_data = [entry['brake'] for entry in data]
    clutch_data = [entry['clutch'] for entry in data]

    # Przekształcamy bezwzględne timestampy na czas względny (w sekundach)
    # Wykres będzie się zaczynał od 0.0 sekundy
    start_time = timestamps[0]
    relative_time = [t - start_time for t in timestamps]

    # --- 3. Tworzenie wykresu ---
    
    # Tworzymy figurę i zestaw osi
    # figsize=(12, 6) tworzy nieco szersze okno
    fig, ax = plt.subplots(figsize=(12, 6))

    # Rysujemy każdą serię danych jako linię
    ax.plot(relative_time, gas_data, label='gas (Gas)', color='green', linewidth=1.5)
    ax.plot(relative_time, brake_data, label='Brake (Brake)', color='red', linewidth=1.5)
    ax.plot(relative_time, clutch_data, label='Clutch (Clutch)', color='blue', linewidth=1.5)

    # --- 4. Upiększanie wykresu ---
    
    # Dodajemy tytuł, dynamicznie pobierając nazwę pliku
    # os.path.basename pobiera tylko nazwę pliku ze ścieżki
    file_basename = os.path.basename(filename)
    ax.set_title(f'Pedal telemetry\n(Plik: {file_basename})')
    
    # Etykiety osi
    ax.set_xlabel('Time (seconds from start)')
    ax.set_ylabel('Pedal input (%)')
    
    # Ustawiamy limity osi Y na 0-100% (z małym marginesem)
    ax.set_ylim(-5, 105)
    
    # Ustawiamy limit osi X od początku do końca
    ax.set_xlim(0, relative_time[-1])

    # Dodajemy legendę (na podstawie etykiet 'label' z funkcji plot)
    ax.legend()
    
    # Dodajemy siatkę dla łatwiejszego odczytu
    ax.grid(True, which='both', linestyle='--', linewidth=0.5)

    # Optymalizuje układ, aby etykiety się nie nakładały
    plt.tight_layout()
    
    # --- 5. Wyświetlenie okna z wykresem ---
    # Program zatrzyma się w tym miejscu, dopóki nie zamkniesz okna wykresu
    plt.show()

def main():
    """Główna funkcja uruchamiająca okno dialogowe wyboru pliku."""
    
    print("Choose the file telemetry_log_...json to analize.")
    
    # Inicjujemy Tkinter, aby otworzyć okno dialogowe
    root = tk.Tk()
    root.withdraw() # Ukrywamy główne, puste okno Tkinter

    # Otwieramy okno dialogowe "Otwórz plik"
    # initialdir='telemetry' sprawia, że domyślnie otworzy się folder 'telemetry'
    filename = filedialog.askopenfilename(
        title="Select the telemetry.json",
        filetypes=(("Pliki JSON", "*.json"), ("Wszystkie pliki", "*.*")),
        initialdir="telemetry" 
    )
    
    # Jeśli użytkownik wybrał plik (a nie kliknął "Anuluj")
    if filename:
        print(f"Reading file: {filename}")
        load_and_plot(filename)
    else:
        print("Cancelled. No file selected")

# Standardowy sposób uruchomienia funkcji main()
if __name__ == "__main__":
    main()