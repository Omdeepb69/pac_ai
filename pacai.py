import pygame
import sys
import numpy as np

class PacmanEnvironment:
    def __init__(self, render_mode=True, fps=10):
        # Colors - same as original
        self.black = (0,0,0)
        self.white = (255,255,255)
        self.blue = (0,0,255)
        self.green = (0,255,0)
        self.red = (255,0,0)
        self.purple = (255,0,255)
        self.yellow = (255, 255, 0)
        
        self.render_mode = render_mode
        self.fps = fps
        
        # Initialize pygame if rendering
        if self.render_mode:
            pygame.init()
            
            # Try to load icon - same as original
            try:
                Trollicon = pygame.image.load('images/Trollman.png')
                pygame.display.set_icon(Trollicon)
            except:
                pass

            # Try to load music - same as original
            try:
                pygame.mixer.init()
                pygame.mixer.music.load('pacman.mp3')
                pygame.mixer.music.play(-1, 0.0)
            except:
                pass
                
            self.screen = pygame.display.set_mode([606, 606])
            pygame.display.set_caption('Pacman')
            self.background = pygame.Surface(self.screen.get_size())
            self.background = self.background.convert()
            self.background.fill(self.black)
            self.clock = pygame.time.Clock()
            
            pygame.font.init()
            try:
                self.font = pygame.font.Font("freesansbold.ttf", 24)
            except:
                self.font = pygame.font.Font(None, 24)
        
        # Original positions - same as original code
        self.w = 303 - 16
        self.p_h = (7 * 60) + 19
        self.m_h = (4 * 60) + 19
        self.b_h = (3 * 60) + 19
        self.i_w = 303 - 16 - 32
        self.c_w = 303 + (32 - 16)
        
        # Ghost directions - exactly same as original
        self.Pinky_directions = [
            [0,-30,4], [15,0,9], [0,15,11], [-15,0,23], [0,15,7],
            [15,0,3], [0,-15,3], [15,0,19], [0,15,3], [15,0,3],
            [0,15,3], [15,0,3], [0,-15,15], [-15,0,7], [0,15,3],
            [-15,0,19], [0,-15,11], [15,0,9]
        ]

        self.Blinky_directions = [
            [0,-15,4], [15,0,9], [0,15,11], [15,0,3], [0,15,7],
            [-15,0,11], [0,15,3], [15,0,15], [0,-15,15], [15,0,3],
            [0,-15,11], [-15,0,3], [0,-15,11], [-15,0,3], [0,-15,3],
            [-15,0,7], [0,-15,3], [15,0,15], [0,15,15], [-15,0,3],
            [0,15,3], [-15,0,3], [0,-15,7], [-15,0,3], [0,15,7],
            [-15,0,11], [0,-15,7], [15,0,5]
        ]

        self.Inky_directions = [
            [30,0,2], [0,-15,4], [15,0,10], [0,15,7], [15,0,3],
            [0,-15,3], [15,0,3], [0,-15,15], [-15,0,15], [0,15,3],
            [15,0,15], [0,15,11], [-15,0,3], [0,-15,7], [-15,0,11],
            [0,15,3], [-15,0,11], [0,15,7], [-15,0,3], [0,-15,3],
            [-15,0,3], [0,-15,15], [15,0,15], [0,15,3], [-15,0,15],
            [0,15,11], [15,0,3], [0,-15,11], [15,0,11], [0,15,3], [15,0,1]
        ]

        self.Clyde_directions = [
            [-30,0,2], [0,-15,4], [15,0,5], [0,15,7], [-15,0,11],
            [0,-15,7], [-15,0,3], [0,15,7], [-15,0,7], [0,15,15],
            [15,0,15], [0,-15,3], [-15,0,11], [0,-15,7], [15,0,3],
            [0,-15,11], [15,0,9]
        ]

        self.pl = len(self.Pinky_directions) - 1
        self.bl = len(self.Blinky_directions) - 1
        self.il = len(self.Inky_directions) - 1
        self.cl = len(self.Clyde_directions) - 1
        
        self.reset()
    
    def reset(self):
        """Reset game to initial state"""
        self.all_sprites_list = pygame.sprite.Group()
        self.block_list = pygame.sprite.Group()
        self.monsta_list = pygame.sprite.Group()
        self.pacman_collide = pygame.sprite.Group()

        self.wall_list = self.setupRoomOne(self.all_sprites_list)
        self.gate = self.setupGate(self.all_sprites_list)

        # Reset ghost turn/step counters - same as original
        self.p_turn = 0
        self.p_steps = 0
        self.b_turn = 0
        self.b_steps = 0
        self.i_turn = 0
        self.i_steps = 0
        self.c_turn = 0
        self.c_steps = 0

        # Create Pacman - same as original with texture loading
        self.Pacman = Player(self.w, self.p_h, "images/Trollman.png")
        self.all_sprites_list.add(self.Pacman)
        self.pacman_collide.add(self.Pacman)

        # Create ghosts - same positions and textures as original
        self.Blinky = Ghost(self.w, self.b_h, "images/Blinky.png")
        self.monsta_list.add(self.Blinky)
        self.all_sprites_list.add(self.Blinky)

        self.Pinky = Ghost(self.w, self.m_h, "images/Pinky.png")
        self.monsta_list.add(self.Pinky)
        self.all_sprites_list.add(self.Pinky)

        self.Inky = Ghost(self.i_w, self.m_h, "images/Inky.png")
        self.monsta_list.add(self.Inky)
        self.all_sprites_list.add(self.Inky)

        self.Clyde = Ghost(self.c_w, self.m_h, "images/Clyde.png")
        self.monsta_list.add(self.Clyde)
        self.all_sprites_list.add(self.Clyde)

        # Create pellets - exact same logic as original
        for row in range(19):
            for column in range(19):
                if (row == 7 or row == 8) and (column == 8 or column == 9 or column == 10):
                    continue
                else:
                    block = Block(self.yellow, 4, 4)
                    block.rect.x = (30 * column + 6) + 26
                    block.rect.y = (30 * row + 6) + 26

                    b_collide = pygame.sprite.spritecollide(block, self.wall_list, False)
                    p_collide = pygame.sprite.spritecollide(block, self.pacman_collide, False)
                    if b_collide:
                        continue
                    elif p_collide:
                        continue
                    else:
                        self.block_list.add(block)
                        self.all_sprites_list.add(block)

        self.bll = len(self.block_list)
        self.score = 0
        self.done = False
        
        return self._get_state()

    def setupRoomOne(self, all_sprites_list):
        """Setup walls - exact same as original"""
        wall_list = pygame.sprite.Group()
        
        walls = [[0,0,6,600],
                 [0,0,600,6],
                 [0,600,606,6],
                 [600,0,6,606],
                 [300,0,6,66],
                 [60,60,186,6],
                 [360,60,186,6],
                 [60,120,66,6],
                 [60,120,6,126],
                 [180,120,246,6],
                 [300,120,6,66],
                 [480,120,66,6],
                 [540,120,6,126],
                 [120,180,126,6],
                 [120,180,6,126],
                 [360,180,126,6],
                 [480,180,6,126],
                 [180,240,6,126],
                 [180,360,246,6],
                 [420,240,6,126],
                 [240,240,42,6],
                 [324,240,42,6],
                 [240,240,6,66],
                 [240,300,126,6],
                 [360,240,6,66],
                 [0,300,66,6],
                 [540,300,66,6],
                 [60,360,66,6],
                 [60,360,6,186],
                 [480,360,66,6],
                 [540,360,6,186],
                 [120,420,366,6],
                 [120,420,6,66],
                 [480,420,6,66],
                 [180,480,246,6],
                 [300,480,6,66],
                 [120,540,126,6],
                 [360,540,126,6]]
        
        for item in walls:
            wall = Wall(item[0], item[1], item[2], item[3], self.blue)
            wall_list.add(wall)
            all_sprites_list.add(wall)
        
        return wall_list

    def setupGate(self, all_sprites_list):
        """Setup gate - exact same as original"""
        gate = pygame.sprite.Group()
        gate.add(Wall(282, 242, 42, 2, self.white))
        all_sprites_list.add(gate)
        return gate

    def step(self, action):
        """Take action and return (state, reward, done, info)"""
        if self.done:
            return self._get_state(), 0, True, {}
        
        # Convert action to Pacman movement
        self.Pacman.change_x = 0
        self.Pacman.change_y = 0
        
        if action == 0:    # UP
            self.Pacman.change_y = -30
        elif action == 1:  # DOWN  
            self.Pacman.change_y = 30
        elif action == 2:  # LEFT
            self.Pacman.change_x = -30
        elif action == 3:  # RIGHT
            self.Pacman.change_x = 30
        # action 4 would be STAY (no movement)

        # Update Pacman
        self.Pacman.update(self.wall_list, self.gate)

        # Update ghosts - exact same logic as original
        returned = self.Pinky.changespeed(self.Pinky_directions, False, self.p_turn, self.p_steps, self.pl)
        self.p_turn = returned[0]
        self.p_steps = returned[1]
        self.Pinky.changespeed(self.Pinky_directions, False, self.p_turn, self.p_steps, self.pl)
        self.Pinky.update(self.wall_list, False)

        returned = self.Blinky.changespeed(self.Blinky_directions, False, self.b_turn, self.b_steps, self.bl)
        self.b_turn = returned[0]
        self.b_steps = returned[1]
        self.Blinky.changespeed(self.Blinky_directions, False, self.b_turn, self.b_steps, self.bl)
        self.Blinky.update(self.wall_list, False)

        returned = self.Inky.changespeed(self.Inky_directions, False, self.i_turn, self.i_steps, self.il)
        self.i_turn = returned[0]
        self.i_steps = returned[1]
        self.Inky.changespeed(self.Inky_directions, False, self.i_turn, self.i_steps, self.il)
        self.Inky.update(self.wall_list, False)

        returned = self.Clyde.changespeed(self.Clyde_directions, "clyde", self.c_turn, self.c_steps, self.cl)
        self.c_turn = returned[0]
        self.c_steps = returned[1]
        self.Clyde.changespeed(self.Clyde_directions, "clyde", self.c_turn, self.c_steps, self.cl)
        self.Clyde.update(self.wall_list, False)

        # Check pellet collection - same as original
        blocks_hit_list = pygame.sprite.spritecollide(self.Pacman, self.block_list, True)
        
        # Calculate rewards
        reward = -1  # Small negative reward each step
        
        if len(blocks_hit_list) > 0:
            self.score += len(blocks_hit_list)
            reward += len(blocks_hit_list) * 10  # +10 per pellet

        # Check win condition
        if self.score == self.bll:
            reward += 1000  # Big reward for winning
            self.done = True

        # Check ghost collision
        monsta_hit_list = pygame.sprite.spritecollide(self.Pacman, self.monsta_list, False)
        if monsta_hit_list:
            reward = -500  # Big negative reward for dying
            self.done = True

        # Render if needed
        if self.render_mode:
            self._render()

        return self._get_state(), reward, self.done, {
            'score': self.score, 
            'total_pellets': self.bll
        }

    def _get_state(self):
        """Get state for AI - keep it simple"""
        state = []
        
        # Pacman position (normalized)
        state.append(self.Pacman.rect.x / 606)
        state.append(self.Pacman.rect.y / 606)
        
        # Ghost positions (normalized)  
        state.append(self.Blinky.rect.x / 606)
        state.append(self.Blinky.rect.y / 606)
        state.append(self.Pinky.rect.x / 606)
        state.append(self.Pinky.rect.y / 606)
        state.append(self.Inky.rect.x / 606)
        state.append(self.Inky.rect.y / 606)
        state.append(self.Clyde.rect.x / 606)
        state.append(self.Clyde.rect.y / 606)
        
        return np.array(state, dtype=np.float32)

    def _render(self):
        """Render game - same as original"""
        if not self.render_mode:
            return
            
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.close()
                
        self.screen.fill(self.black)

        self.wall_list.draw(self.screen)
        self.gate.draw(self.screen)
        self.all_sprites_list.draw(self.screen)
        self.monsta_list.draw(self.screen)

        text = self.font.render("Score: " + str(self.score) + "/" + str(self.bll), True, self.red)
        self.screen.blit(text, [10, 10])

        pygame.display.flip()
        self.clock.tick(self.fps)

    def render(self):
        """Public render method"""
        self._render()

    def close(self):
        """Close environment"""
        if self.render_mode:
            pygame.quit()

    def get_action_space_size(self):
        return 4  # UP, DOWN, LEFT, RIGHT

    def get_state_space_size(self):
        return 10  # pacman_x, pacman_y, 4 ghost positions


# Original classes - exactly same as before
class Wall(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, color):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface([width, height])
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.top = y
        self.rect.left = x

class Block(pygame.sprite.Sprite):
    def __init__(self, color, width, height):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface([width, height])
        self.image.fill((255,255,255))
        self.image.set_colorkey((255,255,255))
        pygame.draw.ellipse(self.image, color, [0, 0, width, height])
        self.rect = self.image.get_rect()

class Player(pygame.sprite.Sprite):
    change_x = 0
    change_y = 0
    
    def __init__(self, x, y, filename):
        pygame.sprite.Sprite.__init__(self)
        try:
            self.image = pygame.image.load(filename).convert()
        except:
            self.image = pygame.Surface([20, 20])
            self.image.fill((255, 255, 0))  # yellow fallback
        self.rect = self.image.get_rect()
        self.rect.top = y
        self.rect.left = x
        self.prev_x = x
        self.prev_y = y

    def prevdirection(self):
        self.prev_x = self.change_x
        self.prev_y = self.change_y

    def changespeed(self, x, y):
        self.change_x += x
        self.change_y += y

    def update(self, walls, gate):
        old_x = self.rect.left
        new_x = old_x + self.change_x
        prev_x = old_x + self.prev_x
        self.rect.left = new_x
        
        old_y = self.rect.top
        new_y = old_y + self.change_y
        prev_y = old_y + self.prev_y

        x_collide = pygame.sprite.spritecollide(self, walls, False)
        if x_collide:
            self.rect.left = old_x
        else:
            self.rect.top = new_y
            y_collide = pygame.sprite.spritecollide(self, walls, False)
            if y_collide:
                self.rect.top = old_y

        if gate != False:
            gate_hit = pygame.sprite.spritecollide(self, gate, False)
            if gate_hit:
                self.rect.left = old_x
                self.rect.top = old_y

class Ghost(Player):
    def changespeed(self, list, ghost, turn, steps, l):
        try:
            z = list[turn][2]
            if steps < z:
                self.change_x = list[turn][0]
                self.change_y = list[turn][1]
                steps += 1
            else:
                if turn < l:
                    turn += 1
                elif ghost == "clyde":
                    turn = 2
                else:
                    turn = 0
                self.change_x = list[turn][0]
                self.change_y = list[turn][1]
                steps = 0
            return [turn, steps]
        except IndexError:
            return [0, 0]



if __name__ == "__main__":
    pass