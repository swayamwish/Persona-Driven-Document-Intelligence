import os
import subprocess

os.makedirs("local_deps", exist_ok=True)
os.makedirs("local_model", exist_ok=True)

# Packages for requirements.txt (and their sub-dependencies)
packages = [
    "sentence-transformers==2.7.0",
   "torch==2.3.1",
    "PyMuPDF==1.24.1",
    "numpy==1.26.4",
    "scikit-learn==1.5.0",
    "tqdm",  # required by sentence-transformers
    "scipy",  # required by scikit-learn
]

# Download all wheels
for pkg in packages:
    subprocess.run([
        "pip", "download", "--only-binary=:all:",
        "--platform", "manylinux2014_x86_64",
        "--python-version", "3.9", "--implementation", "cp",
        "--abi", "cp39", "--no-deps", "-d", "local_deps", pkg
    ])

# Save model manually
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
model.save('local_model')
