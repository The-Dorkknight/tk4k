# Typical "show a picture" app with PIL.ImageTk
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk

root = tk.Tk()
root.title("Viewer")
im = Image.new("RGB", (320, 200), "navy")
ImageDraw.Draw(im).ellipse((40, 40, 160, 160), fill="gold")
photo = ImageTk.PhotoImage(im)
tk.Label(root, image=photo).pack()
c = tk.Canvas(root, width=320, height=200)
c.pack()
c.create_image(0, 0, anchor="nw", image=photo)
root.mainloop()
