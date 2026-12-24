# Gradebook

[Try the GPA calculator](https://kiarami11er.github.io/Gradebook/) · [Download the desktop app source](https://github.com/kiarami11er/Gradebook/archive/refs/heads/main.zip)

The browser demo starts with fictional courses and keeps changes in memory. The desktop app adds student profiles, saved records and text reports.

A Python desktop app for tracking courses and estimating GPA. Tkinter draws the interface and SQLite stores each student's grades locally. No external packages or internet connection required.

## Start on Windows

1. Install Python 3.10 or newer with Tcl/Tk from https://www.python.org/downloads/windows/ if needed.
2. Extract the ZIP to a writable folder.
3. Double-click Start.bat or run `py -3 gradebook.py` from the folder.

On Linux or macOS, run `python3 gradebook.py` with Tkinter installed.

## Try a grade change

Demo Student starts with 8 attempted credits and a 3.50 GPA. Select Calculus I, change B to A, and press Save course. The GPA rises to 4.00. Choose Export report to save a text copy.

Choose New student for a separate record. Use a unique nickname per student. Saving an existing course name updates the entry. A different name adds a course. Include the term in the name to keep multiple attempts separate. Select a row and choose Remove selected to delete a course.

## GPA calculation

A earns 4 points per credit, B earns 3, C earns 2, D earns 1 and F earns 0. Divide total grade points by attempted credits. For example, a one-credit A and a four-credit B give (4 + 12) / 5 = 3.20. Estimates exclude special rules for repeats, plus/minus grades and pass/fail courses.

## Storage and tests

The app creates grades.db beside gradebook.py. Use fictional records for demos. Local data and exported reports are unencrypted. Keep them out of GitHub.

Run `python -m unittest -v` to test calculations, validation, separate records, updates and reporting in memory.

## Development

This educational project includes AI-generated code and tests. The eight Python tests cover the data layer and GPA rules. The Windows interface still needs a manual test.
