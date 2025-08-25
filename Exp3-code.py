import requests
import sys
from IPython.display import display
import ipywidgets as widgets

so_url = "https://github.com/Lab2Phys/module_kvlkcl_inverse/raw/refs/heads/main/module_kvlkcl_inverse.so"
so_filename = "module_kvlkcl_inverse.so"

try:
    response = requests.get(so_url)
    response.raise_for_status()  # This will raise an HTTPError if the download failed
    open(so_filename, "wb").write(response.content)
    print("Download successful.")
except requests.exceptions.RequestException as e:
    print(f"❌ Error downloading the .so file: {e}")
    exit()

sys.path.append('.')

try:
    import module_kvlkcl_inverse
    create_analyzer_ui = module_kvlkcl_inverse.create_analyzer_ui
    print("Module imported successfully.")
except ImportError as e:
    print(f"❌ Error importing the module: {e}")
    print("Please check if the .so file is valid and correctly compiled for this environment.")
    exit()

decimal_places_box = widgets.IntText(value=4, description="Decimal Places (Box):", style={'description_width': 'initial'})
num_nodes = widgets.IntText(value=8, description='Number of Nodes:', style={'description_width': 'initial'})
num_loops = widgets.IntText(value=6, description='Number of Loops:', style={'description_width': 'initial'})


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

loops = [
    [1, 2, 4, 3],
    [1, 2, 5, 6],
    [3, 4, 7, 8],
    [2, 4, 7],
    [2, 5, 8, 7],
    [5, 6, 8]
]

settings_box = widgets.VBox([
    widgets.HTML("<h3>General Settings</h3>"),
    decimal_places_box,
    num_nodes,
    num_loops
])
display(settings_box)

display(create_analyzer_ui(
    n=num_loops.value,
    voltage_source_config=voltage_source_config,
    edges=edges,
    loops=loops,
    decimal_places=decimal_places_box.value,
    num_nodes=num_nodes.value
))
