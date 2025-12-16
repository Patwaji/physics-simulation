# Quick Reference Card - Physics Simulation Tool

## Installation (One-Time Setup)

```powershell
# Option 1: Automated (Windows)
setup.bat

# Option 2: Manual
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## Running the Application

```powershell
# Option 1: Quick run
run.bat

# Option 2: Manual
.\.venv\Scripts\Activate.ps1
python -m src.main
```

## Example Prompts

### Basic Examples
- `three bouncy balls`
- `a steel box`
- `five rubber spheres falling`
- `ten small marbles`

### With Motion
- `fast moving glass sphere`
- `slowly falling wooden block`
- `two spheres colliding`

### With Position
- `a ball at the top`
- `three boxes on the left`
- `five marbles at the center`

### With Materials
- `rubber ball` - Very bouncy
- `ice cube` - Super slippery
- `steel block` - Heavy and solid
- `foam sphere` - Light and bouncy
- `glass marble` - Smooth and breakable-looking

### With Size
- `tiny ball`
- `small box`
- `medium sphere`
- `large block`
- `huge cube`
- `giant marble`

### Advanced
- `five small rubber balls on ice`
- `two large steel boxes colliding slowly`
- `ten tiny glass marbles falling fast`

## GUI Controls

| Button | Action |
|--------|--------|
| **Simulate** | Start simulation with entered prompt |
| **Pause/Resume** | Freeze or continue simulation |
| **Reset** | Restart current scenario |
| **Cancel** | Clear and stop simulation |

## Keyboard Shortcuts

- `Enter` in prompt field = Simulate

## Materials Reference

| Material | Bounce | Friction | Weight |
|----------|--------|----------|--------|
| Bouncy | ⬆️⬆️⬆️⬆️ | ⬇️⬇️ | Medium |
| Rubber | ⬆️⬆️⬆️ | ⬆️⬆️ | Medium |
| Foam | ⬆️⬆️⬆️ | ⬆️⬆️ | Light |
| Plastic | ⬆️⬆️ | ⬆️⬆️ | Medium |
| Wood | ⬆️⬆️ | ⬆️⬆️⬆️ | Medium |
| Steel/Metal | ⬆️⬆️ | ⬇️ | Heavy |
| Glass | ⬇️ | ⬇️ | Heavy |
| Stone | ⬇️ | ⬆️⬆️⬆️ | Heavy |
| Concrete | ⬇️ | ⬆️⬆️⬆️ | Heavy |
| Ice | ⬇️ | ⬇️⬇️⬇️⬇️ | Medium |

## Shapes Available

- **Circles/Spheres**: `ball`, `sphere`, `marble`, `circle`
- **Boxes/Rectangles**: `box`, `block`, `cube`, `rectangle`, `square`

## Size Modifiers

- `tiny` = 0.3x
- `small` = 0.6x
- `medium` = 1.0x (default)
- `large` / `big` = 1.5x
- `huge` = 2.5x
- `giant` = 3.0x
- `massive` = 4.0x

## Position Keywords

- `top` - Upper area
- `bottom` - Lower area
- `left` - Left side
- `right` - Right side
- `center` / `middle` - Center

## Troubleshooting

### "Import Error: Box2D not found"
```powershell
pip install Box2D-kengz
```

### "Import Error: PyQt5 not found"
```powershell
pip install PyQt5 --force-reinstall
```

### "spaCy model not found"
```powershell
python -m spacy download en_core_web_sm
```

### Virtual environment issues
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Project Structure

```
src/
├── main.py          # Entry point
├── gui.py           # User interface
├── nlp_parser.py    # Language parsing
├── simulation.py    # Physics engine
└── renderer.py      # Visualization
```

## Information Display

The right panel shows:
- Number of objects
- Pause status
- Total energy (Joules)
- Per-object details:
  - Position (x, y)
  - Velocity (x, y)
  - Energy

## Tips for Best Results

1. **Be descriptive but simple**: "three bouncy balls" works better than complex sentences
2. **Use numbers**: "5 balls" is clearer than "several balls"
3. **Specify materials**: Materials affect behavior significantly
4. **Try different combinations**: Mix materials, sizes, and positions
5. **Watch the energy**: Total energy should be roughly conserved

## Performance Notes

- Optimal: Up to ~50 objects
- Good: 50-100 objects
- Slow: 100+ objects

## Getting Help

- Check `README.md` for overview
- Read `INSTALL.md` for setup issues
- See `ARCHITECTURE.md` for technical details
- Review `PROJECT_SUMMARY.md` for complete feature list

## Version

**Version 1.0.0** - Initial Release

---

**Ready to Simulate!** 🚀
