import base64
import tkinter as tk

GIF = base64.b64decode("R0lGODlhBAAEAIAAAP8AAP///yH5BAAAAAAALAAAAAAEAAQAAAIFhI+pyxQAOw==")
root = tk.Tk()
img = tk.PhotoImage(data=GIF)
big = img.zoom(8)
small = big.subsample(2)
tk.Label(root, image=img, text="tiny", compound="left").pack()
lb = tk.Label(root, image=big, text="zoomed 8x", compound="top")
lb.pack()
lb.image = big
lb2 = tk.Label(root, image=small, text="then halved", compound="bottom")
lb2.pack()
out = tk.Label(root, text="")
out.pack()
tk.Button(root, text="Sizes", command=lambda: out.config(text="%dx%d %dx%d" % (img.width(), img.height(), big.width(), small.width()))).pack()
tk.Button(root, text="Swap image", command=lambda: lb.config(image=small)).pack()
tk.Button(root, text="Image on button", image=img, compound="left").pack()
root.mainloop()
