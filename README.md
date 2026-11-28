# REVTHON (Project Revision Multiversal Language)

> **"Built on Python like Python was built on C"**  
> An ultra-fast, multiversal programming language designed for **Project Revision**. Revthon evolves the legacy `.ztr` format (HTA + BAT + VBS hybrid) into a modern, unified, and expansive language capable of coding 3D games, system automation, and cyberpunk interfaces in single script files.

---

## 🌟 Key Features

1. **Multiversal Polyglot Engine**:
   - Native **Batch / Shell** execution (`bat { ... }` or `$ <command>`).
   - Native **VBScript** execution (`vbs { ... }` via Windows Script Host / COM).
   - Native **HTA** visual GUI rendering (`hta { ... }` via MSHTA).
   - Native **Reactive Cyberpunk UI** (`gui { ... }`).
   - Full backward compatibility for `.ztr` files!

2. **Ultra-High Level Game Engine (`rev.game`)**:
   - Built directly on **Panda3D & Ursina**.
   - Create a **full 3D open-world GTA game in 1 script** (`revthon gta` or `examples/gta_vice_revision.rev`)!
   - Comes with procedural city generation, drivable sports cars, physics, drift, nitro, 3rd-person follow camera, minimap radar, wanted level system, and in-game radio.

3. **Modern, Expressive Syntax**:
   - `fn name(args):` or `def name(args):`
   - Variable declarations: `let`, `var`, `const`
   - String interpolation: `$"Logged in as {user}"`
   - Pipeline operator: `data |> filter |> sort`
   - Comments with `//` or `#`

4. **Dedicated Terminal Suite & Windows Integration**:
   - Global CLI commands: `revthon` and `rev`.
   - Windows Registry file associations for `.rev` and `.ztr`.
   - Standalone `.exe` compiler (`revthon build <file>`).

---

## 🚀 Quick Start & Terminal Commands

```bash
# Run any Revthon script or legacy .ztr file
revthon run examples/hello_world.rev
revthon run examples/multiverse_demo.ztr

# Launch the 1-script open-world 3D GTA engine
revthon gta

# Start the interactive Cyberpunk REPL
revthon repl

# Verify and test any multiversal .ztr file
revthon test-ztr legacy_multiverse.ztr

# Scaffold a new Revthon project
revthon init my_project

# Compile any Revthon script into a standalone Windows .exe
revthon build main.rev

# Install to Windows PATH & File Associations (.rev & .ztr)
revthon install
```

---

## 🎮 The 1-Script GTA Open-World Game

Imagine coding GTA VI in a single script:

```revthon
// gta_vice_revision.rev
echo "Initializing GTA: Vice Revision..."
rev.game.launch_gta_world(title="GTA: Vice Revision // Revthon 1-Script Engine")
```

Run with:
```bash
revthon gta
```
