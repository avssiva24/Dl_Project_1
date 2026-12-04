import json, os, queue, shutil, subprocess, sys, threading
from pathlib import Path

import datapath
from flask import Flask, jsonify, render_template, send_from_directory

ROOT = Path(__file__).parent
OUT = ROOT / "outputs"
SCRIPTS = ROOT / "scripts"
app = Flask(__name__)

DATASET_URL = "https://www.kaggle.com/datasets/atulyakumar98/pothole-detection-dataset"

PAGES = [
    {"id": "home", "group": "Home", "name": "Home", "title": "Pothole Detection with Neural Networks",
     "description": "This project builds up from a single perceptron to modern CNNs, and applies the "
                    "later models to classify road images as pothole or normal road. Pick a model on "
                    "the left and press Run to see its printed output, graphs and images.",
     "scripts": []},
    {"id": "or", "group": "Version 1: Perceptron", "name": "Perceptron OR", "title": "Perceptron: OR gate",
     "description": "A single perceptron with fixed weights, then one that learns the OR gate. The plot shows the decision boundary.",
     "scripts": ["perceptron_or.py"]},
    {"id": "and", "group": "Version 1: Perceptron", "name": "Perceptron AND", "title": "Perceptron: AND gate",
     "description": "Fixed-weight and learned perceptron for the AND gate, with its decision boundary.",
     "scripts": ["perceptron_and.py"]},
    {"id": "xor", "group": "Version 1: Perceptron", "name": "MLP - XOR", "title": "Multilayer perceptron: XOR",
     "description": "XOR cannot be separated by one line, so a hidden layer is needed. Shows the loss curve and the learned decision surface.",
     "scripts": ["mlp_xor.py"]},
    {"id": "explore", "group": "Version 2: ANN", "name": "Data explorer", "title": "Data explorer",
     "description": "Class balance, sample images, image sizes, a pixel heatmap, normalization check and parameter counts for the pothole dataset.",
     "scripts": ["data_explorer.py"]},
    {"id": "ann", "group": "Version 2: ANN", "name": "ANN", "title": "ANN (MLP) on pothole images",
     "description": "Fully connected network on flattened 64x64 grayscale images. Training curves, confusion matrix and sample predictions.",
     "scripts": ["ann.py"]},
    {"id": "cnn", "group": "Version 3: CNN", "name": "CNN", "title": "CNN from scratch",
     "description": "Three convolution blocks trained from scratch on 64x64 images.",
     "scripts": ["cnn.py"]},
    {"id": "resnet", "group": "Version 3: CNN", "name": "ResNet", "title": "ResNet-18 (transfer learning)",
     "description": "Pretrained ResNet-18 with a frozen backbone and a new classifier layer. First run downloads weights.",
     "scripts": ["resnet.py"]},
    {"id": "efficientnet", "group": "Version 3: CNN", "name": "EfficientNet", "title": "EfficientNet-B0 (transfer learning)",
     "description": "Pretrained EfficientNet-B0 with a frozen backbone and a new classifier layer.",
     "scripts": ["efficientnet.py"]},
    {"id": "convnext", "group": "Version 3: CNN", "name": "ConvNeXt", "title": "ConvNeXt-Tiny (transfer learning)",
     "description": "Pretrained ConvNeXt-Tiny with a frozen backbone and a new classifier layer.",
     "scripts": ["convnext.py"]},
]
# Show only pages whose script files exist (so each git version shows just its own models)
PAGES = [p for p in PAGES if all((SCRIPTS / name).exists() for name in p["scripts"])]
BY_ID = {p["id"]: p for p in PAGES}
jobs = {}
todo = queue.Queue()
DATASET_FREE = {"or", "and", "xor"}   # these pages do not need the dataset


def images_for(pid):
    folder = OUT / pid
    if not folder.exists():
        return []
    return [f"/outputs/{pid}/{f.name}?v={int(f.stat().st_mtime)}" for f in sorted(folder.glob("*.png"))]


def load_cached(pid):
    status = OUT / pid / "status.txt"
    if status.exists() and status.read_text().strip() == "done":
        return {"state": "done", "log": (OUT / pid / "log.txt").read_text(encoding="utf-8")}
    return None


def enqueue(pid):
    jobs[pid] = {"state": "queued", "log": ""}
    todo.put(pid)


def run_job(pid):
    job = jobs[pid]
    job["state"], job["log"] = "running", ""
    folder = OUT / pid
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8", MPLBACKEND="Agg")
    failed = False
    for i, name in enumerate(BY_ID[pid]["scripts"]):
        job["log"] += f"$ python {name}\n"
        proc = subprocess.Popen(
            [sys.executable, str(ROOT / "runner.py"), str(SCRIPTS / name), str(folder), f"fig{i}"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
            errors="replace", cwd=ROOT, env=env)
        for line in proc.stdout:
            job["log"] += line
        if proc.wait() != 0:
            failed = True
            break
    (folder / "log.txt").write_text(job["log"], encoding="utf-8")
    (folder / "status.txt").write_text("failed" if failed else "done")
    job["state"] = "failed" if failed else "done"


def worker():
    while True:
        pid = todo.get()
        try:
            run_job(pid)
        except Exception as exc:
            jobs[pid]["state"] = "failed"
            jobs[pid]["log"] += f"\n{exc}"


def start_all():
    """Generate every page's output in the background; finished pages are reused from disk."""
    for p in PAGES:
        if not p["scripts"]:
            continue
        cached = load_cached(p["id"])
        if cached:
            jobs[p["id"]] = cached
        else:
            enqueue(p["id"])
    threading.Thread(target=worker, daemon=True).start()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/pages")
def pages():
    return jsonify({"pages": PAGES, "dataset_url": DATASET_URL})


IMG_EXTS = datapath.EXTS


@app.route("/api/config", methods=["GET", "POST"])
def config():
    from flask import request
    if request.method == "POST":
        path = (request.get_json(silent=True) or {}).get("dataset_path", "").strip().strip('"')
        folder = Path(path)
        if not folder.is_dir():
            return jsonify(ok=False, message=f"Folder not found: {path}"), 400
        n = datapath.count_images(folder)
        if n == 0:
            return jsonify(ok=False, message="No images found in that folder."), 400
        datapath.save_path(path)
        for p in PAGES:
            if p["scripts"] and p["id"] not in DATASET_FREE:
                shutil.rmtree(OUT / p["id"], ignore_errors=True)
                enqueue(p["id"])
        return jsonify(ok=True, message=f"Saved for good. Found {n} images. Outputs are regenerating.", dataset_path=path)
    folder = datapath.get_dataset_dir()
    n = datapath.count_images(folder) if folder.is_dir() else 0
    return jsonify(dataset_path=str(folder), images=n)


@app.route("/api/status/<pid>")
def status(pid):
    job = jobs.get(pid, {"state": "queued", "log": ""})
    return jsonify(state=job["state"], log=job["log"], images=images_for(pid))


@app.route("/outputs/<pid>/<path:filename>")
def output_file(pid, filename):
    return send_from_directory(OUT / pid, filename)


if __name__ == "__main__":
    print("Dataset folder in use:", datapath.get_dataset_dir())
    start_all()
    app.run(debug=False, port=5000)
