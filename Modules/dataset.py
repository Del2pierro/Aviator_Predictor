import os
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, Float, String
from sqlalchemy.orm import declarative_base, sessionmaker

# Définition de la base de données déclarative (ORMs de SQLAlchemy)
Base = declarative_base()

class MultiplierEntry(Base):
    __tablename__ = 'multipliers'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(String, default=lambda: datetime.now().isoformat())
    multiplier = Column(Float, nullable=False)

class Dataset:
    def __init__(self, db_url=None):
        # Si aucune URL n'est passée, on va la chercher dans les variables d'environnement.
        # En dernier recours (fallback), on utilise le SQLite local.
        if db_url is None:
            db_url = os.environ.get('DATABASE_URL', 'sqlite:///aviator_data.db')
            
        # 'check_same_thread=False' est requis uniquement pour SQLite en mode multi-thread
        connect_args = {"check_same_thread": False} if "sqlite" in db_url else {}
        
        self.engine = create_engine(db_url, connect_args=connect_args)
        
        # Crée la table automatiquement si elle n'existe pas
        Base.metadata.create_all(self.engine)
        
        # Création du gestionnaire de sessions
        self.Session = sessionmaker(bind=self.engine)

    def add_entry(self, multiplier):
        """Ajoute un multiplicateur de vol de façon thread-safe avec rollback en cas d'erreur."""
        session = self.Session()
        try:
            new_entry = MultiplierEntry(multiplier=float(multiplier))
            session.add(new_entry)
            session.commit()
        except Exception as e:
            session.rollback()  # Annule la transaction en cas de plantage
            raise e
        finally:
            session.close()  # Libère proprement la connexion dans tous les cas

    def get_data(self):
        """Récupère l'ensemble des données sous forme de DataFrame Pandas en utilisant l'engine."""
        # Pandas s'interface nativement et de façon ultra-optimisée avec l'engine SQLAlchemy !
        df = pd.read_sql_query("SELECT * FROM multipliers ORDER BY timestamp", self.engine)
        return df

    def save_to_csv(self, path='data.csv'):
        df = self.get_data()
        df.to_csv(path, index=False)

    def load_from_csv(self, path='data.csv'):
        if os.path.exists(path):
            df = pd.read_csv(path)
            # Écrit directement dans la base de données via SQLAlchemy
            df.to_sql('multipliers', self.engine, if_exists='replace', index=False)