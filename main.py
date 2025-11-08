BASE_DIR = r"C:\Users\hp\Documents\PRL_App-main"
import os
from gaylingo_interpreter import run_gaylingo
# base_dir is automatically set by the interpreter
# Relative path to another .gay file (if needed)
gay_file_path = os.path.join(BASE_DIR, "app/ui/new_ui.gay")
gay_file_path = os.path.normpath(gay_file_path)
# Run another .gay file
run_gaylingo(gay_file_path)