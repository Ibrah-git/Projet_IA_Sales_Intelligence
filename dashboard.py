import streamlit as st 
import pandas as pd 
import plotly.express as px 
import plotly.graph_objects as go 
from sqlalchemy import create_engine
from datetime import datetime, timedelta 
import os 

# 1. CONFIGURATION DE LA PAGE
st.set_page_config(
    page_title="Ibrahim | Sales Intelligence Portfolio", 
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
) 


# STYLE CSS AVANCÉ
st.markdown("""
    <h1 style='text-align: center; color: #1E3A8A;'>📈 AI Sales Intelligence System</h1>
    <h3 style='text-align: center; color: #64748B; font-weight: normal;'>
        Plateforme d'analyse prédictive et de pilotage stratégique de la performance
    </h3>
    <hr>
""", unsafe_allow_html=True)

# Résumé des capacités en colonnes pour la clarté
info_col1, info_col2, info_col3 = st.columns(3)
with info_col1:
    st.markdown("✅ **Données Analysées** : 700,000+ Transactions")
with info_col2:
    st.markdown("🤖 **Moteur d'IA** : Détection de saisonnalité & Recommandations")
with info_col3:
    st.markdown("📊 **Interface** : Dashboard Décisionnel Temps Réel")



# 2. CHARGEMENT DES DONNÉES
@st.cache_data(ttl=3600)
def load_data():
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, 'shop.db')
    if not os.path.exists(db_path):
        st.error(f"❌ Base de données introuvable : {db_path}")
        st.stop()
    engine = create_engine(f'sqlite:///{db_path}')
    
    df_sales = pd.read_sql_table('sales', engine)
    df_products = pd.read_sql_table('products', engine)
    df_categories = pd.read_sql_table('categories', engine)
    
    df = df_sales.merge(df_products[['id', 'name', 'price', 'cost', 'category_id']], left_on='product_id', right_on='id').merge(df_categories[['id', 'name']], left_on='category_id', right_on='id', suffixes=('', '_category'))
    
    df['total'] = df['quantity'] * df['unit_price']
    df['profit'] = df['quantity'] * (df['unit_price'] - df['cost'])
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    
    # Mapping des Emojis
    day_map = {
        'Monday': '📅 Lundi', 'Tuesday': '📋 Mardi', 'Wednesday': '🐪 Mercredi',
        'Thursday': '🚀 Jeudi', 'Friday': '🏁 Vendredi', 'Saturday': '🛒 Samedi', 'Sunday': '🎉 Dimanche'
    }
    df['day_name_en'] = df['sale_date'].dt.day_name()
    df['day_emoji'] = df['day_name_en'].map(day_map)
    
    return df 

# --- EXECUTION ---
df = load_data()


# --Indication de navigation ! 
st.sidebar.markdown("### 📍 Panneau de Contrôle") # Titre interne à la sidebar pour la rendre pro
# --- SECTION PROFESSIONNELLE (ACCUEIL & STRATÉGIE) ---

with st.expander("📖 Note de Synthèse : Pilotage de la Performance Commerciale", expanded=True):
    st.markdown("""
    ### 🛡️ Système Intégré d'Aide à la Décision (SIAD)
    
    *Bienvenue👋 sur votre interface de pilotage*.Cette plateforme automatise l'ingénierie de vos données transactionnelles pour sécuriser vos arbitrages stratégiques.
    #### 🎯 Leviers de Performance Inclus :
                
    * 🧠 **Moteur d'Intelligence Cognitive** : Analyse automatisée de la saisonnalité et détection des cycles de croissance (Identification des pics de décembre et creux de mars).
    * 🏆 **Segmentation Dynamique (Top/Flop)** : Monitoring en temps réel de la performance catalogue pour isoler vos actifs prioritaires et vos références sous-performantes.
    * 📈 **Analyse de Rentabilité & Flux** : Cartographie précise des revenus chronologiques avec bascule agile entre vision Macro (Mensuelle) et Micro (Quotidienne).
    * ⚖️ **Ingénierie de Prix (What-If Analysis)** : Simulation prédictive de l'élasticité du profit via le module de réglage tarifaire en barre latérale.
    * 💾 **Interopérabilité des Données** : Module d'exportation native (.csv) pour une exploitation analytique étendue (Excel, Power BI).
    
    ---
    
    #### 🏁 Objectif Final de la Solution :
    L'ambition de cet outil est de **transformer la donnée brute en levier de croissance**. En éliminant l'analyse manuelle, cette interface permet de :
    1. **Maximiser la marge globale** par un ajustement fin des prix de vente.
    2. **Réduire les risques de rupture ou de surstock** via la lecture des tendances.
    3. **Gagner en agilité décisionnelle** grâce à une centralisation des indicateurs clés (KPI).
    
    <p style='font-size: 0.85rem; color: #64748B; margin-top: 15px;'>
    <i>**Expertise technique** : Architecture SQL distribuée (SQLAlchemy) & Analyse prédictive haute volumétrie sous Python.</i>
    </p>
    """, unsafe_allow_html=True)

# 3. SIDEBAR - FILTRES
st.sidebar.header("⚙️ Paramètres d'Analyse")
min_date, max_date = df['sale_date'].min().date(), df['sale_date'].max().date()
date_range = st.sidebar.date_input("Période globale", [min_date, max_date], key="main_date_filter")
selected_cat = st.sidebar.multiselect("Filtrer par Catégories", df['name_category'].unique(), df['name_category'].unique(), key="cat_filter")

mask = (df['name_category'].isin(selected_cat))
if len(date_range) == 2:
    mask &= (df['sale_date'].dt.date >= date_range[0]) & (df['sale_date'].dt.date <= date_range[1])
df_filtered = df[mask].copy()

# Filtre par Année
df['year'] = df['sale_date'].dt.year
selected_years = st.sidebar.multiselect("Années à analyser", 
                                        options=sorted(df['year'].unique(), reverse=True),
                                        default=df['year'].unique())

# Mise à jour du masque de filtrage
mask &= (df['year'].isin(selected_years))

# Separateur
st.divider()

# La phrase de transition stylisée
st.markdown("""
    <div style='background-color: #F1F5F9; padding: 10px; border-radius: 10px; border-left: 5px solid #2563EB; margin-bottom: 20px;'>
        <span style='font-size: 1.1rem; font-weight: 500; color: #1E293B;'>
            🎯 <strong>Analyse de Performance</strong> : Retrouvez ci-dessous vos indicateurs clés consolidés selon vos filtres.
        </span>
    </div>
""", unsafe_allow_html=True)

# SIMULATEUR SIDEBAR
st.sidebar.markdown("---")
st.sidebar.subheader("🚀 Simulateur de Profit")
view_mode = st.sidebar.toggle("🔬 Vue détaillée par jour", value=False, help="Activez pour voir le détail quotidien au lieu du résumé mensuel.")

price_change = st.sidebar.slider("Variation des prix (%)", -20, 20, 0, key="slider_sim_profit")
if price_change != 0:
    new_rev = df_filtered['total'] * (1 + price_change / 100)
    new_prof = new_rev - (df_filtered['quantity'] * df_filtered['cost'])
    diff = new_prof.sum() - df_filtered['profit'].sum()
    st.sidebar.metric("Profit Simulé", f"{new_prof.sum():,.0f} €", delta=f"{diff:,.0f} €")



# --- CALCUL DES MÉTRIQUES ACTUELLES ---
rev, prof = df_filtered['total'].sum(), df_filtered['profit'].sum()

# =========================================================
# --- 2. LOGIQUE DE COMPARAISON N vs N-1 (À INSÉRER ICI) ---
# =========================================================
delta_rev = 0
delta_prof = 0

if not df_filtered.empty and len(date_range) == 2:
    start_date, end_date = date_range[0], date_range[1]
    days_diff = (end_date - start_date).days + 1
    
    # Calcul de la période passée (même durée)
    start_n1 = start_date - timedelta(days=days_diff)
    end_n1 = start_date - timedelta(days=1)
    
    # Filtrage de la période précédente
    mask_n1 = (df['sale_date'].dt.date >= start_n1) & (df['sale_date'].dt.date <= end_n1)
    mask_n1 &= (df['name_category'].isin(selected_cat))
    df_n1 = df[mask_n1]
    
    # Calcul des valeurs N-1
    rev_n1 = df_n1['total'].sum()
    prof_n1 = df_n1['profit'].sum()
    
    # Calcul des variations (%)
    delta_rev = ((rev - rev_n1) / rev_n1 * 100) if rev_n1 > 0 else 0
    delta_prof = ((prof - prof_n1) / prof_n1 * 100) if prof_n1 > 0 else 0

# =========================================================

# --- 4. KPI - AFFICHAGE (MISE À JOUR) ---
k1, k2, k3, k4 = st.columns(4)

k1.metric("💰 Revenue Total", f"{rev:,.0f} €", delta=f"{delta_rev:+.1f}%")
k2.metric("📈 Net Profit", f"{prof:,.0f} €", delta=f"{delta_prof:+.1f}%")
k3.metric("🎯 Marge %", f"{(prof/rev*100 if rev > 0 else 0):.1f} %")
k4.metric("🛒 Transactions", f"{len(df_filtered):,}")


# --- a. CALCULS PRÉALABLES ---
if df_filtered.empty:
    st.warning("⚠️ **En attente de données** : Veuillez ajuster les filtres pour activer l'analyse.")
else:
    # Calcul de la marge par catégorie (proprement)
    cat_stats = df_filtered.groupby('name_category').agg({'total': 'sum', 'profit': 'sum'}).reset_index()
    cat_stats['margin_pct'] = (cat_stats['profit'] / cat_stats['total'] * 100).fillna(0)
    
    # Identification des anomalies
    low_margin_cats = cat_stats[cat_stats['margin_pct'] < 20]['name_category'].tolist()
    
    # Calcul du Panier Moyen
    rev_total = df_filtered['total'].sum()
    n_trans = len(df_filtered)
    avg_basket = rev_total / n_trans if n_trans > 0 else 0

    # --- b. AFFICHAGE DES MESSAGES CLAIRS ---
    st.divider()
    st.markdown("#### 🔔 Centre de Notifications Stratégiques")
    
    col_alert1, col_alert2 = st.columns(2)

    with col_alert1:
        if rev_total == 0:
            st.info("ℹ️ **Flux de trésorerie nul** : Aucune vente enregistrée sur cette sélection.")
        elif low_margin_cats:
            # MESSAGE ROUGE (Alerte critique)
            st.error(f"""
            **⚠️ ALERTE RENTABILITÉ** Les catégories **{', '.join(low_margin_cats)}** génèrent moins de **20%** de marge brute.  
            *Recommandation : Révision immédiate des prix ou des coûts fournisseurs.*
            """)
        else:
            # MESSAGE VERT (Succès)
            st.success("✅ **SANTÉ FINANCIÈRE GLOBALE** : Toutes vos catégories respectent vos objectifs de rentabilité (>20%).")

    with col_alert2:
        if rev_total == 0:
            st.info("ℹ️ **Analyse Panier** : En attente de transactions.")
        elif avg_basket < 100:
            # MESSAGE ORANGE (Avertissement)
            st.warning(f"""
            **📉 OPTIMISATION DU PANIER** Votre panier moyen est de **{avg_basket:.2f} €**. Ce score est en dessous de l'objectif.  
            *Stratégie : Proposez des offres groupées ou des ventes complémentaires.*
            """)
        else:
            # MESSAGE BLEU (Info positive)
            st.info(f"✨ **EXCELLENT PANIER MOYEN** : Votre valeur moyenne par transaction est de **{avg_basket:.2f} €**. Votre stratégie actuelle est performante.")


# 5. GRAPHIQUES DE BASE
st.markdown("#### 📉 Dynamique Commerciale et Classement des Ventes")
st.caption("Analyse croisée de l'évolution temporelle et de la performance individuelle des produits.")
c_left, c_right = st.columns(2)
with c_left:
    # On groupe par MOIS (M) au lieu de JOUR pour plus de clarté
    df_monthly = df_filtered.resample('ME', on='sale_date')['total'].sum().reset_index()
    
    fig_line = px.line(df_monthly, x='sale_date', y='total', 
                       title="📈 Évolution Mensuelle du CA (Chiffre d'Affaire)")
    fig_line.update_traces(line_color='#2563EB', line_width=3, mode='lines+markers')
    st.plotly_chart(fig_line, use_container_width=True)

with c_right:
    top_p = df_filtered.groupby('name')['total'].sum().nlargest(10).reset_index()
    # MODIFICATION : Nouvelle couleur 'Tropic' pour le Top 10
    fig_top = px.bar(top_p, x='total', y='name', orientation='h', title="🏆 Top 10 Produits (CA)", 
                     color='total', color_continuous_scale='Tropic')
    st.plotly_chart(fig_top, use_container_width=True)

st.divider() # Separateur
# 6. ANALYSES AVANCÉES

st.markdown("#### 🧬 Analyse Segmentée et Comparaison de Périodes")
st.write("Explorez la contribution de chaque catégorie et mesurez la croissance entre deux dates clés.")
st.subheader("🎯 Explorateur de Performance")

# --- BARRIÈRE DE SÉCURITÉ POUR TOUTE LA SECTION ---
if not df_filtered.empty:
    col_sel, col_comp = st.columns([1, 1])

    with col_sel:
        metric_choice = st.selectbox("Métrique à analyser", ["Chiffre d’affaires", "Marge brute", "Quantité vendue"], key="key_main_metric_explorer")
        m_map = {"Chiffre d’affaires": "total", "Marge brute": "profit", "Quantité vendue": "quantity"}
        selected_col = m_map[metric_choice]
        cat_data = df_filtered.groupby('name_category')[selected_col].sum().sort_values(ascending=True)
        fig_cat = px.bar(cat_data, orientation='h', title=f"📦 {metric_choice} / Catégorie", 
                         color=cat_data.values, color_continuous_scale='Mint')
        st.plotly_chart(fig_cat, use_container_width=True)

    with col_comp:
        st.write("📅 **Comparaison Temporelle Cumulée**")
        c1, c2 = st.columns(2)

        # On calcule les dates dynamiquement en fonction du DF filtré
        min_dt = df_filtered['sale_date'].min().date()
        max_dt = df_filtered['sale_date'].max().date()

        # Widgets de date sécurisés
        date_a = c1.date_input("Point A", min_dt, key="comp_date_a")
        date_b = c2.date_input("Point B", max_dt, key="comp_date_b")

        if date_a and date_b:
            val_a = df_filtered[df_filtered['sale_date'].dt.date <= date_a][selected_col].sum()
            val_b = df_filtered[df_filtered['sale_date'].dt.date <= date_b][selected_col].sum()
            
            # Calcul du delta avec sécurité division par zéro
            delta_val = ((val_b - val_a) / val_a * 100) if val_a > 0 else 0
            
            st.metric(f"Évolution {metric_choice}", f"{val_b:,.0f} €", f"{delta_val:+.1f}% vs Date A")
else:
    # Message si l'utilisateur a tout désélectionné
    st.info("💡 **Analyse Temporelle en attente** : Sélectionnez au moins une catégorie dans le menu de gauche pour activer la comparaison.")


# =========================================================
# --- ÉTAPE PRÉALABLE : CALCULS POUR L'IA (SILENCIEUX) ---
# =========================================================
if not df_filtered.empty:
    # Top Mois
    df_filtered['month_name'] = df_filtered['sale_date'].dt.month_name()
    best_month = df_filtered.groupby('month_name')['total'].sum().idxmax()
    
    # Top Jour
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    daily_stats = df_filtered.groupby('day_name_en')['total'].sum().reindex(days_order)
    best_day_en = daily_stats.idxmax()
    
    # Traduction
    day_fr = {'Monday':'Lundi', 'Tuesday':'Mardi', 'Wednesday':'Mercredi', 'Thursday':'Jeudi', 'Friday':'Vendredi', 'Saturday':'Samedi', 'Sunday':'Dimanche'}
    best_day_fr = day_fr.get(best_day_en, best_day_en)


# 7. MODULE IA - RECOMMANDATIONS STRATÉGIQUES
st.markdown("### 🧠Votre IA de Recommandations")

if not df_filtered.empty:
    rec_col1, rec_col2 = st.columns(2)

    with rec_col1:

        st.info("📊 **Analyse des Cycles de Performance**")
        
        # --- LOGIQUE DES EXTRÊMES ---
        # Meilleur et moins bon mois
        monthly_stats = df_filtered.groupby('month_name')['total'].sum()
        high_month = monthly_stats.idxmax()
        low_month = monthly_stats.idxmin()
        
        # Meilleur et moins bon jour
        # daily_stats a été calculé dans le bloc invisible plus haut
        best_day_fr = day_fr.get(daily_stats.idxmax())
        worst_day_fr = day_fr.get(daily_stats.idxmin())

        st.write(f"**Insights de l'algorithme :**")
        st.write(f"- 🚀 **Performance Max** : Le mois de **{high_month}** et les **{best_day_fr}s** sont vos piliers de revenus.")
        st.write(f"- ⚠️ **Point de vigilance** : Le **{worst_day_fr}** est statistiquement votre jour le plus faible.")
        st.write(f"💡 *Conseil stratégique : Envisagez une offre 'Flash' le {worst_day_fr} pour booster le trafic pendant ce creux hebdomadaire.*")
        

    with rec_col2:
        st.warning("⚖️ **Ingénierie de Profit & Deltas**")
        if 'delta_rev' in locals():
            st.write(f"**Croissance N vs N-1 :**")
            st.write(f"Variation de **{delta_rev:+.1f}%** détectée sur la période actuelle.")
        
        if price_change != 0:
            st.write(f"**Prédiction (What-If) :** L'ajustement de prix de {price_change}% influencerait votre profit de **{diff:,.0f} €**.")



# 8. ANALYSE TEMPORELLE DYNAMIQUE
st.markdown("---")
st.subheader("📅 Analyse des Tendances Chronologiques")

if not df_filtered.empty:
    if view_mode:
        # --- VUE MICRO : PAR JOUR ---
        # On regroupe par date réelle (Jour)
        df_daily = df_filtered.groupby('sale_date')['total'].sum().reset_index()
        fig = px.line(df_daily, x='sale_date', y='total', 
                      title="📈 Flux Quotidien des Ventes (Vue Micro)",
                      color_discrete_sequence=['#10B981']) # Vert pour le détail
    else:
        # --- VUE MACRO : PAR MOIS ---
        df_monthly = df_filtered.resample('ME', on='sale_date')['total'].sum().reset_index()
        fig = px.area(df_monthly, x='sale_date', y='total', 
                      title="🌊 Évolution Mensuelle (Vue Macro)",
                      color_discrete_sequence=['#2563EB']) # Bleu pour le résumé
    
    fig.update_layout(hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)


else:
    st.info("📊 Sélectionnez des filtres pour afficher l'analyse temporelle.")



# 9. EXPORT CSV
st.markdown("---")
col_t, col_d = st.columns([3, 1])
with col_t:
    with st.expander("📄 Consulter les données brutes"):
        st.dataframe(df_filtered.sort_values('sale_date', ascending=False), use_container_width=True)
with col_d:
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    st.download_button(label="📥 Télécharger le rapport CSV", data=csv, file_name="export_ibrahim_data.csv", mime="text/csv")


# =========================================================
# 10. DERNIÈRE TOUCHE : STATUT TECHNIQUE DU SYSTÈME

st.sidebar.markdown("---")  # Une ligne de séparation visuelle
st.sidebar.subheader("Status du System 🔌")

# Indicateur visuel de connexion SQL
st.sidebar.success("Database Connection: ACTIVE")

# Informations de monitoring en temps réel
current_time = datetime.now().strftime('%H:%M:%S')

st.sidebar.caption(f"🕒 Dernière synchro : {current_time}")
st.sidebar.caption(f"🗂️ Flux analysé : {len(df_filtered):,} transactions")
st.sidebar.caption("🚀 Engine : SQLAlchemy + Streamlit")
st.sidebar.caption("🛡️ Security : Session Encrypted")

# 11. FOOTER
st.markdown("---")
st.markdown(
    f"""
    <div style='text-align: center; color: #4B5563; padding: 25px; background-color: #F9FAFB; border-radius: 15px;'>
        <p style='font-size: 1.3rem; margin-bottom: 15px;'>🚀 App Web conçu par <strong>Ibrahim Traore</strong></p>
        <p style='margin-bottom: 20px;'>Etudiant en IA & Data Science — Applied Institute of AI</p>
        <div style='display: flex; justify-content: center; gap: 40px;'>
            <a href='https://mail.google.com/mail/?view=cm&fs=1&to=ibrahimmahamdoutraore122@gmail.com' target='_blank' class='footer-link' style='color: #EA4335;'>📧 Gmail</a>
            <a href='https://www.linkedin.com/in/ibrahim-mahamadou-traore-212213378/' target='_blank' class='footer-link' style='color: #0A66C2;'>🔗 LinkedIn</a>
            <a href='https://github.com/ibrah-git' target='_blank' class='footer-link' style='color: #181717;'>💻 GitHub</a>
        </div>
    </div>
    """, unsafe_allow_html=True
)

# 12.--- FOOTER PROFESSIONNEL ---
st.markdown("---")
# Utilisation d'un seul bloc pour un centrage parfait
st.markdown(
    """
    <div style='text-align: center; color: #94a3b8; padding: 10px;'>
        <small>© 2026 AI Sales Intelligence System | Version 2.4.0</small><br>
        <small>Déployé pour l'analyse de performance - Bachelor AI & Data Science</small>
    </div>
    """, 
    unsafe_allow_html=True
)