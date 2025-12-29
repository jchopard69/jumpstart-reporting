import subprocess
import tempfile
import os
import platform

def find_libreoffice():
    """Trouve automatiquement le chemin de LibreOffice"""
    if platform.system() == "Darwin":  # macOS
        paths = [
            "/Applications/LibreOffice.app/Contents/MacOS/soffice",
            "/Applications/LibreOffice 7.app/Contents/MacOS/soffice",
            "/Applications/LibreOffice 24.app/Contents/MacOS/soffice",
        ]
        for path in paths:
            if os.path.exists(path):
                return path
    elif platform.system() == "Linux":
        return "soffice"
    elif platform.system() == "Windows":
        paths = [
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        ]
        for path in paths:
            if os.path.exists(path):
                return path
    
    raise FileNotFoundError(
        "LibreOffice non trouvé. Installez-le via : brew install --cask libreoffice"
    )

LIBREOFFICE = find_libreoffice()

def pptx_to_pdf(pptx_bytes: bytes, filename_base: str) -> bytes:
    """
    Convertit un PPTX en PDF via LibreOffice.
    Options optimisées pour préserver la mise en page.
    """
    with tempfile.TemporaryDirectory() as tmp:
        pptx_path = os.path.join(tmp, f"{filename_base}.pptx")
        pdf_path = os.path.join(tmp, f"{filename_base}.pdf")

        with open(pptx_path, "wb") as f:
            f.write(pptx_bytes)

        cmd = [
            LIBREOFFICE,
            "--headless",
            "--invisible",
            "--nodefault",
            "--nofirststartwizard",
            "--nolockcheck",
            "--nologo",
            "--norestore",
            "--convert-to", "pdf:impress_pdf_Export",
            "--outdir", tmp,
            pptx_path
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode != 0:
            error_msg = f"LibreOffice a échoué (code {result.returncode})"
            if result.stderr:
                error_msg += f"\nErreur: {result.stderr}"
            raise subprocess.CalledProcessError(result.returncode, cmd, error_msg)

        if not os.path.exists(pdf_path):
            raise RuntimeError(
                f"PDF non généré.\n"
                f"Sortie: {result.stdout}\n"
                f"Erreur: {result.stderr}"
            )

        with open(pdf_path, "rb") as f:
            return f.read()
