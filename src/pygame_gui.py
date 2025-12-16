"""
Pygame GUI for Physics Simulation
Interactive interface with text input, buttons, and live simulation display.
"""

import pygame
import sys
import os
from typing import Optional
from dotenv import load_dotenv
from .pygame_renderer import PygameRenderer, UI_BG_COLOR, UI_TEXT_COLOR, UI_BUTTON_COLOR, UI_BUTTON_HOVER_COLOR, UI_INPUT_BG_COLOR

# Use regex-based parser (Gemini disabled for now)
from .nlp_parser import parse_prompt
print("Using regex-based natural language parser")

from .simulation import PhysicsSimulation, create_simulation

# Load environment variables from .env file
load_dotenv()


class Button:
    """Simple button widget."""
    
    def __init__(self, x: int, y: int, width: int, height: int, text: str, font: pygame.font.Font):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.color = UI_BUTTON_COLOR
        self.hover_color = UI_BUTTON_HOVER_COLOR
        self.is_hovered = False
    
    def draw(self, screen: pygame.Surface):
        """Draw the button."""
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, UI_TEXT_COLOR, self.rect, 2, border_radius=5)
        
        text_surface = self.font.render(self.text, True, UI_TEXT_COLOR)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle mouse events. Returns True if clicked."""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False


class TextInput:
    """Text input widget."""
    
    def __init__(self, x: int, y: int, width: int, height: int, font: pygame.font.Font, placeholder: str = ""):
        self.rect = pygame.Rect(x, y, width, height)
        self.font = font
        self.text = ""
        self.placeholder = placeholder
        self.active = False
        self.cursor_visible = True
        self.cursor_timer = 0
    
    def draw(self, screen: pygame.Surface):
        """Draw the text input."""
        # Background
        color = (70, 70, 90) if self.active else UI_INPUT_BG_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, UI_TEXT_COLOR if self.active else (100, 100, 120), self.rect, 2, border_radius=5)
        
        # Text
        display_text = self.text if self.text else self.placeholder
        text_color = UI_TEXT_COLOR if self.text else (120, 120, 140)
        text_surface = self.font.render(display_text, True, text_color)
        
        # Clip text to fit in box
        text_rect = text_surface.get_rect(midleft=(self.rect.x + 10, self.rect.centery))
        screen.blit(text_surface, text_rect, area=pygame.Rect(0, 0, self.rect.width - 20, text_surface.get_height()))
        
        # Cursor
        if self.active and self.cursor_visible:
            cursor_x = text_rect.right + 2
            cursor_y1 = self.rect.centery - 10
            cursor_y2 = self.rect.centery + 10
            pygame.draw.line(screen, UI_TEXT_COLOR, (cursor_x, cursor_y1), (cursor_x, cursor_y2), 2)
    
    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        """Handle input events. Returns text if Enter is pressed."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                result = self.text
                self.text = ""
                return result
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_ESCAPE:
                self.active = False
            elif len(self.text) < 100:  # Limit length
                self.text += event.unicode
        return None
    
    def update(self, dt: float):
        """Update cursor blinking."""
        self.cursor_timer += dt
        if self.cursor_timer >= 0.5:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0


class PhysicsSimulatorApp:
    """Main Pygame application for physics simulation."""
    
    def __init__(self):
        """Initialize the application."""
        self.renderer = PygameRenderer()
        self.simulation: Optional[PhysicsSimulation] = None
        self.running = True
        self.paused = False
        self.show_trails = True
        
        # UI elements
        ui_y = self.renderer.sim_area_height + 10
        ui_x = 20
        
        self.text_input = TextInput(
            ui_x, ui_y, 
            800, 40, 
            self.renderer.font,
            "Enter physics scenario (e.g., 'two balls colliding at 10m/s')..."
        )
        
        button_y = ui_y + 50
        button_width = 120
        button_spacing = 10
        
        self.simulate_button = Button(
            ui_x, button_y, button_width, 35, 
            "Simulate", self.renderer.font
        )
        
        self.pause_button = Button(
            ui_x + button_width + button_spacing, button_y, button_width, 35,
            "Pause", self.renderer.font
        )
        
        self.reset_button = Button(
            ui_x + (button_width + button_spacing) * 2, button_y, button_width, 35,
            "Reset", self.renderer.font
        )
        
        self.trails_button = Button(
            ui_x + (button_width + button_spacing) * 3, button_y, button_width, 35,
            "Trails: ON", self.renderer.font
        )
        
        self.quit_button = Button(
            ui_x + (button_width + button_spacing) * 4, button_y, button_width, 35,
            "Quit", self.renderer.font
        )
        
        # Status text
        self.status_text = "Ready! Enter a physics scenario to simulate."
        self.current_prompt = ""
    
    def handle_simulate(self, prompt: str):
        """Handle simulation request."""
        if not prompt.strip():
            self.status_text = "Please enter a simulation scenario!"
            return
        
        try:
            self.status_text = f"Simulating: {prompt}"
            self.current_prompt = prompt
            
            # Parse prompt
            config = parse_prompt(prompt)
            
            # Create simulation
            self.simulation = create_simulation(config)
            self.paused = False
            self.renderer.clear_trails()
            
            self.status_text = f"Running: {prompt}"
        except Exception as e:
            self.status_text = f"Error: {str(e)}"
            print(f"Simulation error: {e}")
    
    def handle_pause(self):
        """Toggle pause state."""
        self.paused = not self.paused
        self.pause_button.text = "Resume" if self.paused else "Pause"
    
    def handle_reset(self):
        """Reset the current simulation."""
        if self.current_prompt:
            self.handle_simulate(self.current_prompt)
        else:
            self.simulation = None
            self.status_text = "Ready! Enter a physics scenario to simulate."
            self.renderer.clear_trails()
    
    def handle_toggle_trails(self):
        """Toggle motion trails."""
        self.show_trails = not self.show_trails
        self.trails_button.text = f"Trails: {'ON' if self.show_trails else 'OFF'}"
        if not self.show_trails:
            self.renderer.clear_trails()
    
    def draw_ui(self):
        """Draw UI panel at bottom."""
        # UI background
        ui_rect = pygame.Rect(0, self.renderer.sim_area_height, self.renderer.width, 150)
        pygame.draw.rect(self.renderer.screen, UI_BG_COLOR, ui_rect)
        pygame.draw.line(self.renderer.screen, (100, 100, 120), 
                        (0, self.renderer.sim_area_height), 
                        (self.renderer.width, self.renderer.sim_area_height), 2)
        
        # Text input
        self.text_input.draw(self.renderer.screen)
        
        # Buttons
        self.simulate_button.draw(self.renderer.screen)
        self.pause_button.draw(self.renderer.screen)
        self.reset_button.draw(self.renderer.screen)
        self.trails_button.draw(self.renderer.screen)
        self.quit_button.draw(self.renderer.screen)
        
        # Status text
        status_surface = self.renderer.small_font.render(self.status_text, True, UI_TEXT_COLOR)
        self.renderer.screen.blit(status_surface, (self.renderer.width - status_surface.get_width() - 20, 
                                                   self.renderer.sim_area_height + 15))
        
        # Simulation info
        if self.simulation:
            info_x = self.renderer.width - 200
            info_y = self.renderer.sim_area_height + 50
            
            # Object count
            obj_count = len([b for b in self.simulation.bodies 
                           if b.userData and b.userData.get('type') not in ['boundary', 'slope']])
            info_text = [
                f"Objects: {obj_count}",
                f"FPS: {self.renderer.get_fps()}",
                f"Paused: {self.paused}"
            ]
            
            for i, text in enumerate(info_text):
                text_surface = self.renderer.small_font.render(text, True, UI_TEXT_COLOR)
                self.renderer.screen.blit(text_surface, (info_x, info_y + i * 20))
    
    def run(self):
        """Main application loop."""
        print("=" * 50)
        print("Physics Simulation Tool - Natural Language Interface")
        print("=" * 50)
        print("\nStarting Pygame application...")
        print("\nTech Stack:")
        print("  - Physics Engine: Box2D")
        print("  - GUI: Pygame")
        print("  - Rendering: Hardware Accelerated")
        print("\nEnter physics scenarios in natural language!")
        print("=" * 50)
        
        while self.running:
            dt = self.renderer.clock.tick(self.renderer.fps) / 1000.0
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                # Text input
                result = self.text_input.handle_event(event)
                if result:
                    self.handle_simulate(result)
                
                # Buttons
                if self.simulate_button.handle_event(event):
                    self.handle_simulate(self.text_input.text)
                    self.text_input.text = ""
                
                if self.pause_button.handle_event(event):
                    self.handle_pause()
                
                if self.reset_button.handle_event(event):
                    self.handle_reset()
                
                if self.trails_button.handle_event(event):
                    self.handle_toggle_trails()
                
                if self.quit_button.handle_event(event):
                    self.running = False
            
            # Update text input
            self.text_input.update(dt)
            
            # Update simulation
            if self.simulation and not self.paused:
                self.simulation.step()
            
            # Clear screen
            self.renderer.screen.fill((20, 20, 30))
            
            # Draw grid
            self.renderer.draw_grid()
            
            # Draw ground
            self.renderer.draw_ground()
            
            # Draw simulation
            if self.simulation:
                self.renderer.render_bodies(self.simulation.bodies, self.show_trails)
            
            # Draw UI
            self.draw_ui()
            
            # Update display
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()
