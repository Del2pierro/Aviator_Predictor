import os
import sqlite3
import pandas as pd
import numpy as np
import json

try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.utils.data import DataLoader, TensorDataset
    from Modules.lstm_model import AviatorLSTM
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

DB_PATH = "aviator_data.db"
MODEL_PATH = "Modules/aviator_lstm.pth"
META_PATH = "Modules/lstm_metadata.json"
SEQ_LENGTH = 10

def load_data_from_db():
    if not os.path.exists(DB_PATH):
        print(f"Base de données {DB_PATH} introuvable. Exécutez d'abord le tracker !")
        return None
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT multiplier FROM multipliers ORDER BY id ASC", conn)
    conn.close()
    return df

def prepare_sequences(data, seq_length=SEQ_LENGTH):
    log_data = np.log(data)  # Log-transform pour stabiliser l'entraînement
    X, y = [], []
    for i in range(len(log_data) - seq_length):
        X.append(log_data[i : i + seq_length])
        y.append(log_data[i + seq_length])
    return np.array(X), np.array(y)

def train():
    if not TORCH_AVAILABLE:
        print("Erreur : PyTorch n'est pas installé dans votre environnement !")
        print("Veuillez l'installer en lançant : .\\env\\Scripts\\pip.exe install torch")
        return

    print("--- Début de l'entraînement de l'IA Aviator ---")
    df = load_data_from_db()
    if df is None or len(df) < (SEQ_LENGTH + 20):
        print(f"Données insuffisantes. Il vous faut au moins {SEQ_LENGTH + 20} vols.")
        print(f"Vols actuels : {len(df) if df is not None else 0}")
        return

    multipliers = df['multiplier'].values.astype(np.float32)
    X, y = prepare_sequences(multipliers, SEQ_LENGTH)
    
    X_tensor = torch.tensor(X, dtype=torch.float32).unsqueeze(-1)
    y_tensor = torch.tensor(y, dtype=torch.float32).unsqueeze(-1)

    split = int(0.8 * len(X_tensor))
    X_train, X_val = X_tensor[:split], X_tensor[split:]
    y_train, y_val = y_tensor[:split], y_tensor[split:]

    dataset = TensorDataset(X_train, y_train)
    dataloader = DataLoader(dataset, batch_size=32, shuffle=True)

    model = AviatorLSTM(input_size=1, hidden_size=64, num_layers=2, output_size=1, dropout=0.2)
    criterion = nn.MSELoss()
    # Ajout du weight_decay et diminution du learning rate de 0.005 à 0.001
    optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-4)

    epochs = 50
    best_val_loss = float('inf')
    patience = 10
    patience_counter = 0

    for epoch in range(epochs):
        model.train()
        epoch_loss = 0
        for batch_x, batch_y in dataloader:
            optimizer.zero_grad()
            predictions = model(batch_x)
            loss = criterion(predictions, batch_y)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item() * len(batch_x)
            
        epoch_loss /= len(X_train)
        
        # Validation
        model.eval()
        with torch.no_grad():
            val_preds = model(X_val)
            val_loss = criterion(val_preds, y_val).item()
            
        # Checkpoint (sauvegarde uniquement si amélioration) & Early Stopping
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), MODEL_PATH)
            patience_counter = 0
            improved_str = " -> [Meilleur modele sauvegarde !]"
        else:
            patience_counter += 1
            improved_str = ""
            
        if (epoch + 1) % 10 == 0 or epoch == 0 or improved_str:
            print(f"Epoque {epoch+1:02d}/{epochs} | Perte Entrainement : {epoch_loss:.4f} | Perte Validation : {val_loss:.4f}{improved_str}")

        if patience_counter >= patience:
            print(f"\n[Early Stopping] Arret precoce a l'epoque {epoch+1} car la perte de validation ne s'est pas amelioree depuis {patience} epoques.")
            break
    
    # Enregistrer les métadonnées
    with open(META_PATH, "w") as f:
        json.dump({"sequence_length": SEQ_LENGTH, "input_size": 1, "hidden_size": 64, "num_layers": 2, "output_size": 1}, f)
        
    print(f"\n[Succes] Entrainement termine ! Meilleure perte de validation : {best_val_loss:.4f}")

if __name__ == "__main__":
    train()
