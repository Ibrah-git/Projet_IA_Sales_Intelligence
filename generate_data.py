# """ Ce fichier a ete creer pour ajouter des donné suplementaire a la base de donner existante deja"""
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# 1. CONNEXION
conn = sqlite3.connect('shop.db')
cursor = conn.cursor()

# Récupération des produits
products = pd.read_sql("SELECT id, price, cost FROM products", conn)
product_ids = products['id'].tolist()
product_map = products.set_index('id').to_dict('index')

# 2. PARAMÈTRES
START_DATE = datetime(2018, 1, 1)
END_DATE = datetime(2026, 4, 1)
NB_SALES = 700000 

# 3. NETTOYAGE (Pour repartir sur une base propre)
print("🧹 Suppression des anciennes ventes...")
cursor.execute("DELETE FROM sales")
conn.commit()

# 4. GÉNÉRATION AVEC SAISONNALITÉ
sales_data = []
delta_days = (END_DATE - START_DATE).days

print(f"⏳ Génération de {NB_SALES} ventes (Saisonnalité activée)...")

for i in range(NB_SALES):
    # Choisir une date aléatoire
    random_day = START_DATE + timedelta(days=random.randint(0, delta_days))
    
    # --- LOGIQUE DE SAISONNALITÉ ---
    month = random_day.month
    weekday = random_day.weekday() # 5 = Samedi, 6 = Dimanche
    
    # On définit une probabilité de "garder" cette vente ou d'en générer une autre
    # Si c'est Décembre (12), on booste. Si c'est Mars (3) ou Avril (4), on réduit.
    chance = 100
    if month == 12: chance += 50  # +50% en Décembre
    if month in [3, 4]: chance -= 30 # -30% en Mars/Avril
    if weekday == 5: chance += 40  # +40% le Samedi
    
    # Si le test de chance échoue, on ajuste la quantité ou on saute parfois
    if random.randint(0, 100) > chance:
        if random.random() > 0.5: # 50% de chance de quand même vendre mais moins
            qty = random.randint(1, 2)
        else:
            continue # On ignore cette itération pour simuler moins de ventes
    else:
        qty = random.randint(1, 10) # Grosses ventes pendant les périodes fortes

    p_id = random.choice(product_ids)
    unit_p = product_map[p_id]['price']
    
    sales_data.append((p_id, qty, unit_p, random_day.strftime('%Y-%m-%d %H:%M:%S')))

    # Pour ne pas saturer la mémoire vive, on insère par blocs de 100 000
    if len(sales_data) >= 100000:
        cursor.executemany("INSERT INTO sales (product_id, quantity, unit_price, sale_date) VALUES (?, ?, ?, ?)", sales_data)
        conn.commit()
        sales_data = []
        print(f"--- {i+1} lignes insérées ---")

# Insertion du reste
if sales_data:
    cursor.executemany("INSERT INTO sales (product_id, quantity, unit_price, sale_date) VALUES (?, ?, ?, ?)", sales_data)
    conn.commit()

conn.close()
print("✅ Mission accomplie : 700 000 ventes générées avec succès !")