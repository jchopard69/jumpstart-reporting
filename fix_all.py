#!/usr/bin/env python3
"""
Script de correction automatique pour JumpStart Reporting
Corrige tous les problèmes identifiés et optimise l'export PDF
"""

import os
import glob
import shutil
from datetime import datetime

# Couleurs pour le terminal
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def log_success(msg):
    print(f"{GREEN}✅ {msg}{RESET}")

def log_error(msg):
    print(f"{RED}❌ {msg}{RESET}")

def log_info(msg):
    print(f"{BLUE}ℹ️  {msg}{RESET}")

def log_warning(msg):
    print(f"{YELLOW}⚠️  {msg}{RESET}")

def backup_file(filepath):
    """Crée un backup avec timestamp"""
    if os.path.exists(filepath):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{filepath}.backup_{timestamp}"
        shutil.copy2(filepath, backup_path)
        log_info(f"Backup créé: {backup_path}")

def fix_encoding(content):
    """Corrige tous les problèmes d'encodage"""
    replacements = {
        'Ã©': 'é', 'Ã¨': 'è', 'Ã ': 'à', 'Ã´': 'ô', 'Ã§': 'ç',
        'â€"': '—', 'â€™': "'", 'Ã‰': 'É', 'Ãª': 'ê', 'Ã®': 'î',
        'Ã¯': 'ï', 'Ã»': 'û', 'Ã¼': 'ü', 'â¬‡ï¸': '⬇️', 'ðŸš€': '🚀',
        'ðŸ"„': '📄', 'â€œ': '"', 'â€': '"', 'Ã‚': 'Â', 'Ã': 'Ê'
    }
    
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    return content

def create_improved_io_utils():
    """Crée le fichier io_utils.py amélioré"""
    return '''import pandas as pd

def read_csv(uploaded_file) -> pd.DataFrame:
    df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
    df.columns = [str(c).strip().lower() for c in df.columns]
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.sort_values("date")
    return df

def num(series):
    return pd.to_numeric(series, errors="coerce").fillna(0)

def sum_col(df: pd.DataFrame, col: str) -> float:
    return float(num(df[col]).sum()) if col in df.columns else 0.0

def last_col(df: pd.DataFrame, col: str) -> float:
    if col not in df.columns or len(df) == 0:
        return 0.0
    return float(num(df[col]).iloc[-1])

def pct_change(prev: float, cur: float):
    if prev == 0:
        return None
    return (cur - prev) / prev * 100.0

def fmt_int(x):
    """
    Formatage cohérent des nombres (format français)
    - Espaces pour les milliers
    - K pour milliers, M pour millions
    """
    try:
        x = float(x)
    except Exception:
        return str(x)
    
    if abs(x) >= 1_000_000:
        formatted = f"{x/1_000_000:.1f}M"
        return formatted.replace(".0M", "M")
    
    if abs(x) >= 10_000:
        return f"{int(round(x/1_000))}K"
    
    if abs(x) >= 1_000:
        formatted = f"{x/1_000:.1f}K"
        return formatted.replace(".0K", "K")
    
    return f"{int(round(x)):,}".replace(",", " ")

def fmt_pct(x):
    """Formatage cohérent des pourcentages avec signe"""
    if x is None:
        return "—"
    
    if abs(x - round(x)) < 0.1:
        formatted = f"{int(round(x))}%"
    else:
        formatted = f"{x:.1f}%"
    
    if x > 0:
        formatted = "+" + formatted
    
    return formatted

def fmt_delta(delta: float | str):
    """Formatage pour les deltas d'abonnés"""
    if delta == "—" or delta is None:
        return "—"
    
    try:
        delta = float(delta)
        if delta > 0:
            return f"+{fmt_int(delta)}"
        elif delta < 0:
            return f"-{fmt_int(abs(delta))}"
        else:
            return "0"
    except:
        return str(delta)
'''

def create_improved_pdf_export():
    """Crée le fichier pdf_export.py amélioré"""
    return '''import subprocess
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
            r"C:\\Program Files\\LibreOffice\\program\\soffice.exe",
            r"C:\\Program Files (x86)\\LibreOffice\\program\\soffice.exe",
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
                error_msg += f"\\nErreur: {result.stderr}"
            raise subprocess.CalledProcessError(result.returncode, cmd, error_msg)

        if not os.path.exists(pdf_path):
            raise RuntimeError(
                f"PDF non généré.\\n"
                f"Sortie: {result.stdout}\\n"
                f"Erreur: {result.stderr}"
            )

        with open(pdf_path, "rb") as f:
            return f.read()
'''

def create_improved_vista_metrics():
    """Crée le fichier vista_metrics.py amélioré"""
    return '''from .io_utils import sum_col, last_col, pct_change, fmt_int, fmt_pct, fmt_delta

def _first_sum(df, candidates):
    for c in candidates:
        if c in df.columns:
            return sum_col(df, c)
    return 0.0

def compute_profile_month(df) -> dict:
    interactions = sum_col(df, "engagement") if "engagement" in df.columns else sum_col(df, "interactions")
    views = _first_sum(df, ["views", "video views", "video_views", "post views", "post_views", "total views", "total_views"])
    profile_visits = _first_sum(df, ["visits", "profile_visits", "profile visits", "profile_visits_total", "profile visits total"])
    page_views = _first_sum(df, ["page_views", "page views", "pageviews"])
    reach = _first_sum(df, ["reach", "accounts reached", "accounts_reached", "comptes touchés", "comptes_touches"])

    return {
        "followers": last_col(df, "followers"),
        "posts": sum_col(df, "posts"),
        "impressions": sum_col(df, "impressions"),
        "interactions": interactions,
        "views": views,
        "profile_visits": profile_visits,
        "page_views": page_views,
        "reach": reach
    }

def compute_deltas(cur: dict, prev: dict | None) -> dict:
    if prev is None:
        return {
            "followers_delta": "—",
            "impressions_delta_pct": "—",
            "interactions_delta_pct": "—",
            "views_delta_pct": "—",
            "page_views_delta_pct": "—",
            "reach_delta_pct": "—",
        }

    def g(d, key, default=0.0):
        return float(d.get(key, default)) if isinstance(d, dict) else default

    followers_delta_raw = g(cur, "followers") - g(prev, "followers")
    
    return {
        "followers_delta": fmt_delta(followers_delta_raw),
        "impressions_delta_pct": fmt_pct(pct_change(g(prev, "impressions"), g(cur, "impressions"))),
        "interactions_delta_pct": fmt_pct(pct_change(g(prev, "interactions"), g(cur, "interactions"))),
        "views_delta_pct": fmt_pct(pct_change(g(prev, "views"), g(cur, "views"))),
        "page_views_delta_pct": fmt_pct(pct_change(g(prev, "page_views"), g(cur, "page_views"))),
        "reach_delta_pct": fmt_pct(pct_change(g(prev, "reach"), g(cur, "reach"))),
    }
'''

def fix_app_py():
    """Corrige le fichier app.py"""
    filepath = "app.py"
    
    if not os.path.exists(filepath):
        log_error(f"{filepath} introuvable")
        return False
    
    backup_file(filepath)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Correction encodage
    content = fix_encoding(content)
    
    # Trouver la position où insérer le nouveau code
    pattern = "out_pptx = generate_pptx(template_path, mapping, image_bytes)"
    
    if pattern in content:
        # Supprimer tout après cette ligne
        pos = content.find(pattern)
        end_of_line = content.find('\n', pos)
        content = content[:end_of_line + 1]
        
        # Ajouter le nouveau code
        new_code = '''
    filename_base = (f"{config.get('label','Report')} - Rapport stats - {period_label or 'periode'}").replace("/", "-")

    st.success("✅ PPTX généré avec succès!")
    
    # Toujours proposer le téléchargement PPTX
    st.download_button(
        "⬇️ Télécharger le PPTX",
        data=out_pptx,
        file_name=filename_base + ".pptx",
        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )

    # Export PDF optionnel
    if export_pdf:
        st.info("🔄 Génération du PDF en cours...")
        try:
            out_pdf = pptx_to_pdf(out_pptx, filename_base)
            st.success("✅ PDF généré avec succès!")
            st.download_button(
                "⬇️ Télécharger le PDF",
                data=out_pdf,
                file_name=filename_base + ".pdf",
                mime="application/pdf"
            )
        except FileNotFoundError as e:
            st.error("❌ LibreOffice introuvable")
            st.code(str(e))
            st.info("💡 Installez LibreOffice : brew install --cask libreoffice")
        except subprocess.CalledProcessError as e:
            st.error("❌ Erreur lors de la conversion PDF")
            st.code(f"Code de retour: {e.returncode}")
            st.info("💡 Vérifiez que les polices (Sofia Pro) sont installées.")
        except Exception as e:
            st.error(f"❌ Erreur inattendue lors de l'export PDF")
            st.code(str(e))
            st.info("💡 Le PPTX est disponible ci-dessus. Vous pouvez le convertir manuellement.")
'''
        content += new_code
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        log_success(f"{filepath} corrigé")
        return True
    else:
        log_error(f"Pattern non trouvé dans {filepath}")
        return False

def main():
    print(f"{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}🚀 JumpStart Reporting - Script de correction automatique{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    # Vérifier qu'on est dans le bon dossier
    if not os.path.exists("app.py"):
        log_error("app.py introuvable. Êtes-vous dans le bon dossier ?")
        log_info("Naviguez vers : cd ~/Downloads/jumpstart-reporting")
        return
    
    log_info("Démarrage des corrections...\n")
    
    # 1. Corriger l'encodage de tous les fichiers Python
    log_info("📝 Correction de l'encodage...")
    python_files = ["app.py"] + glob.glob("engine/*.py") + glob.glob("configs/*.json")
    
    for filepath in python_files:
        if os.path.exists(filepath):
            backup_file(filepath)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            content = fix_encoding(content)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            log_success(f"Encodage corrigé: {filepath}")
    
    print()
    
    # 2. Créer les fichiers améliorés
    log_info("🔧 Création des fichiers améliorés...")
    
    # io_utils.py
    filepath = "engine/io_utils.py"
    backup_file(filepath)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(create_improved_io_utils())
    log_success("engine/io_utils.py amélioré")
    
    # pdf_export.py
    filepath = "engine/pdf_export.py"
    backup_file(filepath)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(create_improved_pdf_export())
    log_success("engine/pdf_export.py amélioré")
    
    # vista_metrics.py
    filepath = "engine/vista_metrics.py"
    backup_file(filepath)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(create_improved_vista_metrics())
    log_success("engine/vista_metrics.py amélioré")
    
    print()
    
    # 3. Corriger app.py
    log_info("🔧 Correction de app.py...")
    fix_app_py()
    
    print()
    
    # 4. Vérifications
    log_info("🔍 Vérifications...")
    
    # Vérifier LibreOffice
    libreoffice_paths = [
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        "/usr/local/bin/soffice"
    ]
    
    libreoffice_found = False
    for path in libreoffice_paths:
        if os.path.exists(path):
            log_success(f"LibreOffice trouvé: {path}")
            libreoffice_found = True
            break
    
    if not libreoffice_found:
        log_warning("LibreOffice non trouvé. Export PDF désactivé.")
        log_info("Installez-le: brew install --cask libreoffice")
    
    # Vérifier Sofia Pro
    import subprocess
    result = subprocess.run(["fc-list"], capture_output=True, text=True)
    if "Sofia" in result.stdout or "sofia" in result.stdout:
        log_success("Police Sofia Pro trouvée")
    else:
        log_warning("Police Sofia Pro non trouvée")
        log_info("Installez-la ou embedez-la dans vos templates PPTX")
    
    print()
    
    # 5. Résumé
    print(f"{GREEN}{'='*60}{RESET}")
    print(f"{GREEN}✅ Corrections terminées avec succès !{RESET}")
    print(f"{GREEN}{'='*60}{RESET}\n")
    
    print(f"{BLUE}📋 Prochaines étapes :{RESET}")
    print(f"  1. Vérifiez vos templates PPTX (polices embedées)")
    print(f"  2. Lancez l'application : streamlit run app.py")
    print(f"  3. Testez avec un client (Waltefaugle recommandé)")
    print(f"  4. Vérifiez la qualité du PDF généré\n")
    
    print(f"{YELLOW}💡 Conseils pour de meilleurs PDF :{RESET}")
    print(f"  • Embedez Sofia Pro dans vos templates PPTX")
    print(f"  • Évitez les effets complexes (ombres, transparences)")
    print(f"  • Utilisez des images PNG haute résolution (300 DPI)")
    print(f"  • Créez les graphiques directement dans PowerPoint\n")
    
    log_info("Les backups sont dans le même dossier avec extension .backup_YYYYMMDD_HHMMSS")

if __name__ == "__main__":
    main()
