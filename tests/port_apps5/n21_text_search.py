import tkinter as tk

root = tk.Tk()
root.title("Text search and marks")
txt = tk.Text(root, width=50, height=10, wrap="word")
txt.pack(fill="both", expand=True)
txt.insert("1.0", "the cat sat on the mat\nthe dog ate the bone\nthe end of the story")
txt.tag_configure("hit", background="yellow")
txt.mark_set("anchor", "1.0")
status = tk.Label(root, text="")
status.pack()

def find():
    txt.tag_remove("hit", "1.0", "end")
    start = "1.0"
    n = 0
    while True:
        pos = txt.search("the", start, stopindex="end", nocase=True)
        if not pos:
            break
        end = "%s+%dc" % (pos, 3)
        txt.tag_add("hit", pos, end)
        start = end
        n += 1
    status.config(text="%d hits" % n)
    txt.see("end")

def jump():
    txt.mark_set("insert", "2.0 linestart")
    txt.see("insert")
    status.config(text="insert at " + txt.index("insert"))

tk.Button(root, text="Find all", command=find).pack(side="left")
tk.Button(root, text="Jump line 2", command=jump).pack(side="left")
root.mainloop()
