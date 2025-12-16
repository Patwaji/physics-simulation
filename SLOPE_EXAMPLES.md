# Slope and Incline Examples

## ✅ FIXED: Slope Parsing

The parser now correctly understands slopes, inclines, and ramps!

### Problem Before
- "a ball running down a slope of 45 degrees" → Created 45 balls (wrong!)
- Number in "degrees" was treated as object count

### Solution
- Parser now recognizes slope keywords: `slope`, `incline`, `ramp`, `down`
- Angle numbers (with "degrees") are not treated as object counts
- Creates proper inclined surfaces with specified angles

## 🎢 Slope Prompt Examples

### Basic Slopes
```
a ball rolling down a slope
a sphere on an incline
a box sliding down a ramp
```

### With Angles
```
a ball running down a slope of 45 degrees
a sphere on a 30 degree incline
a box on a ramp of 60 degrees
```

### With Materials (Ball)
```
a rubber ball rolling down a slope
a steel sphere on an incline of 45 degrees
an ice cube sliding down a 30 degree ramp
```

### With Materials (Slope)
```
a ball on an ice slope
a sphere on a wooden incline
a box on a concrete ramp
```

### With Size
```
a small ball on a 45 degree slope
a large sphere rolling down an incline
a tiny marble on a steep ramp
```

### Advanced Combinations
```
a small rubber ball on an ice slope of 45 degrees
a large steel sphere on a 30 degree wooden incline
three small marbles on a steep slope
```

## 🎯 How It Works

1. **Parser detects slope keywords** (`slope`, `incline`, `ramp`, `down`)
2. **Extracts angle** from "X degrees" pattern (default: 30°)
3. **Creates one object** (ignores angle number as count)
4. **Positions object** at top of slope (-8, 6)
5. **Creates slope** as static body at specified angle
6. **Applies physics** - ball rolls down naturally!

## 📐 Angle Guide

- **15-30°** - Gentle slope (slow roll)
- **30-45°** - Moderate slope (classic physics demo)
- **45-60°** - Steep slope (fast descent)
- **60-75°** - Very steep (near vertical)

## 🎮 Try These Now!

Close the current simulation (Cancel button) and try:

1. `a ball running down a slope of 45 degrees`
   - ✅ Should create 1 ball and 1 slope

2. `a rubber ball on a 30 degree incline`
   - Watch it bounce as it rolls!

3. `three small marbles on a steep slope`
   - Multiple objects on the same slope

4. `a steel sphere on an ice slope of 60 degrees`
   - Very slippery, fast descent!

## 🔧 Supported Features

✅ Single or multiple objects on slopes
✅ Angle specification (0-90 degrees)
✅ Different materials for balls and slopes
✅ Object sizes (tiny, small, large, etc.)
✅ Realistic rolling physics with friction
✅ Collision with slope boundaries

## 📚 Physics Concepts

- **Gravity** pulls objects down
- **Friction** (material-dependent) affects rolling speed
- **Angle** determines acceleration
- **Restitution** (bounciness) affects bouncing
- **Rolling motion** - objects rotate as they descend

## 🎓 Educational Uses

Perfect for demonstrating:
- Inclined plane physics
- Friction and rolling resistance
- Acceleration on slopes
- Energy conservation (PE → KE)
- Effect of angle on motion

---

**Now your slopes work correctly!** 🎢✨
