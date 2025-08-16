import torch 
import torch.nn as nn
import torch.nn.functional as F
import numpy as np

class Brain(nn.Module):
    def __init__(self, input_size, hidden_size, output_size):
        super(Brain, self).__init__()
        self.l1 = nn.Linear(input_size, hidden_size)
        self.l2 = nn.Linear(hidden_size, hidden_size)
        self.l3 = nn.Linear(hidden_size, output_size)
        
    def forward(self, x):
        x = F.relu(self.l1(x))
        x = F.relu(self.l2(x))
        x = self.l3(x) 
        return x
    
    def save_model(self, filename="pacai.pth"):
        torch.save(self.state_dict(), filename)
        print(f"Model saved to {filename}")
        
    def load_model(self, filename="pacai.pth"):
        self.load_state_dict(torch.load(filename, map_location='cpu'))
        self.eval()
        print(f"Model loaded from {filename}")
        
class BrainTrainer:
    def __init__(self, model, lr, gamma):
        self.model = model
        self.optimizer = torch.optim.Adam(model.parameters(), lr=lr)
        self.gamma = gamma 
        self.criterion = nn.MSELoss()
    
    def train_steps(self, rewards, states, actions, next_states, dones):
        states = torch.tensor(np.array(states), dtype=torch.float32)
        actions = torch.tensor(actions, dtype=torch.int64)
        next_states = torch.tensor(np.array(next_states), dtype=torch.float32)
        rewards = torch.tensor(rewards, dtype=torch.float32)
        
        if len(states.shape) == 1:
            states = states.unsqueeze(0)
            actions = actions.unsqueeze(0)
            next_states = next_states.unsqueeze(0)
            rewards = rewards.unsqueeze(0)
            dones = (dones, )
            
        pred = self.model(states)
        target = pred.clone()
        
        for i in range(len(dones)):
            Q_new = rewards[i]
            if not dones[i]:
                Q_new = rewards[i] + self.gamma * torch.max(self.model(next_states[i]))
            
            target[i][actions[i]] = Q_new
            
        self.optimizer.zero_grad()
        loss = self.criterion(pred, target)
        loss.backward()
        self.optimizer.step()