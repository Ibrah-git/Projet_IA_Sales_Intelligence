
import pandas as pd 
from sqlalchemy import create_engine
import matplotlib.pyplot as plt 
import seaborn as sns 
import os 
class ShopAnalyzer:
    def __init__(self):
        # 1. on recupère le chemin absolue ou se trouve le script actuel
        basedir = os.path.abspath(os.path.dirname(__file__))

        # 2. On construit le chemin vers la base de données
        db_path = os.path.join(basedir,"shop.db")
        
        # On creer l'engine avec le prefixe sqllite 
        self.engine = create_engine(f'sqlite:///{db_path}')
        
        self.df_sales = None 
        self.df_products = None 
        self.df_merged = None 
    
    def load_data(self):
        """Charge toutes les données"""
        # Chargement des tables 
        self.df_sales = pd.read_sql_table('sales',self.engine)
        self.df_products = pd.read_sql_table('products',self.engine)
        self.df_categories = pd.read_sql_table('categories',self.engine)

        # Jointure 
        self.df_merged = self.df_sales.merge(
            self.df_products[['id','name','price','cost','category_id']],
            left_on = 'product_id',
            right_on= 'id',
            how='left'
        ).merge(
            self.df_categories[['id','name']],
            left_on='category_id',
            right_on = 'id',
            how='left',
            suffixes=('','_category')
        )

        ## Calculs supplementaires 
        self.df_merged['total'] = self.df_merged['quantity'] * self.df_merged['unit_price']
        self.df_merged['profit'] = self.df_merged['quantity'] * (self.df_merged['unit_price'] - self.df_merged['cost'])
        self.df_merged['sale_date'] = pd.to_datetime(self.df_merged['sale_date'])

        return self.df_merged
    
    def kpi_analysis(self):
        """Analyse des kPI"""
        print("\n" + "="*60)
        print("Analyse des KPI")
        print("="*60)

        # Chiffre d'affaires 
        total_revenue = self.df_merged['total'].sum()
        print(f"Chiffre d'affaires total: {total_revenue:,.2f}")

        # Marge brute 
        total_revenue = self.df_merged['total'].sum()
        total_profit = self.df_merged['profit'].sum()
        margin_rate = (total_profit/total_revenue * 100) if total_revenue > 0 else 0
        print(f"Marge brute totale : {total_profit:,.2f} ({margin_rate:.1f}%)")

        # Nombre de transactions 
        
        n_transactions = self.df_merged['id'].nunique()
        print(f" Nombre de transactions : {n_transactions}")

        # Panier moyen
        avg_basket = total_revenue / n_transactions if n_transactions > 0 else 0
        print(f" Panier moyen : {avg_basket:.2f} ")

        # Produits vendus
        total_quantity = self.df_merged['quantity'].sum()
        print(f" Quantit totale vendue : {total_quantity}")

        # Produit le plus vendu
        top_product = self.df_merged.groupby('name')['quantity'].sum().nlargest(1)
        print(f" Produit le plus vendu : {top_product.index[0]} ({top_product.values[0]} units)")

        return {
            'revenue':total_revenue,
            'profit':total_profit,
            'margin_rate':margin_rate,
            'n_transactions':n_transactions,
            'avg_basket':avg_basket
        }
    
    def category_analysis(self):
        """Analyse par categorie"""
        print("\n" + "="*60)
        print("ANALYSE PAR CATGORIE")
        print("="*60)

        cats_stats = self.df_merged.groupby('name_category').agg({
            'total':'sum',
            'profit':'sum',
            'quantity':'sum',
            'id':'count'

        }).round(2).round(2).rename(columns={'id':'n_transactions'})

        cats_stats['margin_pct'] = (cats_stats['profit'] / cats_stats['total'] * 100).round(1)
        cats_stats = cats_stats.sort_values('total', ascending=False)

        print(cats_stats.to_string())
        return cats_stats
    
    def time_analysis(self):

        """ANALYSE TEMPORELLE"""
        print("\n" + "="*60)
        print("ANALYSE TEMPORELLE")
        print("="*60)

        # Extraction des periodes
        self.df_merged['year'] = self.df_merged['sale_date'].dt.year
        self.df_merged['month'] = self.df_merged['sale_date'].dt.month
        self.df_merged['weekday'] = self.df_merged['sale_date'].dt.day_name()

        # CA par mois 
        monthly = self.df_merged.groupby(['year', 'month'])['total'].sum().reset_index()
        print("\n Chiffre d_affaires mensuel :")
        print(monthly.to_string())

        # CA par jour de semaine 
        daily = self.df_merged.groupby('weekday')['total'].agg(['sum', 'count']).round(2)
        weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily = daily.reindex(weekday_order)

        print("\n Repartition par jour de semaine :")
        print(daily.to_string())

        return monthly , daily

    def generate_report(self):

        """Gnerer un rapport complet"""
        print("\n" + "="*60)
        print("RAPPORT COMPLET D’ANALYSE")
        print("="*60)

        kpi = self.kpi_analysis()
        categories = self.category_analysis()
        monthly , daily = self.time_analysis()

        # Export vers CSV 
        self.df_merged.to_csv('report_full_data.csv', index=False)
        categories.to_csv('report_categories.csv')
        monthly.to_csv('report_monthly.csv') 

        print("\n Rapport export dans les fichier CSV")
        return {
            'kpi':kpi,
            'categories':categories,
            'monthly':monthly,
            'daily': daily
        }
    
    #1. Calculons le CA , la marge et le taux de marge par categorie
    #2. Identifier les categories sous-performances marge<20%
    #3. Creer un graphique

    def analyze_category_performance(self): #
        """ Analyse des performances par categorie"""
        print("\n" + "="*60)
        print("ANALYSE AVANCEE DES PERFORMANCE PAR CATEGORIE")
        print("="*60)
        df = self.df_merged #

        # 1. Calcule des mtriques par categorie
        cat_perf = df.groupby('name').agg({
            'total':'sum',
            'profit':'sum',
            'quantity':'sum',
            'id':'count'
        }).rename(columns={'id':'n_transaction'})

        # Calcul du taux de marge 
        cat_perf['margin_rate'] = (cat_perf['profit'] /cat_perf['total'] * 100 ).round(1)

        #2 . Identification des categories sous-performantes
        underperforming = cat_perf[cat_perf["margin_rate"] < 20]

        print("=== CATEGORIES SOUS-PERFORMANTES===")
        print(underperforming[['total','profit','margin_rate']])

        #3. Visualisation
        fig , axes = plt.subplots(1 , 2, figsize=(12,5))

        #Graphique CA par categorie

        cat_perf.sort_values('total').plot(
            kind='barh',
            y='total',
            ax=axes[0],
            color='skyblue',
            title='CA par catgorie'
        )
        axes[0].set_xlabel('CA ()')

        # Graphique marge par categorie
        colors = ['red' if x < 20 else 'green' for x in cat_perf['margin_rate']]
        cat_perf.sort_values('margin_rate').plot(
            kind='barh',
            y='margin_rate',
            ax=axes[1],
            color=colors,
            title='Taux de marge par catgorie'
        )
        axes[1].set_xlabel('Taux de marge (%)')
        axes[1].axvline(x=20, color='red', linestyle='--', label='Seuil 20%')
        axes[1].legend()
        plt.tight_layout()
        plt.savefig('performance_categories.png') # Crée un fichier image
        print("\n[INFO] Graphique enregistré sous 'performance_categories.png'")
        # plt.show()

        return cat_perf , underperforming
    
    # Exercice d'Analyse Temporelle Anvancée

    def analyze_time_trends(self): #
        """Analyse les tendances temporelles"""
        print("\n" + "="*60)
        print("ANALYSES DES TENDANCES TEMPORELLES")
        print("="*60)
        df = self.df_merged.copy()  #
        # Creation d'une serie temporelles
        df['sale_date'] = pd.to_datetime(df['sale_date'])
        df.set_index('sale_date', inplace = True)

        #1 . Analyse mensuelle
        monthly = df['total'].resample('ME').sum()
        monthly_growth = monthly.pct_change() * 100

        print("=== CROISSANCE MENSUELLE ===")
        for month, growth in monthly_growth.items():
            if not pd.isna(growth):
                print(f"{month.strftime('%Y-%m')}: {growth:+.1f}%")

        #2. Meilleur mois 
        best_months = monthly.nlargest(3)
        print(f"\n=== TOP 3 MOIS ===")
        for month, value in best_months.items():
            print(f"{month.strftime('%Y-%m')}: {value:,.0f} ")

        
        #3. Analyse jour de semaine

        df['weekday'] = df.index.day_name()
        weekday_stats = df.groupby('weekday').agg({
            'total': ['sum', 'mean', 'count']
        }).round(2)

        weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        weekday_stats = weekday_stats.reindex(weekday_order)

        print("\n=== ANALYSE PAR JOUR DE SEMAINE")
        print(weekday_stats)

        return monthly , monthly_growth , weekday_stats




if __name__ == "__main__":
    analyzer = ShopAnalyzer()
    analyzer.load_data()
    analyzer.generate_report()
    analyzer.analyze_category_performance()
    analyzer.analyze_time_trends()



              


