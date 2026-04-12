import streamlit as st
import pandas as pd
import plotly.express as px
import sqlalchemy as sa
import os

# 1. CONFIGURATION & DESIGN COMPACT
st.set_page_config(page_title="IA Sales Intelligence Pro", layout="wide", page_icon="📊")

st.markdown("""
    <style>
    .stApp { background-color: #F8FAFC; }
    .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
    
    /* Cartes de métriques compactes */
    div[data-testid="stMetric"] {
        background-color: #ffffff; border: 1px solid #E2E8F0;
        padding: 15px; border-radius: 12px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    
    /* AMÉLIORATION VISUELLE DES ONGLETS */
    .stTabs [data-baseweb="tab-list"] {
        gap: 15px;
        background-color: #F1F5F9;
        padding: 8px;
        border-radius: 15px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 10px;
        padding: 10px 25px;
        font-weight: bold;
        color: #64748B;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2563EB !important;
        color: white !important;
        box-shadow: 0 4px 6px rgba(37, 99, 235, 0.2);
    }
    
    /* Titre principal */
    h1 { font-size: 2.2rem !important; margin-bottom: 0.5rem !important; color: #0F172A; }
    .intro-text { color: #64748B; font-size: 1.1rem; margin-bottom: 2rem; }
    </style>
""", unsafe_allow_html=True)

# 2. CHARGEMENT DES DONNÉES
@st.cache_data
def load_data():
    basedir = os.path.abspath(os.path.dirname(__file__))
    engine = sa.create_engine(f'sqlite:///{os.path.join(basedir, "shop.db")}')
    query = """
    SELECT s.*, p.name as prod_name, p.cost, c.name as cat_name 
    FROM sales s 
    JOIN products p ON s.product_id = p.id 
    JOIN categories c ON p.category_id = c.id
    """
    df = pd.read_sql(query, engine)
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    df['total'] = df['quantity'] * df['unit_price']
    df['profit'] = df['total'] - (df['quantity'] * df['cost'])
    df['year'] = df['sale_date'].dt.year
    df['month_num'] = df['sale_date'].dt.month
    df['day_name'] = df['sale_date'].dt.day_name()
    
    mois_fr = {1:'Janvier', 2:'Février', 3:'Mars', 4:'Avril', 5:'Mai', 6:'Juin', 
               7:'Juillet', 8:'Août', 9:'Septembre', 10:'Octobre', 11:'Novembre', 12:'Décembre'}
    df['month_name'] = df['month_num'].map(mois_fr)
    return df

df = load_data()

# --- PRÉSENTATION EN HAUT DE PAGE ---
st.markdown("# 📊 Business Growth Monitor")
st.markdown('<p class="intro-text">👋 Bienvenue sur votre interface de pilotage. Utilisez les onglets ci-dessous pour alterner entre le suivi global de vos ventes et l\'analyse de performance détaillée.</p>', unsafe_allow_html=True)

# 3. DÉFINITION DES ONGLETS
tab1, tab2 = st.tabs(["📈 Vue d'ensemble du Business", "🔎 Explorateur de Performance"])

# --- SIDEBAR ---
with st.sidebar:
    st.title("⚙️ Paramètres")
    years = sorted(df['year'].unique())
    selected_years = st.multiselect("Années", years, default=years)
    selected_cat = st.multiselect("Catégories", df['cat_name'].unique(), default=df['cat_name'].unique())
    
    df_filtered = df[(df['year'].isin(selected_years)) & (df['cat_name'].isin(selected_cat))]

    st.divider()
    st.subheader("🔮 Simulateur Stratégique")
    variation_prix = st.slider("Ajustement des prix (%)", -50, 50, 0)


    # --- FONCTION DE CONVERSION (À placer avant le bloc de téléchargement) ---
    @st.cache_data
    def convert_df(df_to_convert):
    # On convertit le dataframe en CSV (UTF-8 pour les accents français)
        return df_to_convert.to_csv(index=False).encode('utf-8')

# --- BLOC D'AFFICHAGE ET TÉLÉCHARGEMENT ---
    st.divider()
    st.subheader("📄 Rapport de données")

    csv_data = convert_df(df_filtered)

    st.download_button(
    label="📥 Télécharger le rapport (CSV)",
    data=csv_data,
    file_name='Votre_rapport_ventes.csv',
    mime='text/csv',
    help="Cliquez ici pour exporter les données filtrées au format Excel/CSV"
)
    
data_ready = len(selected_years) > 0 and len(selected_cat) > 0
# =========================================================
# ONGLET 1 : TON CODE D'ORIGINE
# =========================================================
with tab1:

    if not data_ready:
        st.info("⚠️ **Action requise** : Veuillez sélectionner au moins une **Année** et une **Catégorie** dans le menu latéral 👈 pour generer vos analyses.")
    else:
        # Calculs Dynamiques
        annee_max = df['year'].max()
        annee_prec = annee_max - 1
        rev_actuel = df[df['year'] == annee_max]['total'].sum()
        rev_prec = df[df['year'] == annee_prec]['total'].sum()
        delta_ca = ((rev_actuel - rev_prec) / rev_prec * 100) if rev_prec > 0 else 0
        vol_actuel = len(df[df['year'] == annee_max])
        vol_prec = len(df[df['year'] == annee_prec])
        delta_vol_val = ((vol_actuel - vol_prec) / vol_prec * 100) if vol_prec > 0 else 0

        if not df_filtered.empty:
            star_product_name = df_filtered.groupby('prod_name')['total'].sum().idxmax()
        else:
            star_product_name = "N/A"

        # KPIs
        m1, m2, m3, m4 = st.columns(4)
        m1.metric(f"💰 Revenu Total {annee_max}", f"{rev_actuel:,.0f} €", f"{delta_ca:+.1f}% vs {annee_prec}")
        m2.metric("🛍️ Panier Moyen", f"{(df_filtered['total'].sum()/len(df_filtered) if len(df_filtered)>0 else 0):.1f} €")
        m3.metric("📈 Volume Ventes", f"{vol_actuel:,}", f"{delta_vol_val:+.2f}%")
        m4.metric("🏆 Le Produit Star", f"{star_product_name[:15]}")

        # Trajectoire
        st.subheader("📈 Trajectoire de Croissance")
        trend = df_filtered.groupby(['year', 'month_num', 'month_name'])['total'].sum().reset_index().sort_values('month_num')
        color_map = {annee_max: "#2563EB"}
        for y in years:
            if y != annee_max: color_map[y] = "#94A3B8"

        fig_trend = px.line(trend, x='month_name', y='total', color='year', markers=True,
                            template="plotly_white", color_discrete_map=color_map)
        for trace in fig_trend.data:
            if str(trace.name) != str(annee_max): trace.line.dash = 'dash'
        fig_trend.update_layout(
            margin=dict(l=0, r=0, t=20, b=0), 
            height=300,
            xaxis=dict(showgrid=True, gridcolor='#E2E8F0'), # Lignes verticales
            yaxis=dict(showgrid=True, gridcolor='#E2E8F0')  # AJOUT : Lignes horizontales
        )
        st.plotly_chart(fig_trend, use_container_width=True)

        # Détails
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### 🏆 Top 10 Produits")
            top_10 = df_filtered.groupby('prod_name')['total'].sum().nlargest(10).reset_index().sort_values('total')
            fig_p = px.bar(top_10, x='total', y='prod_name', orientation='h', text_auto='.2s', color='total', color_continuous_scale="Teal")
            fig_p.update_layout(showlegend=False, height=300, margin=dict(t=10, b=0, l=0, r=0), coloraxis_showscale=False,xaxis=dict(showgrid=True, gridcolor='#E5E7EB', dtick=None),yaxis=dict(showgrid=False))
            st.plotly_chart(fig_p, use_container_width=True)
        with c2:
            st.markdown("### 📦 Le Chiffre d'Affaires/Catégorie")
            cat_dist = df_filtered.groupby('cat_name')['total'].sum().reset_index()
            fig_pie = px.pie(cat_dist, values='total', names='cat_name', hole=0.6, color_discrete_sequence=px.colors.qualitative.T10)
            fig_pie.update_traces(textinfo='label+percent', textposition='outside',pull=[0.02]*len(cat_dist),insidetextorientation='radial',marker=dict(line=dict(color='#FFFFFF',width=2)))
            fig_pie.update_layout(height=300, margin=dict(t=30, b=30, l=0, r=0),showlegend=False)
            st.plotly_chart(fig_pie, use_container_width=True)

    # RECOMMANDATION IA (RESTAURÉE COMME AVANT)
        st.divider()
        st.header("🧠 IA Insights & Stratégie")
        if not df_filtered.empty:
            top_month = df_filtered.groupby('month_name')['total'].sum().idxmax()
            days_fr = {'Monday':'Lundi', 'Tuesday':'Mardi', 'Wednesday':'Mercredi', 'Thursday':'Jeudi', 'Friday':'Vendredi', 'Saturday':'Samedi', 'Sunday':'Dimanche'}
            worst_day_en = df_filtered.groupby('day_name')['total'].sum().idxmin()
            worst_day_fr = days_fr.get(worst_day_en, worst_day_en)
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"""
                <div style="background-color: #EFF6FF; padding: 20px; border-radius: 10px; border-left: 5px solid #2563EB;">
                    <h4 style="margin-top:0;">🎯 Analyse de Croissance</h4>
                    <p style="font-size: 1.1rem;">
                        Votre revenu total de {annee_max} affiche une progression de <span style="color: #2563EB; font-weight: bold;">{delta_ca:+.2f}%</span> par rapport à l'année précédente.<br>
                        Le mois de <span style="color: #2563EB; font-weight: bold;">{top_month}</span> est votre pic historique.
                    </p>
                </div>
                """, unsafe_allow_html=True)
            with col_b:
                st.markdown(f"""
                <div style="background-color: #FFFBEB; padding: 20px; border-radius: 10px; border-left: 5px solid #F59E0B;">
                    <h4 style="margin-top:0;">💡 Recommandation Stratégique</h4>
                    <p style="font-size: 1.1rem;">
                        Vos données indiquent une baisse de régime le <span style="color: #D97706; font-weight: bold;">{worst_day_fr}</span>.<br>
                        <strong>Action :</strong> Concentrez vos efforts marketing sur le produit <span style="color: #D97706; font-weight: bold;">{star_product_name}</span> pour maintenir la dynamique actuelle.
                    </p>
                </div>
                """, unsafe_allow_html=True)

# =========================================================
# ONGLET 2 : EXPLORATEUR DE PERFORMANCE
# =========================================================
with tab2:
    if not data_ready:
        st.warning(" ℹ️ Sélectionnez vos critères dans les paramètres à gauche pour débloquer l'explorateur de performance.")
    else:
        st.header("🎯 Analyse Comparative & Stratégie")
    
        col_ctrl, col_graph = st.columns([1, 2])
    
        with col_ctrl:
            st.subheader("Choix des Indicateurs")
            choix = st.radio("Métrique", ["Chiffre d'Affaires (€)", "Volume (Unités)"], horizontal=True)
            target = 'total' if "Chiffre" in choix else 'quantity'
            unite = "€" if "Chiffre" in choix else "unités"
        
            date_1 = st.date_input("Date de Référence (A)", value=pd.to_datetime("2024-01-01"))
            date_2 = st.date_input("Date de Comparaison (B)", value=pd.to_datetime("2025-01-01"))

        # Calculs point à point
        val1 = df[df['sale_date'].dt.date == date_1][target].sum()
        val2 = df[df['sale_date'].dt.date == date_2][target].sum()
        evol = ((val2 - val1) / val1 * 100) if val1 > 0 else 0

        with col_graph:
            st.subheader(f"Comparatif : {choix}")
            v_a, v_b = st.columns(2)
            v_a.metric(f"Valeur au {date_2}", f"{val2:,.0f} {unite}", f"{evol:+.2f}% vs Date A")
        
            # Petit bar chart des catégories pour la date B
            df_b = df[df['sale_date'].dt.date == date_2]
            if not df_b.empty:
                top_cat_b = df_b.groupby('cat_name')[target].sum().reset_index()
                top_cat_b = top_cat_b.sort_values(by=target, ascending=True) # Tri ascendant pour un bar chart horizontal propre
                fig_b = px.bar(top_cat_b, x=target, y='cat_name', orientation='h', color=target, color_continuous_scale="Tealgrn")
                fig_b.update_layout(height=300, margin=dict(t=0, b=0), showlegend=False)
                st.plotly_chart(fig_b, use_container_width=True)

            else:
                st.warning("Aucune donnée disponible pour la date sélectionnée.")



        # --- À METTRE DANS LE TAB 2, TOUT EN BAS ---
        st.divider()
        st.subheader("🚀 Simulation d'Impact IA")

        # Calcul du nouveau CA basé sur la simulation (utilise val2 qui est ton point B)
        factor = 1 + (variation_prix / 100)
        ca_projete = val2 * factor
        difference_abs = ca_projete - val2

        col_sim1, col_sim2 = st.columns([1, 2])

        with col_sim1:
            st.metric("Chiffre d'Affaires Projeté", f"{ca_projete:,.0f} €", f"{difference_abs:+.0f} €")

        with col_sim2:
        # --- LOGIQUE IA DE PRÉDICTION ---
            st.markdown("##### 🤖 Aide à la Décision Stratégique")
    
        if variation_prix > 0:
            if variation_prix > 20:
                conseil = "⚠️ **Risque élevé** : Une hausse de prix trop brutale pourrait faire chuter votre volume de ventes (élasticité négative)."
                couleur = "#FEE2E2" # Rouge clair
                border = "#EF4444"
            else:
                conseil = "✅ **Optimisation** : Une hausse modérée peut augmenter vos marges sans trop impacter la fidélité client."
                couleur = "#ECFDF5" # Vert clair
                border = "#10B981"
        elif variation_prix < 0:
            conseil = "📉 **Stratégie de Volume** : Vous baissez vos prix pour attirer plus de clients. Vérifiez que votre coût de revient permet cette marge."
            couleur = "#EFF6FF" # Bleu clair
            border = "#3B82F6"
        else:
            conseil = "⚖️ **Statu Quo** : Sélectionnez une variation sur le curseur a gauche 👈 dans le paramètre pour voir l'impact sur vos revenus futurs."
            couleur = "#F9FAFB"
            border = "#64748B"

        st.markdown(f"""
        <div style="background-color: {couleur}; padding: 15px; border-radius: 10px; border-left: 5px solid {border};">
            {conseil} <br><br>
            <i>Basé sur les données du {date_2}, un ajustement de {variation_prix}% générerait environ <b>{ca_projete:,.0f} €</b>.</i>
        </div>
        """, unsafe_allow_html=True)



# --- FOOTER PROFESSIONNEL FUSIONNÉ ---
st.markdown("<br><br>", unsafe_allow_html=True) # Espace pour ne pas coller aux graphiques
st.markdown("---")
st.markdown(
    f"""
    <div style='text-align: center; padding: 20px; background-color: #F1F5F9; border-radius: 20px; margin-top: 20px;'>
        <h3 style='color: #0F172A; margin-bottom: 5px;'>🚀 IA Sales Intelligence System</h3>
        <p style='color: #64748B; font-size: 1rem; margin-bottom: 15px;'>
            Conçu et développé par <strong>Ibrahim Traore</strong><br>
            <span style='font-size: 0.9rem;'>Étudiant en IA & Data Science — Applied Institute of AI </span>
        </p>
        <div style='display: flex; justify-content: center; gap: 30px; margin-bottom: 15px;'>
            <a href='https://mail.google.com/mail/?view=cm&fs=1&to=ibrahimmahamdoutraore122@gmail.com' target='_blank' style='text-decoration: none; color: #EA4335; font-weight: bold;'>📧 Gmail</a>
            <a href='https://www.linkedin.com/in/ibrahim-mahamadou-traore-212213378/' target='_blank' style='text-decoration: none; color: #0A66C2; font-weight: bold;'>🔗 LinkedIn</a>
            <a href='https://github.com/ibrah-git' target='_blank' style='text-decoration: none; color: #181717; font-weight: bold;'>💻 GitHub</a>
        </div>
        <div style='border-top: 1px solid #E2E8F0; padding-top: 10px; color: #94A3B8; font-size: 0.8rem;'>
            © 2026 | Version 2.4.0 | Déployé pour l'analyse de performance décisionnelle
        </div>
    </div>
    """, 
    unsafe_allow_html=True
)