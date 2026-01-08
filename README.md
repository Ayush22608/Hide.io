# Hide.io - Secure Storage Application

A secure storage application built with PyQt5 that provides encrypted file storage and backup capabilities.

## Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

## Installation

1. **Install Python dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

   Or install manually:
   ```bash
   pip install PyQt5 cryptography requests
   ```

## Running the Application

1. **Run the application:**

   ```bash
   python main.py
   ```

   Or alternatively:
   ```bash
   python app.py
   ```

## Project Structure

- `main.py` - Application entry point
- `app.py` - Main application class
- `screens/` - UI screens (signup, login, home, vault, backup, settings, activity)
- `components/` - Reusable UI components
- `utils/` - Utility modules (encryption, backup, authentication, etc.)

## Features

- Secure user authentication
- Encrypted file storage
- Remote backup capabilities
- Activity logging
- Settings management

## Building an Executable

If you want to build a standalone executable, you can use PyInstaller with the provided `main.spec` file:

```bash
pip install pyinstaller
pyinstaller main.spec
```

The executable will be created in the `dist/` directory.


