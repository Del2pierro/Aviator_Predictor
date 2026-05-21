try:
    import torch
    import torch.nn as nn
    
    class AviatorLSTM(nn.Module):
        def __init__(self, input_size=1, hidden_size=64, num_layers=2, output_size=1, dropout=0.2):
            super(AviatorLSTM, self).__init__()
            self.hidden_size = hidden_size
            self.num_layers = num_layers
            
            # Couche LSTM récurrente avec dropout entre les couches
            self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True, dropout=dropout if num_layers > 1 else 0.0)
            # Couche dropout finale
            self.dropout = nn.Dropout(p=dropout)
            # Couche linéaire de sortie pour estimer le multiplicateur
            self.fc = nn.Linear(hidden_size, output_size)

        def forward(self, x):
            # Initialisation de la mémoire à court et long terme
            h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
            c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
            
            out, _ = self.lstm(x, (h0, c0))
            out = out[:, -1, :]  # On prend uniquement la sortie du dernier pas temporel
            out = self.dropout(out)
            out = self.fc(out)
            return out
    TORCH_AVAILABLE = True
except ImportError:
    AviatorLSTM = None
    TORCH_AVAILABLE = False
