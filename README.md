# PA-ALARM (Integrated New UI - MVC)

## Overview
This repo contains a single integrated Tkinter UI (new design) using a small SQLite backend.
- Keep your PNGs in `assets/` with exact filenames:
  - `assets/bg.png`
  - `assets/logo.png`
  - `assets/floatingbutton.png`

## Run
1. Install deps:
2. Make sure your python version has pygame
### pip install -r requirements.txt 
2. Ensure `assets/` contains `bg.png`, `logo.png`, `floatingbutton.png`.
3. Copy the gaylingo_interpreter in the lib folder of your python
3. Run:

## python gaylingo_interpreter.py

## Notes
- Tasks persisted to `app/data/todo.db`.
- Tasks have `priority` (1..5). Sorting is `priority ASC` (1 highest) then title alphabetically.
- Time must be `HH:MM` (e.g., `07:30`). The UI normalizes to `HH:MMH` display (but stores `HH:MM`).
- Delete performs a soft delete. You can add undo or purge later.
