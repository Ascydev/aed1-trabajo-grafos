from pathlib import Path
import urllib.request
import tarfile
import gzip
import shutil

# Directorio de destino
DATA_DIR = Path("./data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://snap.stanford.edu/data/"

# Archivo comprimido -> carpeta o archivo esperado tras descomprimir
FILES = {
    #"twitter.tar.gz": DATA_DIR / "twitter",
    "twitter_combined.txt.gz": DATA_DIR / "twitter_combined.txt",
}


def download_file(filename):
    url = BASE_URL + filename
    destination = DATA_DIR / filename

    if destination.exists():
        print(f"[SKIP] {filename} ya existe.")
        return destination

    print(f"[DESCARGANDO] {filename}")

    urllib.request.urlretrieve(url, destination)

    print(f"[OK] Descargado: {destination}")
    return destination


def extract_file(filepath):
    print(f"[EXTRAYENDO] {filepath.name}")

    if filepath.name.endswith(".tar.gz"):
        with tarfile.open(filepath, "r:gz") as tar:
            tar.extractall(
                path=DATA_DIR,
                filter="data"
            )

    elif filepath.name.endswith(".gz"):
        destination = filepath.with_suffix("")

        with gzip.open(filepath, "rb") as source:
            with open(destination, "wb") as target:
                shutil.copyfileobj(source, target)

    filepath.unlink()

    print(f"[OK] Descomprimido: {filepath.name}")


def main():
    print("DESCARGANDO DATASET\n(Las descargas pueden tomar algo de tiempo)")

    for filename, extracted_path in FILES.items():
        if extracted_path.exists():
            print(f"[SKIP] {extracted_path} ya existe. Se omite descarga y extracción.")
            continue

        filepath = download_file(filename)
        extract_file(filepath)

    print("FIN DE DESCARGA")


if __name__ == "__main__":
    main()