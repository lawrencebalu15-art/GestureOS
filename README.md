# GestureOS

**Control your computer and smart TV using hand gestures.**

GestureOS is a Python-based, computer-vision-powered gesture control system that enables hands-free interaction with a computer and a compatible smart TV using real-time hand tracking.

The project uses a webcam to detect hand landmarks, recognize gestures, and translate them into control commands.

## Features

### Computer Control
- Real-time hand tracking.
- Gesture-based cursor movement.
- Mouse click and right-click.
- Drag-and-drop interaction.
- Gesture-based scrolling.

### Smart TV Control
- Connect to a Toshiba VIDAA Smart TV over a local network.
- Increase volume using thumbs-up.
- Decrease volume using thumbs-down.
- Toggle mute using a closed fist.
- Stabilize gesture recognition to reduce accidental actions.

### Gesture Recognition
- Real-time hand landmark detection.
- Geometry-based gesture classification.
- Six-frame gesture stabilization for TV controls.
- Neutral-state detection.
- Gesture transition handling.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| OpenCV | Camera input and image processing |
| MediaPipe | Hand landmark detection |
| PyAutoGUI | Computer interaction |
| UPnP / DLNA | Smart TV communication |

## Project Structure

```text
GestureOS/
├── core/
│   ├── cursor_controller.py
│   ├── gesture_recognition.py
│   └── hand_tracking.py
├── models/
│   └── hand_landmarker.task
├── utils/
│   └── drawing.py
├── .gitignore
├── calibrate_gestures.py
├── main.py
├── tv_controller.py
└── tv_test.py
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/lawrencebalu15-art/GestureOS.git
cd GestureOS
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

Install the dependencies listed in `requirements.txt` once the dependency manifest is added to the project.

### 4. Run GestureOS

```bash
python3 main.py
```

## Keyboard Controls

| Key | Action |
|---|---|
| `C` | Switch to Computer Mode |
| `T` | Switch to TV Mode |
| `Q` | Exit GestureOS |
| `ESC` | Exit GestureOS |

## Smart TV Compatibility

The current TV integration has been tested with a Toshiba VIDAA Smart TV over a local network.

The implementation uses UPnP/DLNA RenderingControl for volume and mute operations.

Other television brands and models have not yet been validated.

## Current Development Status

- [x] Real-time hand tracking
- [x] Computer gesture recognition
- [x] Cursor and mouse control
- [x] TV volume control
- [x] TV mute control
- [x] Gesture stabilization
- [x] Gesture robustness testing
- [ ] TV directional navigation
- [ ] TV OK / Select control
- [ ] TV Back / Home control
- [ ] Expanded device compatibility

## Roadmap

1. Expand smart TV gesture controls.
2. Improve device compatibility.
3. Introduce configurable gesture mappings.
4. Improve application architecture and documentation.
5. Build a polished user interface.

## Contributing

Contributions, suggestions, and improvements are welcome.

Feel free to fork the repository and submit a pull request.

## License

License information will be added in a future update.

---

**GestureOS — Interact with technology through gestures.**