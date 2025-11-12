import tkinter as tk
from pharmacy_gui import PharmacyApp

def main():
    root = tk.Tk()
    app = PharmacyApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()