import http.server
import socketserver
import sqlite3
import os
import json 
from urllib.parse import urlparse, parse_qs # parse query string
socketserver.TCPServer.allow_reuse_address = True

# connect to database
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row # help to access the data by column name instead of index
    return conn

# create database if it not exist
def init_db():
    if not os.path.exists('database.db'):
        conn = get_db_connection()
        with open('init.sql', 'r') as f:
            conn.executescript(f.read())
        conn.commit()

# send select query to database
def search_db(search_id):
    conn = get_db_connection()
    data = None
    try:
        row = conn.execute(
            'SELECT name FROM students WHERE id = ?', 
            (search_id,)
        ).fetchone()
        data = row['name']
    except Exception as e:
        print(f'Error while querying database: {e}')
    finally:
        conn.close()
    return data

# send insert query to database
def insert_db(insert_id, insert_name):
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO students (id, name) VALUES (?, ?)', 
            (insert_id, insert_name)
        )
        print('Insert successfully!')
        conn.commit()
        return 0
    except sqlite3.IntegrityError as e:
        print(f"Integrity Error: {e}")
        return 1
    except sqlite3.Error as e:
        print(f"Error while inserting new record to database: {e}")
        return -1
    finally:
        conn.close()
    
# create http handler
class http_handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self): # GET request handler
        if self.path == '/': # path to send index file
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            html_content = open('./assets/index.html', 'r', encoding='utf-8').read()
            self.wfile.write(bytes(html_content, 'utf-8'))
        elif self.path.endswith('.js'):
            filename = self.path.strip('/')
            self.serve_static_file(filename, './assets/', 'text/javascript') 
        elif self.path.endswith('.css'):
            filename = self.path.strip('/')
            self.serve_static_file(filename, './assets/', 'text/css')
        elif self.path.startswith('/search'):
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            parsed_url = urlparse(self.path)
            query_string = parsed_url.query
            query_params = parse_qs(query_string)
            result = search_db(query_params['id'][0])
            if result == None:
                result = 'Student not found!'
            print(result)
            self.wfile.write(bytes(result, 'utf-8'))
        else:
            self.send_response(404)
            self.end_headers()


    def do_POST(self): # POST request handler
        if self.path == '/':
            content_length = int(self.headers['Content-Length'])
            post_content = self.rfile.read(content_length)
            data = json.loads(post_content.decode('utf-8'))
            result = insert_db(data['id'], data['name'])
            if result == 0:
                self.send_response(200)
            elif result == 1:
                self.send_response(400)
            else:
                self.send_response(500)
            self.end_headers()

    def serve_static_file(self, filename, folder, content_type): # serve js, css,... file
        try:
            path = folder + filename
            print(path)
            if not os.path.exists(path):
                self.send_error(404, f'File not found: {filename}')
                return
            content = open(path, 'r', encoding='utf-8').read()
            self.send_response(200)
            self.send_header('Content-type', content_type)
            self.end_headers()
            self.wfile.write(bytes(content, 'utf-8'))
        except Exception as e:
            print(f'Error serving file {filename}: {e}')
            self.send_error(500, 'Internal Server Error')

    

def run(host, port):
    with socketserver.TCPServer((host, port), http_handler) as httpd:
        print(f'Server is running at port: {port}')
        print(f'Click here to open in browser: http://{host}:{port}')
        httpd.serve_forever()

if __name__ == '__main__':
    init_db()
    try:
        run('127.0.0.1', 8000)
    except Exception as e:
        print(f'Error when start the server: {e}')
        

