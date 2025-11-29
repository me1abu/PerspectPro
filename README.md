# PerspectPro - Real Estate Photo Perspective Correction

A professional web application for correcting perspective distortion in real estate photography. Features automatic vertical line detection, lens distortion correction, batch processing, and user authentication.

![PerspectPro](https://via.placeholder.com/800x400?text=PerspectPro+Screenshot)

## Features

- **User Authentication** - Secure login/registration with password hashing
- **Admin Panel** - Manage users and permissions
- **Single Photo Correction** - Upload and correct individual photos with real-time before/after comparison
- **Batch Processing** - Process multiple photos at once with consistent settings
- **Automatic Detection** - AI-powered vertical line detection for automatic perspective correction
- **Lens Distortion Fix** - Correct barrel distortion from wide-angle lenses
- **Auto Crop** - Automatically remove black borders after correction
- **Original Filenames** - Output files retain their original names for easy organization
- **Download Options** - Download individual files or all corrected photos as a ZIP
- **Session Security** - Users can only access their own processed files

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone or download this project**

```bash
cd perspective-web
```

2. **Create a virtual environment (recommended)**

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Run the application**

```bash
python app.py
```

5. **Open in browser**

Navigate to `http://localhost:5000`

## Default Admin Account

On first run, a default admin account is created:
- **Username:** `admin`
- **Password:** `admin123`

⚠️ **Important:** Change the default admin password immediately after first login!

## Authentication Features

### User Registration
- Users can create accounts with username, email, and password
- Password requirements: minimum 6 characters
- Username requirements: 3-20 characters, alphanumeric only

### User Roles
- **Standard User:** Can process photos and manage their own files
- **Administrator:** Full access plus user management

### Admin Panel
Administrators can:
- View all registered users
- Grant/revoke admin privileges
- Delete user accounts

### Environment Variables
- `SECRET_KEY` - Flask session secret key (auto-generated if not set)
- `ALLOW_REGISTRATION` - Set to `false` to disable new registrations

## Usage

### Single Photo Correction

1. Click "Single Photo" tab
2. Drag and drop your image or click to browse
3. Adjust settings:
   - **Sensitivity**: Lower values detect more lines (default: 50)
   - **Lens Distortion (k1)**: Negative for wide-angle barrel distortion (default: -0.2)
   - **Fix Lens Distortion**: Toggle lens correction on/off
   - **Auto Crop Borders**: Automatically crop black edges
4. View the before/after comparison using the slider
5. Click "Download" to save the corrected image

### Batch Processing

1. Click "Batch Process" tab
2. Select multiple images (drag and drop or click to browse)
3. Review the file queue
4. Adjust batch settings as needed
5. Click "Process All"
6. Download individual files or click "Download All (ZIP)"

## Project Structure

```
perspective-web/
├── app.py                      # Flask backend application
├── auth.py                     # Authentication module
├── perspective_correction.py   # Core perspective correction logic
├── example_perspective.py      # Standalone example usage
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── data/
│   └── users.json             # User data storage
├── static/
│   ├── css/
│   │   ├── style.css          # Main application styles
│   │   └── auth.css           # Authentication page styles
│   ├── js/
│   │   └── app.js             # Frontend JavaScript
│   ├── uploads/               # Temporary upload storage
│   └── outputs/               # Corrected image outputs
└── templates/
    ├── index.html             # Main application page
    ├── login.html             # Login page
    ├── register.html          # Registration page
    ├── profile.html           # User profile page
    └── admin_users.html       # Admin user management
```

## API Endpoints

### Authentication
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/login` | GET/POST | User login page |
| `/register` | GET/POST | User registration page |
| `/logout` | GET | User logout |
| `/profile` | GET/POST | User profile & password change |
| `/admin/users` | GET | Admin user management |

### Image Processing
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main application page (requires login) |
| `/api/correct-single` | POST | Process single image |
| `/api/correct-batch` | POST | Process multiple images |
| `/api/download/<session_id>/<filename>` | GET | Download single file |
| `/api/download-batch/<session_id>` | GET | Download all as ZIP |
| `/api/cleanup/<session_id>` | DELETE | Clean up session files |

## Configuration

### Correction Parameters

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| `sensitivity` | 10-100 | 50 | Line detection sensitivity (lower = more lines) |
| `distortion_k1` | -0.5 to 0.5 | -0.2 | Lens distortion coefficient |
| `correct_distortion` | true/false | true | Enable lens distortion correction |
| `auto_crop` | true/false | true | Auto-crop black borders |

## Tips for Best Results

1. **For interior shots**: Use lower sensitivity (30-50) to detect wall edges
2. **For exterior shots**: Higher sensitivity (50-70) works better
3. **Wide-angle lenses**: Keep lens distortion correction enabled with negative k1
4. **Telephoto lenses**: Use positive k1 values or disable distortion correction
5. **Use the comparison slider** to verify corrections before downloading

## Troubleshooting

### "No lines detected" warning
- Try lowering the sensitivity value
- Ensure the image has clear vertical lines (walls, door frames, windows)

### Image appears warped
- Adjust the distortion k1 value
- Try disabling lens distortion correction for already-corrected images

### Black borders in output
- Enable "Auto Crop Borders" option
- This is normal after rotation/transformation

## License

This project is for personal use. For commercial licensing, please contact the author.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

---

Built with ❤️ for real estate photographers
