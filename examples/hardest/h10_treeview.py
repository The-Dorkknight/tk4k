"""Hand port 10/10: ttk.Treeview + Scrollbar + Style -> ui.Tree (scrolls by itself; theme via set_theme)."""
import tk4k as ui

with ui.Window("Treeview", size=(420, 340), theme="light") as win:
    tree = ui.Tree(("size", "kind"), show="tree headings", height=220)
    info = ui.Label("select a row")
tree.heading("#0", text="Name")
tree.heading("size", text="Size")
tree.heading("kind", text="Kind")
docs = tree.insert("", "end", text="Documents", values=("", "folder"))
tree.insert(docs, "end", text="report.txt", values=("12 KB", "text"))
tree.insert(docs, "end", text="plan.md", values=("3 KB", "markdown"))
tree.insert("", "end", text="photo.png", values=("1.2 MB", "image"))
tree.bind("<<TreeviewSelect>>", lambda e: info.__setattr__("text", "selected: " + tree.item(tree.selection()[0], "text")))
if __name__ == "__main__":
    win.run()
