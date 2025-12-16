"""
PyQt5 GUI for Physics Simulation Tool
Main application window with prompt input and visualization.
"""

import sys
from typing import Optional

try:
    from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                                   QHBoxLayout, QPushButton, QLineEdit, QLabel,
                                   QTextEdit, QGroupBox, QSplitter)
    from PyQt5.QtCore import QTimer, Qt
    import pyqtgraph as pg
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    QMainWindow = object

from .nlp_parser import parse_prompt
from .simulation import PhysicsSimulation, create_simulation
from .renderer import SimulationRenderer


class PhysicsSimulatorGUI(QMainWindow):
    """Main GUI window for the physics simulator."""
    
    def __init__(self):
        """Initialize the GUI."""
        super().__init__()
        
        if not PYQT_AVAILABLE:
            raise ImportError("PyQt5 not installed. Install with: pip install PyQt5")
        
        self.simulation: Optional[PhysicsSimulation] = None
        self.renderer: Optional[SimulationRenderer] = None
        self.timer: Optional[QTimer] = None
        
        self.init_ui()
        self.setup_timer()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Physics Simulation Tool - Natural Language Interface")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Top section: Prompt input
        prompt_group = self._create_prompt_section()
        main_layout.addWidget(prompt_group)
        
        # Middle section: Splitter with visualization and info
        splitter = QSplitter(Qt.Horizontal)
        
        # Left: Visualization
        viz_widget = self._create_visualization_section()
        splitter.addWidget(viz_widget)
        
        # Right: Information panel
        info_widget = self._create_info_section()
        splitter.addWidget(info_widget)
        
        splitter.setStretchFactor(0, 3)  # Visualization takes 3/4
        splitter.setStretchFactor(1, 1)  # Info takes 1/4
        
        main_layout.addWidget(splitter)
        
        # Bottom section: Control buttons
        control_layout = self._create_control_section()
        main_layout.addLayout(control_layout)
        
        # Status bar
        self.statusBar().showMessage("Ready. Enter a physics scenario description above.")
    
    def _create_prompt_section(self) -> QGroupBox:
        """Create the prompt input section."""
        group = QGroupBox("Natural Language Input")
        layout = QVBoxLayout()
        
        # Instruction label
        instruction = QLabel(
            "Describe a physics scenario in plain English (e.g., 'three bouncy balls falling', "
            "'a box sliding on ice', 'two spheres colliding'):"
        )
        instruction.setWordWrap(True)
        layout.addWidget(instruction)
        
        # Prompt input
        input_layout = QHBoxLayout()
        self.prompt_input = QLineEdit()
        self.prompt_input.setPlaceholderText("Enter your physics scenario here...")
        self.prompt_input.returnPressed.connect(self.on_simulate_clicked)
        input_layout.addWidget(self.prompt_input)
        
        self.simulate_button = QPushButton("Simulate")
        self.simulate_button.clicked.connect(self.on_simulate_clicked)
        self.simulate_button.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
        input_layout.addWidget(self.simulate_button)
        
        layout.addLayout(input_layout)
        
        # Examples
        examples_label = QLabel(
            "<b>Examples:</b> 'five rubber balls', 'a steel box falling', "
            "'two large spheres colliding slowly', 'ten small marbles on ice'"
        )
        examples_label.setWordWrap(True)
        examples_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(examples_label)
        
        group.setLayout(layout)
        return group
    
    def _create_visualization_section(self) -> QWidget:
        """Create the visualization section."""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Title
        title = QLabel("Simulation Visualization")
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title)
        
        # PyQtGraph plot widget
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('w')
        layout.addWidget(self.plot_widget)
        
        return widget
    
    def _create_info_section(self) -> QWidget:
        """Create the information panel section."""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Title
        title = QLabel("Simulation Information")
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title)
        
        # Info text area
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setStyleSheet("background-color: #f0f0f0; font-family: monospace;")
        layout.addWidget(self.info_text)
        
        return widget
    
    def _create_control_section(self) -> QHBoxLayout:
        """Create the control buttons section."""
        layout = QHBoxLayout()
        
        # Pause/Resume button
        self.pause_button = QPushButton("Pause")
        self.pause_button.clicked.connect(self.on_pause_clicked)
        self.pause_button.setEnabled(False)
        layout.addWidget(self.pause_button)
        
        # Reset button
        self.reset_button = QPushButton("Reset")
        self.reset_button.clicked.connect(self.on_reset_clicked)
        self.reset_button.setEnabled(False)
        layout.addWidget(self.reset_button)
        
        # Cancel button
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.on_cancel_clicked)
        self.cancel_button.setEnabled(False)
        self.cancel_button.setStyleSheet("background-color: #f44336; color: white;")
        layout.addWidget(self.cancel_button)
        
        # Add stretch to push buttons to the left
        layout.addStretch()
        
        return layout
    
    def setup_timer(self):
        """Setup the animation timer."""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_simulation)
        self.timer.setInterval(16)  # ~60 FPS
    
    def on_simulate_clicked(self):
        """Handle simulate button click."""
        prompt = self.prompt_input.text().strip()
        
        if not prompt:
            self.statusBar().showMessage("Please enter a scenario description.", 3000)
            return
        
        # Parse the prompt
        try:
            config = parse_prompt(prompt)
            self.statusBar().showMessage(f"Parsing: '{prompt}'...")
            
            # Create simulation
            self.create_new_simulation(config)
            
            self.statusBar().showMessage(f"Simulating: '{prompt}'", 5000)
            
        except Exception as e:
            self.statusBar().showMessage(f"Error: {str(e)}", 5000)
            self.info_text.append(f"<span style='color: red;'>Error parsing prompt: {str(e)}</span>")
    
    def create_new_simulation(self, config: dict):
        """Create and start a new simulation."""
        # Cancel existing simulation
        if self.simulation:
            self.on_cancel_clicked()
        
        try:
            # Create simulation
            self.simulation = create_simulation(config)
            
            # Create renderer
            self.renderer = SimulationRenderer(self.plot_widget)
            self.renderer.render_boundaries(self.simulation.bodies)
            
            # Update info
            self.update_info_display()
            
            # Enable controls
            self.pause_button.setEnabled(True)
            self.reset_button.setEnabled(True)
            self.cancel_button.setEnabled(True)
            
            # Start timer
            self.timer.start()
            
        except Exception as e:
            self.statusBar().showMessage(f"Error creating simulation: {str(e)}", 5000)
            self.info_text.append(f"<span style='color: red;'>Error: {str(e)}</span>")
    
    def update_simulation(self):
        """Update simulation and rendering."""
        if not self.simulation or not self.renderer:
            return
        
        try:
            # Step physics
            self.simulation.step()
            
            # Render
            bodies = self.simulation.get_bodies()
            self.renderer.render_bodies(bodies)
            
            # Update info periodically (every 10 frames)
            if not hasattr(self, '_frame_count'):
                self._frame_count = 0
            
            self._frame_count += 1
            if self._frame_count % 10 == 0:
                self.update_info_display()
            
        except Exception as e:
            self.timer.stop()
            self.statusBar().showMessage(f"Simulation error: {str(e)}", 5000)
    
    def update_info_display(self):
        """Update the information display."""
        if not self.simulation:
            return
        
        bodies = self.simulation.get_bodies()
        
        info_lines = []
        info_lines.append("<b>Simulation Status</b>")
        info_lines.append(f"Objects: {len(bodies)}")
        info_lines.append(f"Paused: {self.simulation.paused}")
        info_lines.append("")
        
        # Total energy
        total_energy = self.simulation.get_total_energy()
        info_lines.append(f"<b>Total Energy: {total_energy:.2f} J</b>")
        info_lines.append("")
        
        # Individual object info
        info_lines.append("<b>Objects:</b>")
        for i, body in enumerate(bodies[:5], 1):  # Show first 5 objects
            info = self.simulation.get_body_info(body)
            material = body.userData.get('material', 'unknown')
            shape = body.userData.get('shape', 'unknown')
            
            info_lines.append(f"<b>Object {i}</b> ({material} {shape})")
            info_lines.append(f"  Position: ({info['position'][0]:.2f}, {info['position'][1]:.2f})")
            info_lines.append(f"  Velocity: ({info['velocity'][0]:.2f}, {info['velocity'][1]:.2f})")
            info_lines.append(f"  Energy: {info['total_energy']:.2f} J")
            info_lines.append("")
        
        if len(bodies) > 5:
            info_lines.append(f"... and {len(bodies) - 5} more objects")
        
        self.info_text.setHtml("<br>".join(info_lines))
    
    def on_pause_clicked(self):
        """Handle pause/resume button click."""
        if not self.simulation:
            return
        
        self.simulation.toggle_pause()
        
        if self.simulation.paused:
            self.pause_button.setText("Resume")
            self.statusBar().showMessage("Simulation paused", 2000)
        else:
            self.pause_button.setText("Pause")
            self.statusBar().showMessage("Simulation resumed", 2000)
        
        self.update_info_display()
    
    def on_reset_clicked(self):
        """Handle reset button click."""
        if not self.simulation:
            return
        
        # Re-parse and recreate simulation
        prompt = self.prompt_input.text().strip()
        if prompt:
            config = parse_prompt(prompt)
            self.create_new_simulation(config)
            self.statusBar().showMessage("Simulation reset", 2000)
    
    def on_cancel_clicked(self):
        """Handle cancel button click."""
        # Stop timer
        if self.timer:
            self.timer.stop()
        
        # Clear simulation
        if self.simulation:
            self.simulation.clear_all()
            self.simulation = None
        
        # Clear renderer
        if self.renderer:
            self.renderer.clear()
            self.renderer = None
        
        # Disable controls
        self.pause_button.setEnabled(False)
        self.reset_button.setEnabled(False)
        self.cancel_button.setEnabled(False)
        self.pause_button.setText("Pause")
        
        # Clear info
        self.info_text.clear()
        
        self.statusBar().showMessage("Simulation cancelled", 2000)
    
    def closeEvent(self, event):
        """Handle window close event."""
        self.on_cancel_clicked()
        event.accept()


def run_gui():
    """Run the GUI application."""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern look
    
    window = PhysicsSimulatorGUI()
    window.show()
    
    sys.exit(app.exec_())
