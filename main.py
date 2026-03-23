import tkinter as tk
from ui import TimezoneViewerApp


def main():
    root = tk.Tk()
    TimezoneViewerApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
