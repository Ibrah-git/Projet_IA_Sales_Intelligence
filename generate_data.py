import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# 1. CONNEXION
conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Récupération des produits existants
products = pd.read_sql("SELECT id, price FROM products", conn)
product_ids = products['id'].tolist()
product_map = products.set_index('id').to_dict('index')

# 2. PARAMÈTRES (On se concentre sur les 2 dernières années)
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2025, 12, 31)
NB_SALES = 50000 # Volume idéal pour la fluidité de ton interface Web

# 3. NETTOYAGE
print("🧹 Vidage de la table des ventes pour repartir à neuf...")
cursor.execute("DELETE FROM sales")
conn.commit()

# 4. GÉNÉRATION STRATÉGIQUE
sales_data = []
delta_days = (END_DATE - START_DATE).days

print(f"⏳ Création de {NB_SALES} ventes stratégiques (Storytelling 2024-2025)...")

for i in range(NB_SALES):
    # Choisir une date
    random_day = START_DATE + timedelta(days=random.randint(0, delta_days))
    month = random_day.month
    year = random_day.year
    
    # --- LOGIQUE MARKETING (Hauts et Bas) ---
    chance = 100
    
    # Saisonnalité forte
    if month == 12: chance += 60    # Explosion en Décembre (Fêtes)
    if month in [7, 8]: chance += 30 # Boost en été (Soldes)
    if month in [1, 2]: chance -= 40 # Creux après les fêtes
    
    # CROISSANCE ANNUELLE (Le point clé pour le client)
    # On veut que 2025 soit visuellement "meilleure" que 2024
    if year == 2025:
        chance += 25 
    
    # Test de probabilité pour varier le volume
    if random.randint(0, 100) > chance:
        continue # On saute cette vente pour créer les "creux" dans la courbe

    p_id = random.choice(product_ids)
    qty = random.randint(1, 5)
    unit_p = product_map[p_id]['price']
    
    # Ajout d'une petite variation de prix pour faire plus réel
    final_price = unit_p * random.uniform(0.95, 1.05) 

    sales_data.append((p_id, qty, round(final_price, 2), random_day.strftime('%Y-%m-%d %H:%M:%S')))

# 5. INSERTION FINALE
cursor.executemany("INSERT INTO sales (product_id, quantity, unit_price, sale_date) VALUES (?, ?, ?, ?)", sales_data)
conn.commit()
conn.close()

print(f"✅ Terminé ! {len(sales_data)} ventes réelles générées. Ta courbe va être magnifique !")