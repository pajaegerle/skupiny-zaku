import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from pathlib import Path


APP_TITLE = "Rozddělování žáků do skupin"


def select_file(entry_var):
    path = filedialog.askopenfilename(title="Vyberte .xlsx soubor", filetypes=[("Excel files","*.xlsx")])
    if path:
        entry_var.set(path)


def run_distribution(file_path, mode, value, output_widget):
    output_widget.delete("1.0", tk.END)
    p = Path(file_path)
    if not p.exists():
        messagebox.showerror("Chyba", f"Soubor nenalezen: {p}")
        return

    try:
        from skupiny_zaku import read_names_from_xlsx, distribute_into_groups
    except Exception as e:
        messagebox.showerror("Chyba importu", "Nelze importovat moduly ze souboru 'skupiny-zaku.py'. Ujistěte se, že soubor existuje a je v téže složce.")
        return

    try:
        names = read_names_from_xlsx(p)
    except ModuleNotFoundError:
        messagebox.showerror("Chyba", "Chybí modul 'openpyxl'. Nainstalujte jej: pip install openpyxl")
        return
    except Exception as e:
        messagebox.showerror("Chyba", f"Chyba při načítání souboru: {e}")
        return

    if not names:
        messagebox.showinfo("Info", "V souboru nebyla nalezena žádná jména.")
        return

    try:
        if mode.get() == "size":
            groups = distribute_into_groups(names, size=int(value.get()), groups=None)
        else:
            groups = distribute_into_groups(names, size=None, groups=int(value.get()))
    except Exception as e:
        messagebox.showerror("Chyba", f"Chyba při rozdělování: {e}")
        return

    for i, g in enumerate(groups, start=1):
        output_widget.insert(tk.END, f"Skupina {i} ({len(g)}):\n")
        for member in g:
            output_widget.insert(tk.END, f"  - {member}\n")
        output_widget.insert(tk.END, "\n")


def build_gui():
    root = tk.Tk()
    root.title(APP_TITLE)
    root.geometry("700x520")

    frm = ttk.Frame(root, padding=12)
    frm.pack(fill=tk.BOTH, expand=True)

    # File selection
    file_var = tk.StringVar()
    ttk.Label(frm, text="Soubor (.xlsx):").grid(row=0, column=0, sticky=tk.W)
    file_entry = ttk.Entry(frm, textvariable=file_var, width=60)
    file_entry.grid(row=0, column=1, sticky=tk.W)
    ttk.Button(frm, text="Vybrat...", command=lambda: select_file(file_var)).grid(row=0, column=2, padx=6)

    # Mode: size or groups
    mode = tk.StringVar(value="size")
    ttk.Radiobutton(frm, text="Počet žáků ve skupině", variable=mode, value="size").grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(8,0))
    ttk.Radiobutton(frm, text="Počet skupin", variable=mode, value="groups").grid(row=2, column=0, columnspan=2, sticky=tk.W)

    # Value entry
    value = tk.StringVar(value="4")
    ttk.Label(frm, text="Hodnota:").grid(row=1, column=2, sticky=tk.W)
    val_entry = ttk.Entry(frm, textvariable=value, width=8)
    val_entry.grid(row=1, column=3, sticky=tk.W)

    # Run button
    output = ScrolledText(frm, wrap=tk.WORD, height=20)
    output.grid(row=4, column=0, columnspan=4, pady=(12,0), sticky="nsew")

    run_btn = ttk.Button(frm, text="Spustit", command=lambda: run_distribution(file_var.get(), mode, value, output))
    run_btn.grid(row=3, column=0, pady=10, sticky=tk.W)

    # Configure grid weights
    frm.columnconfigure(1, weight=1)
    frm.rowconfigure(4, weight=1)

    root.mainloop()


if __name__ == "__main__":
    build_gui()
