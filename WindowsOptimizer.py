import ctypes
import os
import queue
import stat
import subprocess
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

TASKS = [
    ("Limpiar temporales de más de 7 días", None),
    ("Reparar imagen de Windows (DISM)", ["DISM.exe", "/Online", "/Cleanup-Image", "/RestoreHealth"]),
    ("Comprobar archivos del sistema (SFC)", ["sfc.exe", "/scannow"]),
    ("Limpiar componentes antiguos", ["DISM.exe", "/Online", "/Cleanup-Image", "/StartComponentCleanup"]),
    ("Optimizar unidad del sistema", ["defrag.exe", os.environ.get("SystemDrive", "C:"), "/O", "/U", "/V"]),
    ("Mostrar aplicaciones de inicio", ["powershell.exe", "-NoProfile", "-Command", "Get-CimInstance Win32_StartupCommand | Select-Object Name, Location, User | Format-Table -AutoSize"]),
]

def reparse(info):
    return bool(getattr(info, "st_file_attributes", 0) & 0x400)

def clean_temp(log):
    cutoff = time.time() - 7 * 86400
    removed = skipped = 0
    # Only the Windows-designated temporary directories; skip junctions and links.
    roots = [os.environ.get("TEMP"), os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Temp")]
    for base in dict.fromkeys(p for p in roots if p):
        try:
            if not os.path.isdir(base) or reparse(os.lstat(base)):
                continue
            for directory, dirs, files in os.walk(base, followlinks=False):
                for name in dirs[:]:
                    try:
                        if reparse(os.lstat(os.path.join(directory, name))):
                            dirs.remove(name)
                    except OSError:
                        dirs.remove(name)
                for name in files:
                    path = os.path.join(directory, name)
                    try:
                        info = os.lstat(path)
                        if not reparse(info) and stat.S_ISREG(info.st_mode) and info.st_mtime < cutoff:
                            os.unlink(path)
                            removed += 1
                    except OSError:
                        skipped += 1
        except OSError as exc:
            log(str(exc))
            skipped += 1
    log(f"Archivos eliminados: {removed}. No accesibles: {skipped}.")
    return 0

def run_command(args, log):
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, errors="replace", creationflags=subprocess.CREATE_NO_WINDOW)
    with proc.stdout:
        for line in proc.stdout:
            if line.strip():
                log(line.strip())
    return proc.wait()

class App:
    def __init__(self, root):
        self.root = root
        self.events = queue.Queue()
        self.running = False
        root.title("Windows Optimizer 2.0")
        root.geometry("720x620")
        root.minsize(550, 480)
        root.protocol("WM_DELETE_WINDOW", self.close)
        frame = ttk.Frame(root, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Windows Optimizer", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Mantenimiento para Windows 10 / 11 • v2.0").pack(anchor="w", pady=(0, 12))
        ttk.Label(frame, text="Selecciona las tareas. Guarda tu trabajo antes de comenzar.").pack(anchor="w")
        self.choices = []
        for title, _ in TASKS:
            choice = tk.BooleanVar(value=True)
            self.choices.append(choice)
            ttk.Checkbutton(frame, text=title, variable=choice).pack(anchor="w", pady=2)
        self.start = ttk.Button(frame, text="Iniciar optimización", command=self.launch)
        self.start.pack(fill="x", pady=10)
        self.progress = ttk.Progressbar(frame, mode="determinate", maximum=len(TASKS))
        self.progress.pack(fill="x")
        self.status = ttk.Label(frame, text="Listo")
        self.status.pack(anchor="w", pady=5)
        log_frame = ttk.Frame(frame)
        log_frame.pack(fill="both", expand=True)
        self.log = tk.Text(log_frame, wrap="word", state="disabled", font=("Consolas", 10))
        scroll = ttk.Scrollbar(log_frame, command=self.log.yview)
        self.log.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.log.pack(side="left", fill="both", expand=True)
        root.after(100, self.poll)

    def launch(self):
        if self.running:
            return
        if os.name != "nt" or not ctypes.windll.shell32.IsUserAnAdmin():
            messagebox.showerror("Permisos", "Abre la aplicación como administrador.")
            return
        selected = [task for task, var in zip(TASKS, self.choices) if var.get()]
        if not selected:
            messagebox.showinfo("Tareas", "Selecciona al menos una tarea.")
            return
        if not messagebox.askyesno("Confirmar", "Se realizará mantenimiento del sistema. La limpieza elimina archivos temporales antiguos. ¿Continuar?"):
            return
        self.running = True
        self.start.configure(state="disabled")
        self.progress.configure(maximum=len(selected), value=0)
        self.status.configure(text="En ejecución. No cierres el programa.")
        threading.Thread(target=self.worker, args=(selected,), daemon=True).start()

    def worker(self, tasks):
        errors = 0
        log = lambda msg: self.events.put(("log", msg))
        for i, (title, args) in enumerate(tasks, 1):
            log(f"\n[{i}/{len(tasks)}] {title}")
            try:
                result = clean_temp(log) if args is None else run_command(args, log)
                if result != 0:
                    errors += 1
                    log(f"AVISO: código de salida {result}")
                else:
                    log("Tarea finalizada.")
            except Exception as exc:
                errors += 1
                log(f"ERROR: {exc}")
            self.events.put(("progress", i))
        self.events.put(("done", errors))

    def poll(self):
        # Limit work per tick to keep the GUI responsive.
        for _ in range(100):
            try:
                kind, value = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == "log":
                self.log.configure(state="normal")
                self.log.insert("end", value + "\n")
                self.log.see("end")
                self.log.configure(state="disabled")
            elif kind == "progress":
                self.progress.configure(value=value)
            elif kind == "done":
                self.running = False
                self.start.configure(state="normal")
                msg = f"Terminado. Tareas con avisos o errores: {value}. Revisa el registro."
                self.status.configure(text=msg)
                messagebox.showinfo("Mantenimiento finalizado", msg + "\nReinicia Windows si corresponde.")
        self.root.after(100, self.poll)

    def close(self):
        if self.running:
            messagebox.showwarning("En ejecución", "Espera a que finalice el mantenimiento.")
        else:
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
