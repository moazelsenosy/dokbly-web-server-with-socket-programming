# 📁 Dokbly Web Server with Socket Programming

Dokbly Web Server is a simple **Python-based web server** built using `socket` and `threading`.  
It allows users to:

- Upload files
- View all uploaded files
- Download files
- Delete files
- Log server activity (requests, uploads, deletions)

---

## 🚀 Features
- **File Uploads** (via `/upload`)
- **File Listing** (view uploaded files at `/uploads`)
- **File Download** (download any uploaded file)
- **File Deletion** (delete files with one click)
- **Logging** (all events saved to `server.log`)
- **Custom Error Pages** (`404`, `500`)
- Multi-threaded handling for multiple clients

---

## 🛠 Requirements
- Python 3.x  
- No external libraries required (uses built-in modules)

---
  📂 Project Structure
dokbly-web-server-with-socket-programming/
│── docs/                # Documentation files
│── uploads/             # Uploaded files directory
│── AI.pdf               # Sample PDF file
│── dokbly.png           # Project logo
│── error_404.html       # Custom 404 error page
│── error_500.html       # Custom 500 error page
│── HelloWorld.html      # Default HTML page
│── style.css            # CSS styling
│── titanic.csv          # Sample CSV dataset
│── upload.html          # File upload form
│── webserver.py         # Main server code
│── ws.png               # Screenshot/extra image
## 📦 Installation & Usage

1. Clone this repository:
   ```bash
   git clone https://github.com/moazelsenosy/dokbly-web-server-with-socket-programming.git
   cd dokbly-web-server-with-socket-programming


