from socket import *
import os
import mimetypes
import threading
import datetime
import urllib.parse

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

serverPort = 5555
serverSocket = socket(AF_INET, SOCK_STREAM)
serverSocket.bind(('', serverPort))
serverSocket.listen(5)

print(f"Server is running on port {serverPort}")

def parse_headers(data):
    headers = {}
    lines = data.split("\r\n")
    for line in lines[1:]:
        if ": " in line:
            key, value = line.split(": ", 1)
            headers[key.lower()] = value
    return headers

def extract_filename(header_value):
    if 'filename="' in header_value:
        return header_value.split('filename="')[1].split('"')[0]
    return None

def log_event(event, path, addr):
    with open("server.log", "a") as log_file:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_file.write(f"[{timestamp}] {event}: '{path}' from {addr[0]}:{addr[1]}\n")

def parse_query_params(path):
    if '?' not in path:
        return path, {}
    base, query = path.split('?', 1)
    return base, dict(urllib.parse.parse_qsl(query))

def get_html_header():
    return """
    <html><head><style>
        body { font-family: Arial, sans-serif; padding: 20px; }
        img.logo { height: 50px; vertical-align: middle; }
        .header { display: flex; align-items: center; gap: 15px; }
        .button { display: inline-block; padding: 6px 12px; margin: 4px; background-color: #00ff0d; color: white; border: none; border-radius: 4px; text-decoration: none; }
        .button:hover { background-color: #000000; }
    </style></head><body>
    <div class="header">
        <img src="/dokbly.png" class="logo" alt="Logo"/>
        <h1>Dokbly File Server</h1>
    </div>
    <hr>
    """

def handle_client(connectionSocket, addr):
    print(f"[+] Connected to {addr}")
    try:
        request = connectionSocket.recv(4096).decode(errors='ignore')
        if not request:
            return

        headers = parse_headers(request)
        request_line = request.split("\r\n")[0]
        method, full_path, _ = request_line.split()
        path, params = parse_query_params(full_path)

        if method == "GET":
            filename = path[1:] if path != "/" else "HelloWorld.html"
            if filename == "upload":
                filename = "upload.html"

            log_event("GET Request", filename, addr)

            if path == "/uploads":
                files = os.listdir(UPLOAD_DIR)
                body = get_html_header()
                body += "<h2>Uploaded Files</h2><ul>"
                for file in files:
                    body += f'<li>{file} ' \
                            f'<a class="button" href="/uploads/{file}" download>Download</a> ' \
                            f'<a class="button" href="/delete?file={file}">Delete</a></li>'
                body += "</ul></body></html>"
                connectionSocket.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n" + body.encode())

            elif path == "/delete":
                file_to_delete = params.get("file")
                body = get_html_header()
                if file_to_delete:
                    filepath = os.path.join(UPLOAD_DIR, file_to_delete)
                    if os.path.isfile(filepath):
                        os.remove(filepath)
                        log_event("Deleted", file_to_delete, addr)
                        body += f"<h2>File Deleted</h2><p>{file_to_delete} has been deleted.</p>"
                    else:
                        body += f"<h2>File Not Found</h2><p>{file_to_delete} does not exist.</p>"
                else:
                    body += "<h2>No file specified</h2>"
                body += '<a class="button" href="/uploads">Back to uploads</a></body></html>'
                connectionSocket.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n" + body.encode())

            elif filename.startswith("uploads/") and os.path.isfile(filename):
                with open(filename, 'rb') as f:
                    content = f.read()
                content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
                connectionSocket.send(f"HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\nContent-Disposition: attachment; filename=\"{os.path.basename(filename)}\"\r\n\r\n".encode() + content)

            elif os.path.isdir(filename):
                items = os.listdir(filename)
                body = get_html_header() + "<h2>Directory Listing</h2><ul>"
                for item in items:
                    display = item + ("/" if os.path.isdir(os.path.join(filename, item)) else "")
                    body += f'<li><a class="button" href="/{filename}/{item}">{display}</a></li>'
                body += "</ul></body></html>"
                connectionSocket.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n" + body.encode())

            elif os.path.isfile(filename):
                with open(filename, 'rb') as f:
                    content = f.read()
                content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
                connectionSocket.send(f"HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\n\r\n".encode() + content)

            else:
                log_event("404 Not Found", filename, addr)
                with open("error_404.html", 'rb') as f:
                    content = f.read()
                connectionSocket.send(b"HTTP/1.1 404 Not Found\r\nContent-Type: text/html\r\n\r\n" + content)

        elif method == "POST" and path == "/upload":
            boundary = headers.get("content-type", "").split("boundary=")[-1]
            if not boundary:
                raise Exception("No boundary found in Content-Type header")

            content_length = int(headers.get("content-length", 0))
            body = b""
            while len(body) < content_length:
                body += connectionSocket.recv(1024)

            parts = body.split(("--" + boundary).encode())
            for part in parts:
                if b"Content-Disposition" in part:
                    headers_and_file = part.split(b"\r\n\r\n", 1)
                    disposition_headers = headers_and_file[0].decode()
                    file_content = headers_and_file[1].rsplit(b"\r\n", 1)[0]

                    filename = extract_filename(disposition_headers)
                    if filename:
                        filepath = os.path.join(UPLOAD_DIR, filename)
                        with open(filepath, 'wb') as f:
                            f.write(file_content)

                        print(f"[UPLOAD] File saved: {filepath}")
                        log_event("Uploaded", filename, addr)

                        html = get_html_header()
                        html += f"""
                            <h2>Upload Success</h2>
                            <p>{filename} uploaded.</p>
                            <a class="button" href="/uploads/{filename}" download>Download {filename}</a>
                            <a class="button" href="/uploads">View All Uploads</a>
                            </body></html>
                        """
                        connectionSocket.send(b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n" + html.encode())
                        break

        else:
            connectionSocket.send(b"HTTP/1.1 405 Method Not Allowed\r\n\r\n")

    except Exception as e:
        print(f"[!] Error: {e}")
        connectionSocket.send(b"HTTP/1.1 500 Internal Server Error\r\n\r\n<html><body><h1>500 Server Error</h1></body></html>")
    finally:
        connectionSocket.close()
        print(f"[-] Connection with {addr} closed")

# Main loop
while True:
    conn, addr = serverSocket.accept()
    threading.Thread(target=handle_client, args=(conn, addr)).start()
