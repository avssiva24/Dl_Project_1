# Pothole Lab - Version 1: Perceptron (OR, AND, XOR)

1. `pip install -r requirements.txt`
2. `python app.py`, then open http://127.0.0.1:5000
3. Home page: paste the folder where you extracted the Kaggle dataset and press Save path.
4. Outputs are generated automatically in the background (no Run button). Click any model on the left to see its output, graphs and images.

Outputs are saved in `outputs/` and reused on the next start. Delete that folder to regenerate everything.
Only 2000 images are used by default; set the `MAX_IMAGES` environment variable for more.

## Outputs appear without pressing Run
When `python app.py` starts it generates every model's output in the background and saves it in `outputs/`.
Click a model on the left to see the printed values and plots; pages still generating update by themselves.
Saved results are reused next time. To pre-generate (or refresh) without the website: `python generate_outputs.py`.
To regenerate everything, delete the folders inside `outputs/` (or save a new dataset path on the Home page).

## Dataset path is remembered
The folder is found automatically (Downloads/Desktop/Documents) or saved once from the Home page into
`~/.pothole_lab.json` (your user folder), so updating or re-extracting the project never asks again.
