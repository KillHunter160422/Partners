import tkinter as tk
from tkinter import ttk, messagebox
import json
import os





class SupplierManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Учет поставщиков для ООО «Ксэлл»")
        self.root.geometry("850x550")
        self.root.configure(bg="#f4f5f7")

        self.db_file = "suppliers.json"
        self.suppliers = self.load_data()
        self.status_options = ["В ожидании", "В созвоне", "Одобрен", "Не подходит"]

        # НАСТРОЙКА КРАСИВОГО СТИЛЯ
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("TFrame", background="#f4f5f7")
        style.configure("TLabel", background="#f4f5f7", font=("Segoe UI", 10))
        style.configure("TLabelframe", background="#f4f5f7", font=("Segoe UI", 10, "bold"))
        style.configure("TLabelframe.Label", background="#f4f5f7", foreground="#333333")

        style.configure("TButton", font=("Segoe UI", 10), padding=5)
        style.configure("Primary.TButton", background="#4CAF50", foreground="white")
        style.map("Primary.TButton", background=[("active", "#45a049")])
        style.configure("Danger.TButton", background="#f44336", foreground="white")
        style.map("Danger.TButton", background=[("active", "#da190b")])
        style.configure("Info.TButton", background="#2196F3", foreground="white")  # Синяя кнопка
        style.map("Info.TButton", background=[("active", "#0b7dda")])

        style.configure("Treeview", font=("Segoe UI", 10), rowheight=30, borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e1e4e8", foreground="#333")
        style.map("Treeview", background=[("selected", "#0078D7")], foreground=[("selected", "white")])

        # ВЕРХНЯЯ ПАНЕЛЬ (ДОБАВЛЕНИЕ)
        add_frame = ttk.LabelFrame(root, text=" ➕ Добавление нового поставщика ", padding=(15, 10))
        add_frame.pack(fill="x", padx=20, pady=15)

        ttk.Label(add_frame, text="Название:").grid(row=0, column=0, sticky="w", padx=5)
        self.name_entry = ttk.Entry(add_frame, width=20, font=("Segoe UI", 10))
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(add_frame, text="Телефон:").grid(row=0, column=2, sticky="w", padx=5)
        self.phone_entry = ttk.Entry(add_frame, width=15, font=("Segoe UI", 10))
        self.phone_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(add_frame, text="Статус:").grid(row=0, column=4, sticky="w", padx=5)
        self.add_status_var = tk.StringVar(value="В ожидании")
        self.add_status_menu = ttk.Combobox(add_frame, textvariable=self.add_status_var, values=self.status_options,
                                            state="readonly", width=12)
        self.add_status_menu.grid(row=0, column=5, padx=5, pady=5)

        add_btn = ttk.Button(add_frame, text="Добавить", style="Primary.TButton", command=self.add_supplier)
        add_btn.grid(row=0, column=6, padx=15, pady=5)

        # ЦЕНТРАЛЬНАЯ ЧАСТЬ
        table_frame = ttk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=20, pady=5)

        columns = ("name", "phone", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree.heading("name", text="🏢 Компания")
        self.tree.heading("phone", text="📞 Телефон")
        self.tree.heading("status", text="📌 Статус")

        self.tree.column("name", width=300, anchor="w")
        self.tree.column("phone", width=150, anchor="center")
        self.tree.column("status", width=150, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        # Открываем карточку по двойному клику
        self.tree.bind("<Double-1>", lambda event: self.open_details())

        # НИЖНЯЯ ПАНЕЛЬ
        ctrl_frame = ttk.Frame(root)
        ctrl_frame.pack(fill="x", padx=20, pady=15)

        # Кнопка открытия карточки
        details_btn = ttk.Button(ctrl_frame, text="📄 Открыть карточку (или двойной клик)", style="Info.TButton",
                                 command=self.open_details)
        details_btn.pack(side="left")

        del_btn = ttk.Button(ctrl_frame, text="🗑 Удалить", style="Danger.TButton", command=self.delete_supplier)
        del_btn.pack(side="right")

        self.refresh_table()

    # ЛОГИКА
    def load_data(self):
        if os.path.exists(self.db_file):
            with open(self.db_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_data(self):
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(self.suppliers, f, ensure_ascii=False, indent=4)

    def add_supplier(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        status = self.add_status_var.get()

        if name and phone:
            # ОБЯЗАТЕЛЬНО добавляем "notes": "" здесь!
            self.suppliers.append({
                "name": name,
                "phone": phone,
                "status": status,
                "notes": ""
            })
            self.save_data()
            self.refresh_table()

            self.name_entry.delete(0, tk.END)
            self.phone_entry.delete(0, tk.END)
            self.add_status_var.set("В ожидании")
        else:
            messagebox.showwarning("Внимание", "Заполните название и телефон!")

    def open_details(self):
        """Открывает отдельное окно с подробностями выбранного поставщика"""
        selected_item = self.tree.selection()
        if not selected_item:
            return

        index = self.tree.index(selected_item[0])
        supplier = self.suppliers[index]

        detail_win = tk.Toplevel(self.root)
        detail_win.title(f"Карточка: {supplier['name']}")
        detail_win.geometry("450x400")

        detail_win.update_idletasks()  # Ждем, пока окно подготовится
        detail_win.update()  # Отрисовываем его

        detail_win.transient(self.root)
        detail_win.grab_set()

        # Наполнение окна
        info_frame = ttk.LabelFrame(detail_win, text=" Информация ", padding=(15, 10))
        info_frame.pack(fill="x", padx=15, pady=15)

        ttk.Label(info_frame, text="Компания:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        ttk.Label(info_frame, text=supplier['name']).grid(row=0, column=1, sticky="w", padx=10, pady=5)

        ttk.Label(info_frame, text="Телефон:", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        ttk.Label(info_frame, text=supplier['phone']).grid(row=1, column=1, sticky="w", padx=10, pady=5)

        ttk.Label(info_frame, text="Текущий статус:", font=("Segoe UI", 10, "bold")).grid(row=2, column=0, sticky="w",
                                                                                          pady=5)

        status_var = tk.StringVar(value=supplier['status'])
        status_menu = ttk.Combobox(info_frame, textvariable=status_var, values=self.status_options, state="readonly",
                                   width=20)
        status_menu.grid(row=2, column=1, sticky="w", padx=10, pady=5)

        # Текстовое поле для комментариев
        notes_frame = ttk.Frame(detail_win)
        notes_frame.pack(fill="both", expand=True, padx=15, pady=5)

        ttk.Label(notes_frame, text="Комментарий / Причина отказа:", font=("Segoe UI", 10, "bold")).pack(anchor="w",
                                                                                                         pady=5)

        # Используем tk.Text для многострочного ввода
        notes_text = tk.Text(notes_frame, height=6, font=("Segoe UI", 10), wrap="word")
        notes_text.pack(fill="both", expand=True)
        # Если у старых записей нет поля 'notes', используем .get() чтобы не было ошибки
        notes_text.insert(tk.END, supplier.get("notes", ""))

        # Функция сохранения изменений из окна
        def save_changes():
            self.suppliers[index]['status'] = status_var.get()
            self.suppliers[index]['notes'] = notes_text.get("1.0", tk.END).strip()
            self.save_data()
            self.refresh_table()
            detail_win.destroy()  # Закрываем окно после сохранения

        # Кнопка сохранения в самом низу окна
        save_btn = ttk.Button(detail_win, text="💾 Сохранить изменения", style="Primary.TButton", command=save_changes)
        save_btn.pack(pady=15)

    def delete_supplier(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Внимание", "Выберите поставщика для удаления!")
            return

        if messagebox.askyesno("Подтверждение", "Точно удалить этого поставщика?"):
            index = self.tree.index(selected_item[0])
            del self.suppliers[index]
            self.save_data()
            self.refresh_table()

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for s in self.suppliers:
            self.tree.insert("", "end", values=(s["name"], s["phone"], s["status"]))


if __name__ == "__main__":
    root = tk.Tk()
    app = SupplierManager(root)
    root.mainloop()