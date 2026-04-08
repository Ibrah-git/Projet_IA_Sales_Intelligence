from sqlalchemy import create_engine, Column , Integer , String , Float , DateTime , ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
import random
from datetime import datetime , timedelta 
import os 


Base = declarative_base()

### Définition des modèles 

class Category (Base):
    """Nom de la table"""
    __tablename__="categories"
    id=Column(Integer,primary_key=True)
    name = Column(String(100), nullable=False)
    products = relationship("Product", back_populates="category")


class Product(Base):

    __tablename__ = 'products'

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    price = Column(Float, nullable=False)
    cost = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    category_id = Column(Integer, ForeignKey('categories.id'))
                                             
    category = relationship("Category", back_populates="products")
    sales = relationship("Sale", back_populates="product")

class Sale (Base):

    __tablename__ = 'sales'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    sale_date = Column(DateTime, server_default=func.now())

    product = relationship("Product", back_populates="sales") 

# Creation de base de donne 

basedir = os.path.abspath(os.path.dirname(__file__))
print(os.path.join(basedir, 'shop.db'))
engine=create_engine(r'sqlite:///' + os.path.join(basedir, 'shop.db'))

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

# Donnes de test 
categories = [
    Category(name="Electronics"),
    Category(name="Clothing"),
    Category(name="Books"),
    Category(name="Home & Garden"),
    Category(name="Sport")
]
session.add_all(categories)
session.flush()

products = []
product_names ={
    1:["Laptop","Smartphone","Tablet","Headphones","Smartwatch"],
    2: ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Dress"],
    3: ["Python Book", "SQL Guide", "Data Science", "Machine Learning", "Web Dev"],
    4: ["Plant Pot", "Lamp", "Cushion", "Rug", "Curtains"],
    5: ["Basketball", "Tennis Racket", "Soccer Ball", "Yoga Mat", "Dumbbells"]
    
}

for cat_id , names in product_names.items():
    for name in names:
        price = round(random.uniform(20, 500), 2)
        cost = round(price * random.uniform(0.4, 0.7), 2)
        product = Product(
            name=name,
            price=price,
            cost=cost,
            stock=random.randint(0, 100),
            category_id=cat_id
        )
        products.append(product)
        session.add(product)

session.flush() 

# Creation des ventes 
for _ in range(5000):
    product = random.choice(products)
    quantity = random.randint(1 ,5)
    days_ago = random.randint(0, 365)
    sale = Sale(
        product_id = product.id,
        quantity = quantity,
        unit_price = product.price,
        sale_date = datetime.now() - timedelta(days=days_ago)

    )
    session.add(sale)

session.commit()
print(f"{len(categories)} categories crees")
print(f"{len(products)} produits crees")
print(f"5000 ventes generer dans shop.db") 

session.close()














