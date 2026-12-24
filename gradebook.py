"""Local grade tracker with credit-weighted averages."""
import sqlite3
from pathlib import Path
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox, filedialog

POINTS = dict(A=4, B=3, C=2, D=1, F=0)


def summary(rows):
    credits = sum(row[1] for row in rows)
    points = sum(hours * POINTS[grade] for _, hours, grade in rows)
    return credits, f"{points / credits:.2f}" if credits else "N/A"


def report(student, rows):
    hours, gpa = summary(rows)
    lines = [f"Gradebook | {student}", ""]
    for course, credits, grade in rows:
        lines.append(f"{course:<30} {credits:>2} credits   {grade}")
    return "\n".join(lines + ["", f"Attempted credits: {hours}", f"GPA: {gpa}"])


def setup(db):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS students(name TEXT PRIMARY KEY COLLATE NOCASE)")
        db.execute("""CREATE TABLE IF NOT EXISTS courses(
            student TEXT REFERENCES students(name), course TEXT COLLATE NOCASE,
            credits INTEGER CHECK(credits BETWEEN 1 AND 30),
            grade TEXT CHECK(grade IN ('A','B','C','D','F')),
            PRIMARY KEY(student,course))""")
        if not db.execute("SELECT 1 FROM students").fetchone():
            db.execute("INSERT INTO students VALUES ('Demo Student')")
            db.executemany("INSERT INTO courses VALUES ('Demo Student',?,?,?)",
                           [('Programming I', 3, 'A'), ('Calculus I', 4, 'B'),
                            ('Biology Lab', 1, 'A')])


def save(db, student, course, credits, grade):
    course = course.strip()
    if not course or not credits.isdecimal() or not 1 <= int(credits) <= 30 or grade not in POINTS:
        raise ValueError("Enter a course, 1 to 30 whole credits and a letter grade.")
    with db:
        db.execute("INSERT OR REPLACE INTO courses VALUES (?,?,?,?)",
                   (student, course, int(credits), grade))


def records(db, student):
    return db.execute("SELECT course,credits,grade FROM courses WHERE student=? ORDER BY course",
                      (student,)).fetchall()


def main():
    db = sqlite3.connect(Path(__file__).with_name("grades.db"))
    db.execute("PRAGMA foreign_keys=ON")
    setup(db)
    root = tk.Tk()
    root.title("Gradebook")
    root.minsize(690, 500)
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", rowheight=32, font=("Segoe UI", 11))
    style.configure("TButton", padding=8)
    style.configure("Accent.TButton", background="#a5f1cb", foreground="#13261e")
    frame = ttk.Frame(root, padding=24)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(4, weight=1)
    ttk.Label(frame, text="Gradebook", font=("Segoe UI", 23, "bold")).grid(row=0, sticky="w")
    student = ttk.Combobox(frame, state="readonly")
    student.grid(row=1, sticky="ew", pady=12)
    stats = tk.Label(frame, bg="#122c2b", fg="#a5f1cb", font=("Segoe UI", 15, "bold"),
                     anchor="w", padx=18, pady=16)
    stats.grid(row=2, columnspan=3, sticky="ew")
    table = ttk.Treeview(frame, columns=("Course", "Credits", "Grade"),
                         show="headings", selectmode="browse", height=7)
    for col in table["columns"]:
        table.heading(col, text=col, anchor="w")
        table.column(col, width=270 if col == "Course" else 100)
    table.grid(row=4, columnspan=3, sticky="nsew")
    scroll = ttk.Scrollbar(frame, command=table.yview)
    scroll.grid(row=4, column=3, sticky="ns")
    table.configure(yscrollcommand=scroll.set)
    course = ttk.Entry(frame)
    hours = ttk.Spinbox(frame, from_=1, to=30, width=10)
    grade = ttk.Combobox(frame, values=list(POINTS), state="readonly", width=10)
    for index, (label, field) in enumerate(zip(["Course", "Credits", "Grade"], [course, hours, grade])):
        ttk.Label(frame, text=label).grid(row=5, column=index, sticky="w", pady=(14, 4))
        field.grid(row=6, column=index, sticky="ew", padx=(0, 6))

    def refresh(event=None):
        rows = records(db, student.get())
        total, average = summary(rows)
        stats.config(text=f"GPA   {average} / 4.00       |       {total} attempted credits")
        table.delete(*table.get_children())
        for row in rows:
            table.insert("", "end", values=row)
        course.delete(0, "end")
        hours.set("3")
        grade.current(0)

    def roster():
        student["values"] = [r[0] for r in db.execute("SELECT name FROM students ORDER BY name")]

    def add_student():
        name = simpledialog.askstring("New student", "Name or nickname", parent=root)
        if name and name.strip():
            try:
                with db:
                    db.execute("INSERT INTO students VALUES (?)", (name.strip(),))
            except sqlite3.IntegrityError:
                return messagebox.showerror("Duplicate name", "Choose a unique nickname.")
            roster()
            student.set(name.strip())
            refresh()

    def submit():
        try:
            save(db, student.get(), course.get(), hours.get(), grade.get())
        except ValueError as error:
            return messagebox.showerror("Check course details", str(error))
        refresh()

    def selected(event=None):
        if table.selection():
            return table.item(table.selection()[0], "values")

    def edit(event):
        row = selected()
        if row:
            course.delete(0, "end")
            course.insert(0, row[0])
            hours.set(row[1])
            grade.set(row[2])

    def remove():
        row = selected()
        if row and messagebox.askyesno("Remove course", f"Remove {row[0]} for {student.get()}?"):
            with db:
                db.execute("DELETE FROM courses WHERE student=? AND course=?", (student.get(), row[0]))
            refresh()

    def export():
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text report", "*.txt")])
        if path:
            try:
                Path(path).write_text(report(student.get(), records(db, student.get())), encoding="utf-8")
            except OSError as error:
                messagebox.showerror("Export failed", str(error))

    ttk.Button(frame, text="+ New student", command=add_student).grid(row=1, column=1)
    ttk.Button(frame, text="Export report", command=export).grid(row=1, column=2)
    ttk.Label(frame, text="Select a course to edit. Saving the same course name updates its grade and credits.").grid(
        row=3, columnspan=3, sticky="w", pady=10)
    ttk.Button(frame, text="Save course", style="Accent.TButton", command=submit).grid(row=7, sticky="w", pady=14)
    ttk.Button(frame, text="Remove selected", command=remove).grid(row=7, column=1, columnspan=2, sticky="e")
    student.bind("<<ComboboxSelected>>", refresh)
    table.bind("<<TreeviewSelect>>", edit)
    roster()
    student.current(0)
    refresh()
    root.mainloop()
    db.close()


if __name__ == "__main__":
    main()
