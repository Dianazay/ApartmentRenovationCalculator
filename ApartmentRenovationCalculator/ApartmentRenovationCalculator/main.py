import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from models import (
    Opening, Room, Wallpaper, PackMaterial, Linoleum, Paint, Project
)


class App:
    """Графічний інтерфейс користувача для розрахунку матеріалів ремонту."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Автоматизація підбору матеріалів для ремонту квартири")
        self.root.geometry("1020x680")
        self.root.minsize(950, 620)

        self.project = Project()
        self.current_openings: list[Opening] = []

        # Каталог типових матеріалів із базовими параметрами
        self.catalog_presets = {
            "Шпалери без малюнка": {"type": "wallpaper", "waste": 8, "p1": 1.06, "p2": 10.05, "p3": 0.0},
            "Шпалери з малюнком": {"type": "wallpaper", "waste": 12, "p1": 1.06, "p2": 10.05, "p3": 0.64},
            "Ламінат": {"type": "pack_floor", "waste": 10, "p1": 2.13, "p2": 0, "p3": 0},
            "Кварцвініл / SPC": {"type": "pack_floor", "waste": 10, "p1": 2.20, "p2": 0, "p3": 0},
            "Керамогранітна плитка (підлога)": {"type": "pack_floor", "waste": 10, "p1": 1.44, "p2": 0, "p3": 0},
            "Керамогранітна плитка (стіни)": {"type": "pack_wall", "waste": 10, "p1": 1.44, "p2": 0, "p3": 0},
            "Лінолеум": {"type": "linoleum", "waste": 8, "p1": 3.0, "p2": 0, "p3": 0},
            "Фарба для стін": {"type": "paint_wall", "waste": 10, "p1": 0.12, "p2": 2, "p3": 0},
            "Фарба для стелі": {"type": "paint_ceiling", "waste": 10, "p1": 0.12, "p2": 2, "p3": 0},
        }

        self._build_ui()
        self._on_material_change()

    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Ліва колонка: Приміщення та прорізи
        left_frame = ttk.LabelFrame(main_frame, text="1. Параметри приміщення", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))

        ttk.Label(left_frame, text="Назва кімнати:").grid(row=0, column=0, sticky="w", pady=2)
        self.room_name_var = tk.StringVar(value="Вітальня")
        ttk.Entry(left_frame, textvariable=self.room_name_var, width=22).grid(row=0, column=1, pady=2)

        ttk.Label(left_frame, text="Довжина L (м):").grid(row=1, column=0, sticky="w", pady=2)
        self.length_var = tk.StringVar(value="5.0")
        ttk.Entry(left_frame, textvariable=self.length_var, width=22).grid(row=1, column=1, pady=2)

        ttk.Label(left_frame, text="Ширина W (м):").grid(row=2, column=0, sticky="w", pady=2)
        self.width_var = tk.StringVar(value="4.0")
        ttk.Entry(left_frame, textvariable=self.width_var, width=22).grid(row=2, column=1, pady=2)

        ttk.Label(left_frame, text="Висота H (м):").grid(row=3, column=0, sticky="w", pady=2)
        self.height_var = tk.StringVar(value="2.7")
        ttk.Entry(left_frame, textvariable=self.height_var, width=22).grid(row=3, column=1, pady=2)

        # Блок прорізів
        ttk.Separator(left_frame, orient="horizontal").grid(row=4, column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Label(left_frame, text="Прорізи (вікна / двері):", font=("Segoe UI", 9, "bold")).grid(
            row=5, column=0, columnspan=2, sticky="w"
        )

        ttk.Label(left_frame, text="Ширина прорізу (м):").grid(row=6, column=0, sticky="w", pady=2)
        self.op_w_var = tk.StringVar(value="0.9")
        ttk.Entry(left_frame, textvariable=self.op_w_var, width=22).grid(row=6, column=1, pady=2)

        ttk.Label(left_frame, text="Висота прорізу (м):").grid(row=7, column=0, sticky="w", pady=2)
        self.op_h_var = tk.StringVar(value="2.1")
        ttk.Entry(left_frame, textvariable=self.op_h_var, width=22).grid(row=7, column=1, pady=2)

        btn_op_frame = ttk.Frame(left_frame)
        btn_op_frame.grid(row=8, column=0, columnspan=2, pady=4)
        ttk.Button(btn_op_frame, text="+ Додати проріз", command=self.add_opening).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_op_frame, text="Очистити", command=self.clear_openings).pack(side=tk.LEFT, padx=2)

        self.openings_listbox = tk.Listbox(left_frame, height=4, width=36)
        self.openings_listbox.grid(row=9, column=0, columnspan=2, pady=4)

        ttk.Button(left_frame, text="Зберегти приміщення в проєкт", command=self.add_room).grid(
            row=10, column=0, columnspan=2, pady=8, sticky="ew"
        )

        ttk.Label(left_frame, text="Додані приміщення:", font=("Segoe UI", 9, "bold")).grid(
            row=11, column=0, columnspan=2, sticky="w", pady=(6, 2)
        )
        self.rooms_listbox = tk.Listbox(left_frame, height=6, width=36)
        self.rooms_listbox.grid(row=12, column=0, columnspan=2, pady=2)

        # Права колонка: Підбір матеріалу та результати
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        mat_frame = ttk.LabelFrame(right_frame, text="2. Вибір матеріалу та розрахунок", padding=10)
        mat_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(mat_frame, text="Тип матеріалу:").grid(row=0, column=0, sticky="w", pady=3)
        self.material_var = tk.StringVar(value="Шпалери без малюнка")
        mat_combo = ttk.Combobox(
            mat_frame, textvariable=self.material_var,
            values=list(self.catalog_presets.keys()), state="readonly", width=30
        )
        mat_combo.grid(row=0, column=1, sticky="w", pady=3, padx=5)
        mat_combo.bind("<<ComboboxSelected>>", lambda e: self._on_material_change())

        ttk.Label(mat_frame, text="Коефіцієнт запасу (%):").grid(row=1, column=0, sticky="w", pady=3)
        self.waste_var = tk.StringVar(value="8")
        ttk.Entry(mat_frame, textvariable=self.waste_var, width=15).grid(row=1, column=1, sticky="w", pady=3, padx=5)

        # Динамічні параметри матеріалу
        self.p1_label = ttk.Label(mat_frame, text="Параметр 1:")
        self.p1_label.grid(row=2, column=0, sticky="w", pady=3)
        self.p1_var = tk.StringVar()
        self.p1_entry = ttk.Entry(mat_frame, textvariable=self.p1_var, width=15)
        self.p1_entry.grid(row=2, column=1, sticky="w", pady=3, padx=5)

        self.p2_label = ttk.Label(mat_frame, text="Параметр 2:")
        self.p2_label.grid(row=3, column=0, sticky="w", pady=3)
        self.p2_var = tk.StringVar()
        self.p2_entry = ttk.Entry(mat_frame, textvariable=self.p2_var, width=15)
        self.p2_entry.grid(row=3, column=1, sticky="w", pady=3, padx=5)

        self.p3_label = ttk.Label(mat_frame, text="Параметр 3:")
        self.p3_label.grid(row=4, column=0, sticky="w", pady=3)
        self.p3_var = tk.StringVar()
        self.p3_entry = ttk.Entry(mat_frame, textvariable=self.p3_var, width=15)
        self.p3_entry.grid(row=4, column=1, sticky="w", pady=3, padx=5)

        ttk.Button(
            mat_frame, text="Розрахувати для обраної кімнати", command=self.calculate_material
        ).grid(row=5, column=0, columnspan=2, pady=8, sticky="ew")

        # Блок виведення результатів
        res_frame = ttk.LabelFrame(right_frame, text="3. Результати розрахунків", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True)

        self.result_text = tk.Text(res_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.result_text.pack(fill=tk.BOTH, expand=True)

        bottom_btns = ttk.Frame(res_frame)
        bottom_btns.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(bottom_btns, text="Зберегти звіт у файл (.txt)", command=self.save_report).pack(side=tk.RIGHT)
        ttk.Button(bottom_btns, text="Очистити розрахунки", command=self.clear_results).pack(side=tk.LEFT)

    def _on_material_change(self):
        mat_name = self.material_var.get()
        preset = self.catalog_presets[mat_name]
        self.waste_var.set(str(preset["waste"]))
        self.p1_var.set(str(preset["p1"]))
        self.p2_var.set(str(preset["p2"]))
        self.p3_var.set(str(preset["p3"]))

        mtype = preset["type"]
        self.p2_label.grid()
        self.p2_entry.grid()
        self.p3_label.grid()
        self.p3_entry.grid()

        if mtype == "wallpaper":
            self.p1_label.config(text="Ширина рулону (м):")
            self.p2_label.config(text="Довжина рулону (м):")
            self.p3_label.config(text="Рапорт малюнка (м):")
        elif mtype in ("pack_floor", "pack_wall"):
            self.p1_label.config(text="Площа 1 упаковки (м²):")
            self.p2_label.grid_remove()
            self.p2_entry.grid_remove()
            self.p3_label.grid_remove()
            self.p3_entry.grid_remove()
        elif mtype == "linoleum":
            self.p1_label.config(text="Ширина рулону (м):")
            self.p2_label.grid_remove()
            self.p2_entry.grid_remove()
            self.p3_label.grid_remove()
            self.p3_entry.grid_remove()
        elif mtype in ("paint_wall", "paint_ceiling"):
            self.p1_label.config(text="Норма витрати (л/м²):")
            self.p2_label.config(text="Кількість шарів:")
            self.p3_label.grid_remove()
            self.p3_entry.grid_remove()

    def add_opening(self):
        try:
            w = float(self.op_w_var.get().replace(",", "."))
            h = float(self.op_h_var.get().replace(",", "."))
            if w <= 0 or h <= 0:
                raise ValueError
            opening = Opening(width=w, height=h)
            self.current_openings.append(opening)
            self.openings_listbox.insert(tk.END, f"Проріз: {w:.2f} м × {h:.2f} м (S = {opening.area:.2f} м²)")
        except ValueError:
            messagebox.showerror("Помилка", "Введіть коректні додатні числа для розмірів прорізу.")

    def clear_openings(self):
        self.current_openings.clear()
        self.openings_listbox.delete(0, tk.END)

    def add_room(self):
        try:
            name = self.room_name_var.get().strip() or f"Кімната {len(self.project.rooms) + 1}"
            l = float(self.length_var.get().replace(",", "."))
            w = float(self.width_var.get().replace(",", "."))
            h = float(self.height_var.get().replace(",", "."))
            if l <= 0 or w <= 0 or h <= 0:
                raise ValueError

            room = Room(name=name, length=l, width=w, height=h, openings=list(self.current_openings))
            self.project.add_room(room)
            self.rooms_listbox.insert(
                tk.END, f"{room.name} ({l}×{w}×{h} м | Sстін={room.wall_area:.2f} м², Sпідл={room.floor_area:.2f} м²)"
            )
            self.rooms_listbox.selection_clear(0, tk.END)
            self.rooms_listbox.selection_set(tk.END)
            self.clear_openings()
            self._refresh_report()
        except ValueError:
            messagebox.showerror("Помилка", "Перевірте правильність числових параметрів кімнати.")

    def calculate_material(self):
        selection = self.rooms_listbox.curselection()
        if not selection:
            messagebox.showwarning("Увага", "Спочатку додайте та оберіть приміщення у списку зліва.")
            return

        room = self.project.rooms[selection[0]]
        mat_name = self.material_var.get()
        preset = self.catalog_presets[mat_name]
        mtype = preset["type"]

        try:
            waste = float(self.waste_var.get().replace(",", ".")) / 100.0
            p1 = float(self.p1_var.get().replace(",", "."))
            if waste < 0 or p1 <= 0:
                raise ValueError

            if mtype == "wallpaper":
                p2 = float(self.p2_var.get().replace(",", "."))
                p3 = float(self.p3_var.get().replace(",", "."))
                material = Wallpaper(mat_name, roll_width=p1, roll_length=p2, rapport=p3, waste=waste)
            elif mtype == "pack_floor":
                material = PackMaterial(mat_name, pack_area=p1, waste=waste, surface="floor")
            elif mtype == "pack_wall":
                material = PackMaterial(mat_name, pack_area=p1, waste=waste, surface="wall")
            elif mtype == "linoleum":
                material = Linoleum(mat_name, roll_width=p1, waste=waste)
            elif mtype == "paint_wall":
                p2 = int(self.p2_var.get())
                material = Paint(mat_name, consumption=p1, layers=p2, waste=waste, surface="wall")
            elif mtype == "paint_ceiling":
                p2 = int(self.p2_var.get())
                material = Paint(mat_name, consumption=p1, layers=p2, waste=waste, surface="ceiling")
            else:
                return

            self.project.add_calculation(room, material)
            self._refresh_report()
        except ValueError as e:
            messagebox.showerror("Помилка розрахунку", f"Перевірте параметри матеріалу.\n{e}")

    def _refresh_report(self):
        self.result_text.delete("1.0", tk.END)
        lines = ["=== ЗВІТ РОЗРАХУНКУ МАТЕРІАЛІВ ДЛЯ РЕМОНТУ ===\n"]

        if not self.project.rooms:
            self.result_text.insert(tk.END, "Додайте приміщення для початку роботи.")
            return

        lines.append("1. ХАРАКТЕРИСТИКА ПРИМІЩЕНЬ:")
        for r in self.project.rooms:
            lines.append(
                f" • {r.name}: {r.length}×{r.width}×{r.height} м | "
                f"Периметр: {r.perimeter:.2f} м | Чиста S стін: {r.wall_area:.2f} м² | S підлоги: {r.floor_area:.2f} м²"
            )

        lines.append("\n2. РОЗРАХУНОК ПО ПРИМІЩЕННЯХ:")
        if not self.project.records:
            lines.append(" (Ще не додано жодного матеріалу)")
        else:
            for rec in self.project.records:
                lines.append(
                    f" • [{rec.room.name}] {rec.material.name} "
                    f"(запас {rec.material.waste * 100:.0f}%): {rec.quantity} {rec.material.unit}"
                )

        summary = self.project.get_summary()
        if summary:
            lines.append("\n3. ПІДСУМКОВИЙ СПИСОК ЗАКУПІВЛІ ПО КВАРТИРІ:")
            for (name, unit), total_qty in summary.items():
                lines.append(f" -> {name}: {total_qty} {unit}")

        self.result_text.insert(tk.END, "\n".join(lines))

    def clear_results(self):
        self.project.records.clear()
        self._refresh_report()

    def save_report(self):
        content = self.result_text.get("1.0", tk.END).strip()
        if not content:
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстові файли", "*.txt"), ("Усі файли", "*.*")],
            initialfile="koshtorys_remontu.txt",
            title="Зберегти результати розрахунку"
        )
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            messagebox.showinfo("Збережено", f"Звіт успішно збережено у файл:\n{file_path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()