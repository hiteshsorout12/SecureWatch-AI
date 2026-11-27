# SecureWatch AI

**Intelligent Laptop Intruder Detection & Alert System**

SecureWatch AI is a Windows desktop security project designed to monitor suspicious login activity, detect potential intrusions and collect security evidence.

## Features

- Failed Windows login monitoring
- Successful login monitoring
- Face detection and face recognition
- Liveness detection
- Webcam and audio evidence capture
- USB device monitoring
- Behavioral monitoring
- Security alerts and event tracking
- Real-time web dashboard
- Remote security actions
- WebRTC communication
- PostgreSQL database integration

## Technology Stack

- Python
- Flask
- Flask-SocketIO
- OpenCV
- PostgreSQL
- HTML, CSS and JavaScript
- WebRTC

## Project Structure

| Directory | Purpose |
|---|---|
| `agent/` | Monitoring agent |
| `api/` | Flask API routes |
| `camera/` | Camera and audio modules |
| `dashboard/` | Web dashboard |
| `database/` | Database connection |
| `detection/` | Security event detection |
| `face_detection/` | Face detection |
| `face_recognition_module/` | Face recognition |
| `liveness_detection/` | Liveness verification |
| `models/` | Database models |
| `services/` | Application services |
| `tests/` | Automated tests |
| `verification/` | Verification modules |
| `webrtc/` | Real-time communication |

## Installation

1. Clone this repository.
2. Create a Python virtual environment.
3. Install dependencies from `requirements.txt`.
4. Configure your local environment variables.
5. Configure PostgreSQL.
6. Follow the project setup instructions before starting the application.

## Security and Privacy

- Never commit API keys, passwords or private certificates.
- Keep personal face images and biometric encodings outside the public repository.
- Do not commit captured evidence or private recordings.
- Use environment variables for sensitive configuration.
- Obtain appropriate consent before enabling camera, microphone or monitoring functionality.

## Disclaimer

This project is intended for authorized device security and educational purposes. Users are responsible for complying with applicable privacy laws and obtaining necessary permissions.

## License

License to be selected.
