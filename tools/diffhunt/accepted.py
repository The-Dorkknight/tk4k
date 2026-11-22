"""Differences that are by design (or cannot be compared), so the hunt does not re-report them.
Each entry: (method, reason). Applies to every widget class unless the key is 'Class.method'."""
ACCEPTED = {
    "winfo_ismapped": "TK 4K widgets are mapped as soon as created; real Tk waits for the first draw",
    "winfo_viewable": "same as winfo_ismapped",
    "bindtags": "widget path names differ by design",
    "after": "timer ids are not comparable",
    "bind": "bind ids are not comparable",
    "tag_bind": "bind ids are not comparable",
    "keys": "TK 4K widgets have their own option set",
    "nametowidget": "path names differ by design",
    "winfo_toplevel": "path names differ by design",
    "winfo_manager": "TK 4K has one layout model; real Tk reports '' until packed",
    "pack_info": "real Tk raises for an unpacked widget; layout info is not modelled",
    "grid_size": "layout info is not modelled",
    "postscript": "no PostScript output",
    "dlineinfo": "text metrics differ (own font rendering)", "bbox": "pixel geometry differs by design",
    "yview": "scroll fractions depend on rendered size", "xview": "scroll fractions depend on rendered size",
    "yview_moveto": "scroll fractions depend on rendered size", "xview_moveto": "scroll fractions depend on rendered size",
    "scan_mark": "scroll fractions depend on rendered size",
    "winfo_class": "class names differ (TCombobox/Combobox)",
}
ACCEPTED.update({
    "config": "an option TK 4K does not have is ignored, not an error (cosmetic options are the theme's job)",
    "configure": "same as config", "cget": "colour defaults differ: TK 4K reports Tk's classic grey, not each widget's own default",
    "heading": "ttk option-dict return shape is not modelled", "tag_configure": "option-dict return shape is not modelled",
    "itemconfig": "option-dict return shape is not modelled", "item": "TK 4K item() omits tkinter's image key",
})
ACCEPTED.update({
    "winfo_width": "layout sizes differ by design", "winfo_height": "layout sizes differ by design",
    "winfo_reqwidth": "layout sizes differ by design", "winfo_reqheight": "layout sizes differ by design",
    "state": "ttk-only method; the oracle widget is the classic tk one", "hide": "ttk-only", "validate": "ttk-only",
    "attributes": "toplevel-only", "grid_columnconfigure": "layout info is not modelled", "grid_rowconfigure": "layout info is not modelled",
    "yview_scroll": "scroll fractions depend on rendered size", "xview_scroll": "scroll fractions depend on rendered size",
    "winfo_reqsize": "layout sizes differ by design",
})
