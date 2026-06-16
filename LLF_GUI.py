import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import random, sys

def gcd(a, b): # Compute GCD
    a, b = abs(int(a)), abs(int(b))
    while b:
        a, b = b, a % b
    return a

def lcm(a, b): # Compute LCM
    if a == 0 or b == 0: return 0
    return abs((a // gcd(a, b)) * b)

def find_lcm_of_array(arr): # LCM of array with limit
    result = arr[0]
    for i in range(1, len(arr)):
        result = lcm(result, arr[i])
        if result > 100000:
            raise ValueError("LCM too large (limit 100,000)")
    return result

def validate_processes(processes):  # Validate process parameters
    if not processes:
        raise ValueError("No processes defined")
    total_util = 0
    for i, (at, per, ex, dl) in enumerate(processes, 1):
        if at < 0 or per <= 0 or ex <= 0 or dl <= 0:
            raise ValueError(f"Process {i}: Negative or zero values invalid")
        if ex > dl:
            raise ValueError(f"Process {i}: EX > DL (Execution > Deadline)")
        if dl > per:
            raise ValueError(f"Process {i}: DL > PER (Deadline > Period)")
        total_util += ex / per
    if total_util > 1.0:
        raise ValueError(f"Total utilization {total_util:.2f} > 1.0 (Not schedulable)")

def llf_schedule(processes): # LLF Scheduling Algorithm
    validate_processes(processes)
    n = len(processes)
    AT, PER, EX, DL = zip(*processes)
    dulex = [0]*n
    relTime = list(AT)
    absDL = [0]*n
    overall = find_lcm_of_array(list(PER))
    gantt = [0]*overall

    for t in range(overall):
        for j in range(n):
            if t == relTime[j]:
                dulex[j] = EX[j]
                absDL[j] = relTime[j] + DL[j]
                relTime[j] += PER[j]

        min_lax, chosen = sys.maxsize, -1
        for j in range(n):
            if dulex[j] > 0:
                laxity = absDL[j] - t - dulex[j]
                if laxity < min_lax:
                    min_lax, chosen = laxity, j

        if chosen != -1:
            gantt[t] = chosen + 1
            dulex[chosen] -= 1

    return gantt, overall


class LLFSchedulerApp: # GUI Application for LLF Scheduling
    def __init__(self, root):
        self.root = root
        self.root.title("Least Laxity First Scheduler")

        style = ttk.Style("flatly")
        self.entries = []
        self.num_processes_var = tk.IntVar(value=5)

        main_frame = ttk.Frame(root, padding=20)
        main_frame.pack(fill=BOTH, expand=True)
        main_frame.configure(style="TFrame")

        ttk.Label(main_frame, text="Least Laxity First Scheduler",font=("Helvetica", 18, "bold"), bootstyle=PRIMARY).pack(pady=10)

        instruction_frame = ttk.LabelFrame(main_frame, text="⚠️ Input Precautions", padding=10, bootstyle=INFO)
        instruction_frame.pack(fill=X, padx=10, pady=10)

        instructions = (
          "✅ Enter each process in one line as: AT PER EX DL\n"
            "   - AT : Arrival Time (must be ≥ 0)\n"
            "   - PER: Period (must be > 0)\n"
            "   - EX : Execution Time (must be > 0 and ≤ DL)\n"
            "   - DL : Deadline (must be > 0 and ≤ PER)\n\n"
          "❌ Precautions:\n"
            "   • Avoid negative or zero values.\n"
            "   • Ensure EX ≤ DL ≤ PER for every process.\n"
            "   • Keep total utilization (Σ EX/PER) ≤ 1.0 for a feasible schedule.\n\n"
        )

        ttk.Label(instruction_frame, text=instructions,justify=LEFT, wraplength=700, font=("Helvetica", 9)).pack(anchor="w")

        input_frame = ttk.Labelframe(main_frame, text="Process Configuration", padding=10)
        input_frame.pack(fill=X, padx=10, pady=10)

        ttk.Label(input_frame, text="Number of Processes:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.num_processes_var, width=8).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(input_frame, text="Set", command=self.create_process_inputs,bootstyle=(PRIMARY, OUTLINE)).grid(row=0, column=2, padx=5)

        process_outer = ttk.Frame(main_frame)
        process_outer.pack(fill=BOTH, expand=True, padx=10, pady=10)

        self.process_canvas = tk.Canvas(process_outer, height=250, bg="#e3f2fd")
        vsb = ttk.Scrollbar(process_outer, orient=VERTICAL, command=self.process_canvas.yview)
        hsb = ttk.Scrollbar(process_outer, orient=HORIZONTAL, command=self.process_canvas.xview)
        self.process_canvas.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side=RIGHT, fill=Y)
        hsb.pack(side=BOTTOM, fill=X)
        self.process_canvas.pack(side=LEFT, fill=BOTH, expand=True)

        self.process_frame = ttk.Frame(self.process_canvas)
        self.process_canvas.create_window((0, 0), window=self.process_frame, anchor="nw")
        self.process_frame.bind("<Configure>", lambda e: self.process_canvas.configure(scrollregion=self.process_canvas.bbox("all")))


        self.run_button = ttk.Button(main_frame, text="Run Scheduler",command=self.run_scheduler, bootstyle=SUCCESS)
        self.run_button.pack(pady=10)

        chart_frame = ttk.Frame(main_frame)
        chart_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(chart_frame, height=340, bg="#ffffff", highlightthickness=1, highlightbackground="#dee2e6")
        scrollbar = ttk.Scrollbar(chart_frame, orient=HORIZONTAL, command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=scrollbar.set)
        scrollbar.pack(side=BOTTOM, fill=X)
        self.canvas.pack(fill=BOTH, expand=True)

    def create_process_inputs(self): # Create input fields for processes
        for w in self.process_frame.winfo_children():
            w.destroy()
        self.entries.clear()

        n = self.num_processes_var.get()
        headers = ["Arrival Time", "Period", "Execution Time", "Deadline"]
        for j, header in enumerate(headers):
            ttk.Label(self.process_frame, text=header, font=("Helvetica", 9, "bold")).grid(row=0, column=j, padx=5, pady=2)

        for i in range(n):
            row_entries = []
            for j in range(4):
                e = ttk.Entry(self.process_frame, width=8)
                e.grid(row=i+1, column=j, padx=5, pady=2)
                row_entries.append(e)
            ttk.Label(self.process_frame, text=f"P{i+1}", font=("Helvetica", 9)).grid(row=i+1, column=4, padx=5)
            self.entries.append(row_entries)

    def run_scheduler(self): # Execute the LLF scheduling and draw Gantt chart
        try:
            processes = []
            for idx, row in enumerate(self.entries, 1):
                vals = [int(e.get()) for e in row]
                processes.append(tuple(vals))

            gantt, overall = llf_schedule(processes)
            self.draw_gantt(gantt, overall)
            messagebox.showinfo("Done", f"Scheduling successful!\nHyperperiod: {overall}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def draw_gantt(self, gantt, overall): #
        self.canvas.delete("all")
        unit_width = max(15, min(40, 12000 // max(1, overall)))
        total_width = overall * unit_width + 40
        self.canvas.config(scrollregion=(0, 0, total_width, 340))
        x = 20
        colors = {}

        for t, p in enumerate(gantt):
            if p != 0:
                if p not in colors:
                    colors[p] = f'#{random.randint(100,255):02x}{random.randint(100,255):02x}{random.randint(100,255):02x}'
                self.canvas.create_rectangle(x, 50, x + unit_width, 130, fill=colors[p], outline="#212529")
                self.canvas.create_text(x + unit_width / 2, 40, text=f"P{p}", font=("Helvetica", 8))
            else:
                self.canvas.create_rectangle(x, 50, x + unit_width, 130, fill="#f1f3f5", outline="#adb5bd")
                if unit_width > 25:
                    self.canvas.create_text(x + unit_width / 2, 40, text="Idle", font=("Helvetica", 8))
            x += unit_width

        x = 20
        for t in range(overall + 1):
            self.canvas.create_text(x + unit_width / 2, 150, text=str(t), font=("Helvetica", 7))
            x += unit_width

if __name__ == "__main__":
    root = ttk.Window(themename="superhero")
    app = LLFSchedulerApp(root)
    root.mainloop()
