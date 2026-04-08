""" Application Streamlit """

import streamlit as st 
import pandas as pd 
import plotly.express as px 
import plotly.graph_objects as go 
from sqlalchemy import create_engine
from datetime import datetime , timedelta 
import os 

# Configuration de la page 
st.set_page_config(
    page_title="Dashboard Ventes Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
) 

# Style CSS personnalisé 

st.markdown("""
<style>
.main-header {
font-size: 2.5rem;
color: #1f77b4;
text-align: center;
padding: 1rem;
}
.metric-card {
background-color: #f0f2f6;
border-radius: 10px;
padding: 1rem;
text-align: center;
}
</style>
""", unsafe_allow_html=True)


# Cache des donnes 
@st.cache_data(ttl=3600)
def load_data():
    """Charge ey prepare les données"""
    basedir = os.path.abspath(os.path.dirname(__file__))
    print(os.path.join(basedir, 'shop.db'))
    engine=create_engine(r'sqlite:///' + os.path.join(basedir, 'shop.db'))

    # Chargement 
    df_sales = pd.read_sql_table('sales',engine)
    df_products = pd.read_sql_table('products',engine)
    df_categories = pd.read_sql_table('categories',engine)

    # Jointure et enrechissement 
    df = df_sales.merge(
        df_products[['id','name','price','cost','category_id']],
        left_on='product_id',
        right_on='id'
    ).merge(
        df_categories[['id','name']],
        left_on='category_id',
        right_on='id',
        suffixes=('','_category')
    )

    # Calculs
    df['total'] = df['quantity'] * df['unit_price']
    df['profit'] = df['quantity'] * (df['unit_price'] - df['cost'])
    df['margin'] = (df['unit_price'] - df['cost']) / df['unit_price'] * 100
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df['month'] = df['sale_date'].dt.strftime('%Y-%m')
    df['day_of_week'] = df['sale_date'].dt.day_name()

    return df 

def add_custom_features(df_input):
    st.markdown("---")
    st.subheader("🎯 Analyses Personnalisées")

    col_sel, col_comp = st.columns([1, 1])

    with col_sel:
        metric = st.selectbox(
            "Choisir la métrique à visualiser",
            ["Chiffre d’affaires", "Marge brute", "Quantité vendue"],
            key="metric_selector"
        ) 

        metric_map = {
            "Chiffre d’affaires": "total",
            "Marge brute": "profit",
            "Quantité vendue": "quantity"
        }
        selected_col = metric_map[metric]

        # On groupe par nom nom de categorie(name_category)
        cat_data = df_input.groupby('name_category')[selected_col].sum().sort_values(ascending=True)

        fig_cat = px.bar(
            cat_data,
            orientation='h',
            title=f"{metric} par catégorie",
            labels={'value': metric, 'name_category': 'Catégorie'},
            color_discrete_sequence=['#1f77b4']
        )
        st.plotly_chart(fig_cat, use_container_width=True)
        

    with col_comp:
        st.subheader("📅 Comparaison Temporelle")
        min_d = df_input['sale_date'].min().date()
        max_d = df_input['sale_date'].max().date()
        
        c1, c2 = st.columns(2)
        with c1:
            date1 = st.date_input("Date référence 1", min_d)
        with c2:
            date2 = st.date_input("Date référence 2", max_d)
            
        if date1 and date2:
            val1 = df_input[df_input['sale_date'].dt.date <= date1][selected_col].sum()
            val2 = df_input[df_input['sale_date'].dt.date <= date2][selected_col].sum()
            
            diff = ((val2 - val1) / val1 * 100) if val1 > 0 else 0
            
            st.metric(
                label=f"{metric} cumulé au {date2}",
                value=f"{val2:,.0f} €",
                delta=f"{diff:+.1f}% vs {date1}"
            )

# --- CORPS PRINCIPAL DE L'APPLICATION ---

# Chargement
with st.spinner("Initialisation du dashboard..."):
    df = load_data()

st.markdown('<div class="main-header">Tableau de Bord des Ventes</div>', unsafe_allow_html=True)

# 4. SIDEBAR - FILTRES
st.sidebar.header("⚙️ Configuration")

# Filtre de date
min_date, max_date = df['sale_date'].min().date(), df['sale_date'].max().date()
date_range = st.sidebar.date_input("Sélectionner une période", [min_date, max_date])

# Filtre de catégorie
selected_cat = st.sidebar.multiselect(
    "Catégories", 
    options=df['name_category'].unique(), 
    default=df['name_category'].unique()
)

# Filtre de prix
min_p, max_p = float(df['unit_price'].min()), float(df['unit_price'].max())
price_range = st.sidebar.slider("Plage de prix unitaire", min_p, max_p, (min_p, max_p))

# 5. APPLICATION DES FILTRES
mask = (df['name_category'].isin(selected_cat)) & \
       (df['unit_price'].between(price_range[0], price_range[1]))

if len(date_range) == 2:
    mask = mask & (df['sale_date'].dt.date >= date_range[0]) & (df['sale_date'].dt.date <= date_range[1])

df_filtered = df[mask].copy()

# 6. AFFICHAGE DES INDICATEURS (KPI)
st.subheader("📊 Indicateurs Globaux")
k1, k2, k3, k4 = st.columns(4)
rev = df_filtered['total'].sum()
prof = df_filtered['profit'].sum()

k1.metric("Chiffre d'affaires", f"{rev:,.0f} €")
k2.metric("Profit", f"{prof:,.0f} €")
k3.metric("Marge Brute", f"{(prof/rev*100 if rev > 0 else 0):.1f} %")
k4.metric("Transactions", f"{df_filtered['id'].nunique():,}")

# 7. GRAPHIQUES STANDARDS
col_left, col_right = st.columns(2)

with col_left:
    daily_sales = df_filtered.groupby('sale_date')['total'].sum().reset_index()
    fig_line = px.line(daily_sales, x='sale_date', y='total', title="Évolution du CA")
    st.plotly_chart(fig_line, use_container_width=True)

with col_right:
    cat_sales = df_filtered.groupby('name_category')['total'].sum().reset_index()
    fig_pie = px.pie(cat_sales, values='total', names='name_category', title="Répartition par Catégorie", hole=0.4)
    st.plotly_chart(fig_pie, use_container_width=True)

# 8. APPEL DE LA FONCTION PERSONNALISÉE
add_custom_features(df_filtered)

# 9. DÉTAIL DES DONNÉES ET EXPORT
st.markdown("---")
with st.expander("📄 Voir le détail des transactions"):
    st.dataframe(df_filtered.sort_values('sale_date', ascending=False), use_container_width=True)
    
    # Bouton de téléchargement
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Télécharger les données (CSV)",
        data=csv,
        file_name=f"export_ventes_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

# Footer

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p style='margin-bottom: 10px; font-size: 1.1rem;'>
            Application créée par <strong>Ibrahim</strong> — Étudiant Bachelor 1 IA & Data Science
        </p>
        <div style='display: flex; justify-content: center; gap: 25px; font-size: 1rem;'>
            <a href='https://mail.google.com/mail/?view=cm&fs=1&to=ibrahimmahamdoutraore122@gmail.com' target='_blank' style='text-decoration: none; color: #1f77b4; font-weight: bold;'>
                📧 Email (via Gmail)
            </a>
            <a href='https://www.linkedin.com/in/ibrahim-mahamadou-traore-212213378/' target='_blank' style='text-decoration: none; color: #0077b5;'>
                🔗 LinkedIn
            </a>
            <a href='https://github.com/ibrah-git' target='_blank' style='text-decoration: none; color: #333;'>
                💻 GitHub
            </a>
        </div>
        <p style='margin-top: 15px; font-size: 0.8rem; font-style: italic;'>
            © 2026 | Analyse de données & Business Intelligence
        </p>
    </div>
    """, 
    unsafe_allow_html=True
)