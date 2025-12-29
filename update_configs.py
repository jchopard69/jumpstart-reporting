#!/usr/bin/env python3
"""
Met à jour les configs pour utiliser les nouveaux templates générés
"""

import json
import glob
import os

print("🔧 Mise à jour des configurations...\n")

config_files = glob.glob("configs/*.json")

if not config_files:
    print("❌ Aucun fichier de config trouvé dans configs/")
    exit(1)

for config_file in config_files:
    try:
        # Lire le config
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Récupérer l'ancien template
        old_template = config.get("template", "")
        
        if not old_template:
            print(f"⚠️  {config_file} : Pas de template défini")
            continue
        
        # Créer le nouveau nom avec -generated
        if "-generated" not in old_template:
            # Extraire le nom de base
            base_name = old_template.replace("templates/", "").replace(".pptx", "")
            new_template = f"templates/{base_name}-generated.pptx"
            
            # Mettre à jour
            config["template"] = new_template
            
            # Sauvegarder
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print(f"✅ {os.path.basename(config_file)}")
            print(f"   Ancien : {old_template}")
            print(f"   Nouveau : {new_template}\n")
        else:
            print(f"✓  {os.path.basename(config_file)} : Déjà à jour\n")
    
    except Exception as e:
        print(f"❌ Erreur avec {config_file} : {e}\n")

print("✅ Mise à jour terminée !")
print("\n💡 Vérification des templates générés...")

# Vérifier que les templates existent
for config_file in config_files:
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    template_path = config.get("template", "")
    if template_path and os.path.exists(template_path):
        print(f"✅ {os.path.basename(template_path)} existe")
    elif template_path:
        print(f"⚠️  {os.path.basename(template_path)} MANQUANT - Vous devez le générer !")
    else:
        print(f"❌ {os.path.basename(config_file)} : Pas de template défini")

