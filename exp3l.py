import requests
import importlib.util
import sys
import os
import tempfile
import re
import types
from urllib.parse import urlparse
from IPython.display import display
import ipywidgets as widgets

# Module URL
url = "https://github.com/Lab2Phys/module_kvlkcl_inverse/raw/refs/heads/main/module_kvlkcl_inverse.so"

try:
    # 1. Download content and determine extension
    content = requests.get(url).content
    ext = os.path.splitext(urlparse(url).path)[1].lower()

    # Create an empty, generic module in memory
    dynamic_module = types.ModuleType("generic_module")

    # 2. Load based on file type
    if ext == '.py':
        exec(content, dynamic_module.__dict__)
        print("Python script (.py) loaded successfully into memory.")

    elif ext in ['.pyd', '.so']:
        match = re.search(b'PyInit_([a-zA-Z0-9_]+)', content)
        if not match: raise ImportError("No PyInit_ found in binary.")

        name = match.group(1).decode('utf-8')
        temp_path = os.path.join(tempfile.gettempdir(), f"{name}{ext}")

        with open(temp_path, 'wb') as f: f.write(content)

        spec = importlib.util.spec_from_file_location(name, temp_path)
        dynamic_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(dynamic_module)
        print(f"Binary module '{name}' loaded successfully.")

    else:
        raise ValueError(f"Unsupported extension: {ext}")

except Exception as e:
    print(f"✗ Setup Error: {e}")
    sys.exit(1)


# Circuit parameters
R = 1000
e1 = 6
e2 = 5

voltage_source_config = {
    (1, 3): -e1,
    (1, 6): -e2,
    (2, 7): ('unknown', -1)
}

edges = [
    (1, 2, R), (1, 3, 2*R), (1, 6, 2*R),
    (2, 4, R), (2, 5, R), (2, 7, 0),
    (3, 4, R), (3, 8, R), (4, 7, R),
    (5, 6, R), (5, 8, R), (6, 8, R), (7, 8, R)
]

# Settings widgets
decimal_places_box = widgets.IntText(value=4, description="Decimal Places:", style={'description_width': 'initial'})

# 3. Execute
if hasattr(dynamic_module, 'create_analyzer_ui'):
    try:
        settings_box = widgets.VBox([
            widgets.HTML("<h3>General Settings</h3>"),
            decimal_places_box
        ])
        display(settings_box)

        display(dynamic_module.create_analyzer_ui(
            voltage_source_config=voltage_source_config,
            edges=edges,
            decimal_places=decimal_places_box.value
        ))
    except Exception as e:
        print(f"✗ Execution Error: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"✗ Error: No 'create_analyzer_ui' function. Available: {dir(dynamic_module)}")
