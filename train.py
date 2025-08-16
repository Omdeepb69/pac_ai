import torch
import torch.nn as nn
import random
import os
import numpy as np
from collections import deque
from pacai import PacmanEnvironment
from brain import Brain, BrainTrainer

MAX_MEMO = 100_000
LR = 0.001
BATCH_SIZE = 1000
SAVE_DIR = "pacai"

if not os.path.exists(SAVE_DIR):
    os.mkdir(SAVE_DIR)

class Agent:
    def __init__(self, state_size, action_size):
        self.n_games = 0
        self.gamma = 0.9
        self.epsilon = 0
        self.memory = deque(maxlen=MAX_MEMO)
        self.model = Brain(state_size, 256, action_size)
        self.trainer = BrainTrainer(self.model, lr=LR, gamma=self.gamma)
        
    def get_action(self, state):
        self.epsilon = 80 - self.n_games
        
        if random.randint(0, 100) < self.epsilon:
            move = random.randint(0, 3)
        else:
            state0 = torch.tensor(state, dtype=torch.float32).unsqueeze(0)
            prediction = self.model(state0)
            move = torch.argmax(prediction).item()
        
        return move
    
    def remember(self, state, action, reward, next_state, done):
        self.memory.append((state, action, reward, next_state, done))
        
    def train_long_memory(self):
        if len(self.memory) > BATCH_SIZE:
            mini_batch = random.sample(self.memory, BATCH_SIZE)
        else:
            mini_batch = self.memory
            
        states, actions, rewards, next_states, dones = zip(*mini_batch)
        self.trainer.train_steps(rewards, states, actions, next_states, dones)
        
    def train_short_memory(self, state, action, reward, next_state, done):
        self.trainer.train_steps([reward], [state], [action], [next_state], [done])
        
def train():
    scores = []
    game = PacmanEnvironment(render_mode=False) 
    state_size = len(game._get_state())
    action_size = 4  
    agent = Agent(state_size, action_size)
    
    max_games = 1000
    target_score = 50
    
    print(f"🚀 Training without rendering for maximum speed!")
    print(f"State size: {state_size}, Action size: {action_size}")
    print(f"Target: {max_games} games or average score of {target_score}")
    
    total_steps = 0
    
    while agent.n_games < max_games:
        state_old = game._get_state()
        action = agent.get_action(state_old)
        
        if total_steps < 5 and agent.n_games == 0:
            print(f"Step {total_steps}: Action={action}")
        
        state_new, reward, done, info = game.step(action)
        total_steps += 1
        
        agent.train_short_memory(state_old, action, reward, state_new, done)
        agent.remember(state_old, action, reward, state_new, done)
        
        if done:
            game.reset()
            agent.n_games += 1
            agent.train_long_memory()
            
            scores.append(info['score'])
            recent_avg = np.mean(scores[-10:]) if len(scores) >= 10 else np.mean(scores)
            
            if agent.n_games % 10 == 0 or info['score'] >= target_score:
                print(f"Game {agent.n_games:4d} | Score: {info['score']:3d} | Avg: {recent_avg:6.2f} | Epsilon: {agent.epsilon:3.0f}")
            
            if agent.n_games % 100 == 0 or info['score'] >= target_score:
                model_path = os.path.join(SAVE_DIR, f"pacai_game_{agent.n_games}.pth")
                agent.model.save_model(model_path)
                print(f"📁 Model saved: {model_path}")
            
            if recent_avg >= target_score:
                print(f"🎯 Target achieved! Average score: {recent_avg:.2f}")
                agent.model.save_model(os.path.join(SAVE_DIR, "pacai_best.pth"))
                break
            
            total_steps = 0  
            
    print("✅ Training complete!")
    print(f"📊 Final stats: {len(scores)} games played, best score: {max(scores) if scores else 0}")
    game.close()
    
if __name__ == '__main__':
    print("Starting Pacman AI training...")
    print("Actions: 0=UP, 1=DOWN, 2=LEFT, 3=RIGHT")
    train()