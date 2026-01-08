# 🔒 Hide.io - Secure Storage Application

<div align="center">

![Hide.io Logo](icon.png)

**A desktop application for secure, encrypted file storage with military-grade cryptography**

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![PyQt5](https://img.shields.io/badge/PyQt5-5.15+-green.svg)](https://www.riverbankcomputing.com/software/pyqt/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 📖 Overview

**Hide.io** is a professional desktop application that provides secure, encrypted file storage with a zero-knowledge architecture. Built with PyQt5, it offers a modern, intuitive interface for protecting sensitive files using industry-standard AES-256 encryption (Fernet).

### What Makes Hide.io Special?

- **🔐 Zero-Knowledge Architecture**: Your encryption keys are derived from your credentials - even the application cannot access your data without proper authentication
- **🛡️ Military-Grade Encryption**: AES-256 encryption using the Fernet symmetric encryption scheme
- **☁️ Remote Backup**: Securely backup your encrypted vault to remote servers with SSL/TLS certificate verification
- **📊 Activity Monitoring**: Encrypted authentication logs with account lockout protection
- **🎨 Modern UI**: Professional dark-themed interface with responsive layouts

---

## 🎯 What This Application Does

### Core Functionality

1. **Secure File Encryption**
   - Encrypt files of any type (documents, images, videos, audio, archives)
   - Automatic file categorization for easy organization
   - Encrypted filename storage to protect metadata
   - Bulk operations for multiple files

2. **User Authentication**
   - PIN or Password-based authentication
   - SHA-256 hashed credentials (never stored in plain text)
   - Encrypted passphrase storage
   - Account lockout after 5 failed attempts (15-minute lockout)

3. **Vault Management**
   - Organized file storage by category
   - File statistics and metadata tracking
   - Quick access to encrypted files
   - Secure file deletion

4. **Remote Backup**
   - Upload encrypted vault backups to remote servers
   - 50 MB storage quota per device
   - Backup integrity verification using SHA-256 hashing
   - Restore backups to recover encrypted files

5. **Activity Logging**
   - Encrypted authentication logs
   - Success/failure tracking
   - Activity statistics and filtering
   - Security event monitoring

---

## 🏗️ How It Works

### Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    User Interface (PyQt5)               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐│
│  │  Vault   │  │  Backup  │  │ Activity │  │Settings ││
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘│
└─────────────────────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
┌────────▼────┐  ┌──────▼──────┐  ┌────▼─────────┐
│ Encryption  │  │  Backup     │  │ Authentication│
│  Manager    │  │  Manager    │  │   Logger     │
└─────────────┘  └─────────────┘  └──────────────┘
         │               │               │
         └───────────────┼───────────────┘
                         │
              ┌──────────▼──────────┐
              │  Cryptography Layer │
              │  (Fernet/AES-256)   │
              └─────────────────────┘
```

### Security Implementation

#### 1. **Key Derivation & Management**
```
User Credential (PIN/Password)
    ↓
SHA-256 Hash
    ↓
Fernet Key Generation
    ↓
Encrypted Passphrase Storage
```

- User credentials are hashed using SHA-256
- Encryption passphrase is generated using `secrets.token_urlsafe(32)`
- Passphrase is encrypted using the credential-derived key
- Keys are never stored in plain text

#### 2. **File Encryption Process**
```
Original File
    ↓
Read File Data (Binary)
    ↓
Fernet Encryption (AES-256)
    ↓
Encrypted File (.enc)
    ↓
Store in Vault + Update Metadata
```

- Files are encrypted using Fernet (AES-128 in CBC mode with HMAC)
- Filenames are encrypted separately
- Metadata (original name, size, category, date) stored in JSON
- Encrypted files stored in categorized directories

#### 3. **Authentication Flow**
```
User Input (PIN/Password)
    ↓
SHA-256 Hash
    ↓
Compare with Stored Hash
    ↓
If Valid: Decrypt Passphrase
    ↓
Verify with Verification File
    ↓
Grant Access to Vault
```

- Credentials verified against stored hash
- Passphrase decrypted only on successful authentication
- Verification file ensures passphrase correctness
- Failed attempts logged and tracked

#### 4. **Remote Backup System**
```
Vault Files + Metadata
    ↓
Create ZIP Archive
    ↓
Encrypt with Passphrase
    ↓
Generate SHA-256 Hash
    ↓
Upload to Remote Server (HTTPS)
    ↓
Store with Backup Key (Device ID + Passphrase Hash)
```

- Backups encrypted before upload
- Device-specific backup keys prevent cross-device access
- SSL/TLS certificate pinning for secure communication
- Integrity verification using hash comparison

---

## 🖼️ Screenshots

### Vault Homepage
The main vault interface where users can view, organize, and manage their encrypted files.

![Vault Homepage](screenshots/vault_homepage.png)

*Features shown:*
- File category filters (All Files, Documents, Images, Videos, Audio, Archives, Others)
- File statistics display
- Encrypted file cards with thumbnails
- Quick actions (Decrypt, Delete)
- Add File/Folder buttons

### Backup Management
The remote backup interface for managing encrypted vault backups.

![Backup Page](screenshots/backup_page.png)

*Features shown:*
- Storage quota display (Used/Available/Backup Count)
- Create and upload backup functionality
- Stored backups list
- Backup restore and delete options

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.7 or higher**
- **pip** (Python package installer)
- **Git** (for cloning the repository)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Ayush22608/Hide.io.git
   cd Hide.io
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   Or install manually:
   ```bash
   pip install PyQt5 cryptography requests
   ```

3. **Run the application:**
   ```bash
   python main.py
   ```

### First-Time Setup

1. **Create Account**: On first launch, you'll be prompted to create an account
   - Choose between PIN (4-6 digits) or Password (minimum 8 characters)
   - A unique encryption passphrase will be generated and shown once (save it securely!)
   
2. **Add Files**: Click "Add File" or "Add Folder" to encrypt and store files
   
3. **Access Files**: Use the decrypt button to restore files to your Downloads folder

---

## 📁 Project Structure

```
Hide.io/
│
├── main.py                 # Application entry point
├── app.py                  # Main application class (QStackedWidget)
├── requirements.txt       # Python dependencies
├── icon.png               # Application icon
├── main.spec              # PyInstaller configuration
│
├── screens/                # UI Screens
│   ├── auth_screen.py     # Authentication/login screen
│   ├── signup_screen.py   # User registration screen
│   ├── home_screen.py     # Main container with navigation
│   ├── vault_page.py      # File vault interface
│   ├── backup_page.py     # Remote backup management
│   ├── activity_page.py   # Authentication activity logs
│   └── settings_page.py   # User settings and configuration
│
├── components/             # Reusable UI Components
│   └── option_card.py     # Custom radio button card component
│
├── utils/                 # Core Functionality
│   ├── user_config.py     # User account management
│   ├── file_encryption.py # File encryption/decryption
│   ├── backup_manager.py  # Backup creation and restoration
│   ├── remote_backup_client.py  # API client for remote backups
│   ├── auth_logger.py     # Encrypted authentication logging
│   ├── device_id.py        # Device identification
│   └── constants.py        # UI constants and styling
│
└── screenshots/            # Application screenshots
```

---

## 🔑 Key Features Explained

### 1. **Secure Authentication**
- **PIN/Password Protection**: Choose between numeric PIN or alphanumeric password
- **Hashed Storage**: Credentials stored as SHA-256 hashes (one-way encryption)
- **Account Lockout**: Automatic lockout after 5 failed attempts (15 minutes)
- **Encrypted Logs**: All authentication attempts logged in encrypted format

### 2. **File Encryption**
- **AES-256 Encryption**: Industry-standard symmetric encryption
- **Automatic Categorization**: Files organized by type (documents, images, videos, etc.)
- **Metadata Protection**: Filenames encrypted separately from file content
- **Bulk Operations**: Encrypt, decrypt, or delete multiple files at once

### 3. **Remote Backup**
- **Encrypted Backups**: Vault encrypted before upload
- **Quota Management**: 50 MB storage per device
- **Integrity Verification**: SHA-256 hash verification for backup integrity
- **Secure Communication**: SSL/TLS with certificate pinning

### 4. **Activity Monitoring**
- **Encrypted Logs**: Authentication events stored in encrypted format
- **Statistics**: Success rate, attempt counts, and activity filtering
- **Security Events**: Track all login attempts and security events

---

## 🛠️ Building an Executable

To create a standalone executable for distribution:

```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
pyinstaller main.spec
```

The executable will be created in the `dist/` directory.

---

## 🔒 Security Features

- ✅ **Zero-Knowledge Architecture**: Application cannot access user data without credentials
- ✅ **AES-256 Encryption**: Military-grade symmetric encryption
- ✅ **SHA-256 Hashing**: Secure credential and key derivation
- ✅ **Encrypted Metadata**: Filenames and metadata encrypted separately
- ✅ **Account Lockout**: Brute-force protection with automatic lockout
- ✅ **Encrypted Logs**: Authentication logs stored in encrypted format
- ✅ **Certificate Pinning**: SSL/TLS certificate verification for API communication
- ✅ **Secure Key Management**: Keys derived from credentials, never stored in plain text

---

## 📊 Technical Details

### Encryption Algorithm
- **Symmetric Encryption**: Fernet (AES-128 in CBC mode with HMAC)
- **Key Derivation**: SHA-256 hashing
- **Key Size**: 256 bits (32 bytes)

### Authentication
- **Credential Hashing**: SHA-256
- **Passphrase Generation**: `secrets.token_urlsafe(32)` (32-character URL-safe token)
- **Lockout Threshold**: 5 failed attempts
- **Lockout Duration**: 15 minutes

### File Storage
- **Vault Location**: `~/.hideio/vault/`
- **Metadata Storage**: `~/.hideio/vault_metadata.json`
- **User Config**: `~/.hideio/user.json`
- **Encrypted Logs**: `~/.hideio/auth_log.enc`

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📝 License

This project is licensed under the MIT License.

---

## 👤 Author

**Ayush**

- GitHub: [@Ayush22608](https://github.com/Ayush22608)

---

## 🙏 Acknowledgments

- Built with [PyQt5](https://www.riverbankcomputing.com/software/pyqt/)
- Encryption powered by [cryptography](https://cryptography.io/)
- HTTP client: [requests](https://requests.readthedocs.io/)

---

<div align="center">

**⭐ If you find this project useful, please consider giving it a star! ⭐**

Made with ❤️ for secure file storage

</div>
