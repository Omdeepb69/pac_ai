import torch
import numpy as np
from pacai import PacmanEnvironment
from brain import Brain

def get_action(state, model):
    state_tensor = torch.tensor(state, dtype=torch.float32).unsqueeze(0)
    prediction = model(state_tensor)
    move = torch.argmax(prediction).item()
    return move  

def play():
    game = PacmanEnvironment(render_mode=True, fps=10)
    state_size = len(game._get_state())
    action_size = 4 
    model = Brain(state_size, 256, action_size)
    
    try:
        model.load_model("pacai/pacai_best.pth")
        print("✅ Loaded best model")
    except:
        try:
            model.load_model("pacai/pacai.pth")
            print("✅ Loaded default model")
        except:
            print("❌ No trained model found! Please train first.")
            return

    total_score = 0
    num_games = 5
    action_names = ["UP", "DOWN", "LEFT", "RIGHT"]

    for i in range(num_games):
        print(f"\n🕹️ Playing Game {i+1}...")
        game.reset()
        score = 0
        steps = 0
        max_steps = 100  

        while steps < max_steps:
            state = game._get_state()
            action = get_action(state, model)
            
            if steps < 5:
                print(f"  Step {steps}: Action={action_names[action]}, Pos=({game.Pacman.rect.x}, {game.Pacman.rect.y})")
            
            _, reward, done, info = game.step(action)
            score += reward
            steps += 1

            if done:
                print(f"🏁 Game {i+1} Over. Score: {info['score']}, Steps: {steps}")
                total_score += info['score']
                break

        if steps >= max_steps:
            print(f"⏰ Game {i+1} timed out after {max_steps} steps")

    avg_score = total_score / num_games
    print(f"\n🎯 Final Results:")
    print(f"   Games played: {num_games}")
    print(f"   Total score: {total_score}")
    print(f"   Average score: {avg_score:.2f}")
    
    game.close()

if __name__ == '__main__':
    print("🎮 Starting Pacman AI Demo...")
    play()