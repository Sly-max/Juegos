import tkinter as tk
from hanoi import HanoiGame

if __name__ == "__main__":
    root = tk.Tk()
    app = HanoiGame(root)
    root.mainloop()
