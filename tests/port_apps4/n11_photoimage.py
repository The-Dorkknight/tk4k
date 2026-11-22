import tkinter as tk
# a 2x2 GIF, base64, the way old tkinter apps embed icons
ICON = "R0lGODlhAgACAPAAAP8AAAAAACH5BAAAAAAALAAAAAACAAIAAAIChF8AOw=="
root = tk.Tk()
img = tk.PhotoImage(data=ICON).zoom(16)
tk.Label(root, image=img, text="Icon", compound="left").pack(padx=10, pady=10)
tk.Button(root, image=img, command=lambda: print("clicked")).pack()
c = tk.Canvas(root, width=120, height=60)
c.pack()
c.create_image(60, 30, image=img)
root.mainloop()
