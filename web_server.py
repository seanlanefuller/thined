import http.server
import urllib.parse
import os
import html
import base64
import json
import socketserver
from interpreter import execute_tiny_basic

class EdHandler(http.server.BaseHTTPRequestHandler):
    
    def check_auth(self):
        """Verify HTTP Basic Authentication."""
        if not getattr(self.server, 'auth_token', None):
            return True
        auth_header = self.headers.get('Authorization')
        if auth_header == 'Basic ' + self.server.auth_token:
            return True
            
        self.send_response(401)
        self.send_header('WWW-Authenticate', 'Basic realm="ed Minimal Editor"')
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(b"<h1>Unauthorized</h1><p>Valid credentials required.</p>")
        return False

    def safe_path(self, user_path):
        """Ensure the requested path is within ROOT_DIR to prevent directory traversal."""
        if user_path.startswith('/'):
            user_path = user_path[1:]
            
        target_path = os.path.abspath(os.path.join(self.server.root_dir, user_path))
        if os.path.commonpath([self.server.root_dir, target_path]) == self.server.root_dir:
            return target_path
        return None

    def read_file(self, file_path):
        """Read file contents safely, returning empty string if it doesn't exist."""
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                return f"Error reading file: {e}"
        return ""

    def write_file(self, file_path, content):
        """Write content to file safely."""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            content = content.replace('\r\n', '\n')
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return "File saved successfully."
        except Exception as e:
            return f"Error saving file: {e}"

    def delete_file(self, rel_path):
        """Delete a file safely."""
        safe_p = self.safe_path(rel_path)
        if not safe_p or not rel_path.endswith('.bas'):
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"Forbidden: Invalid file type or path.")
            return

        try:
            if os.path.exists(safe_p):
                os.remove(safe_p)
                self.send_response(303)
                self.send_header('Location', '/')
                self.end_headers()
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"Not Found")
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(f"Error deleting file: {e}".encode('utf-8'))

    def render_editor(self, file_path, content, message=""):
        """Render the main editor HTML."""
        escaped_content = html.escape(content)
        escaped_file = html.escape(file_path)
        escaped_message = html.escape(message)
        msg_html = f"<p><strong>{escaped_message}</strong></p>" if message else ""
        
        html_page = f"""<html>
<body>
    <h1>Thin BASIC</h1>
    {msg_html}
    <p>Editing: {escaped_file}</p>
    <form action="/edit" method="POST">
        <input type="hidden" name="file" value="{escaped_file}">
        <textarea name="content" rows="25" cols="80">{escaped_content}</textarea><br>
        <p>
            <input type="submit" name="action" value="Save">
            <input type="submit" name="action" value="Reload">
            <input type="submit" name="action" value="Execute BASIC">
            <input type="submit" name="action" value="Step">
            <input type="submit" name="action" value="BASIC Help">
            <input type="submit" name="action" value="Quit">
        </p>
    </form>
</body>
</html>"""
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_page.encode('utf-8'))

    def render_execution_result(self, file_path, result, source_code, prev_output=""):
        if result.get('clear_history', False):
            prev_output = ""
        escaped_file = html.escape(file_path)
        combined_output = prev_output + result['output']
        escaped_result = html.escape(combined_output)
        escaped_source = html.escape(source_code)
        
        try: vars_json = json.dumps(result['variables'], indent=2)
        except Exception: vars_json = "{}"
        escaped_vars = html.escape(vars_json)
        
        try: call_stack_json = json.dumps(result.get('call_stack', []))
        except Exception: call_stack_json = "[]"
            
        try: for_stack_json = json.dumps(result.get('for_stack', []))
        except Exception: for_stack_json = "[]"
            
        try: fb_state_json = json.dumps(result.get('fb_state', {}))
        except Exception: fb_state_json = "{}"
        
        data_ptr = result.get('data_ptr', 0)
        next_pc = result['next_pc'] if result['next_pc'] is not None else 0
        status = result.get('status', 'END')
        input_var = result.get('input_var', '')
        current_pc = result.get('current_pc', 0)
        line_num_prefix = f"{current_pc} " if current_pc > 0 else ""
        
        continue_btn = ""
        input_html = ""
        if status == "BREAK":
            continue_btn = '<input type="submit" name="action" value="Continue BASIC">'
        elif status == "INPUT":
            input_html = f'<p>Input requested for variable <strong>{html.escape(input_var)}</strong>:</p>\n'
            input_html += f'<input type="hidden" name="input_var" value="{html.escape(input_var)}">\n'
            input_html += f'<input type="text" name="input_value" size="40" autofocus><br><br>\n'
            continue_btn = '<input type="submit" name="action" value="Continue BASIC">'
        
        html_page = f"""<html>
<body>
    <h1>BASIC Execution Result</h1>
    <form action="/edit" method="POST">
        <p>File: {escaped_file}</p>
        <hr>
        <textarea id="output_box" readonly rows="20" cols="80" style="font-family: monospace; width: 100%;">{escaped_result}</textarea>
        <hr>
        <input type="hidden" name="file" value="{escaped_file}">
        <input type="hidden" name="content" value="{escaped_source}">
        <input type="hidden" name="prev_output" value="{html.escape(combined_output)}">
        <input type="hidden" name="next_pc" value="{next_pc}">
        <input type="hidden" name="status" value="{result.get('status', 'END')}">
        <input type="hidden" name="call_stack" value="{html.escape(call_stack_json)}">
        <input type="hidden" name="for_stack" value="{html.escape(for_stack_json)}">
        <input type="hidden" name="fb_state" value="{html.escape(fb_state_json)}">
        <input type="hidden" name="data_ptr" value="{data_ptr}">
        <input type="hidden" name="next_stmt_idx" value="{result.get('next_stmt_idx', 0)}">
        
        <div style="background-color: #f1f1f1; padding: 10px; border-left: 6px solid #ff9800; margin-bottom: 20px;">
            <h4>Current Statement</h4>
            <pre style="margin: 0; font-weight: bold;">{line_num_prefix}{html.escape(result.get('current_stmt', ''))}</pre>
        </div>
        
        <h3>Variables</h3>
        <textarea name="variables" rows="8" cols="50">{escaped_vars}</textarea><br><br>
        
        {input_html}
        {continue_btn}
        <input type="submit" name="action" value="Step">
        <input type="submit" name="action" value="Back to Editor">
    </form>
    <script>
        var textarea = document.getElementById("output_box");
        textarea.scrollTop = textarea.scrollHeight;
    </script>
</body>
</html>"""
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_page.encode('utf-8'))

    def render_basic_help(self, file_path):
        escaped_file = html.escape(file_path)
        try:
            help_path = os.path.join(self.server.root_dir, 'basic_help.html')
            with open(help_path, 'r', encoding='utf-8') as f:
                html_page = f.read().replace('{{escaped_file}}', escaped_file)
        except Exception as e:
            html_page = f"<html><body><h1>Error</h1><p>Could not load help file: {e}</p></body></html>"
            
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_page.encode('utf-8'))

    def render_home(self):
        """Render the home page to open a file."""
        all_files = []
        for root, dirs, files in os.walk(self.server.root_dir):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
            for f in files:
                if f.startswith('.'): continue
                full_path = os.path.join(root, f)
                rel_path = os.path.relpath(full_path, self.server.root_dir)
                all_files.append(rel_path)
        
        all_files.sort()
        
        files_html = "<ul>\n"
        for rel_path in all_files:
            escaped_rel = html.escape(rel_path)
            encoded_rel = urllib.parse.quote(rel_path)
            delete_btn = ""
            if rel_path.endswith('.bas'):
                delete_btn = f'''
                <form action="/delete" method="POST" style="display:inline;" onsubmit="return confirm(\'Delete {escaped_rel}?\');">
                    <input type="hidden" name="file" value="{escaped_rel}">
                    <input type="submit" value="Delete" style="color:red; cursor:pointer; background:none; border:none; text-decoration:underline; font-size:inherit; padding:0;">
                </form>'''
            files_html += f'        <li><a href="/edit?file={encoded_rel}">{escaped_rel}</a>{delete_btn}</li>\n'
        files_html += "    </ul>"
        if files_html == "<ul>\n    </ul>":
            files_html = "<p><em>No visible files found in directory.</em></p>"

        html_page = f"""<html>
<body>
    <h1>Thin Editor</h1>
    <form action="/edit" method="GET">
        <p>Enter file path to edit (relative to server root):</p>
        <input type="text" name="file" size="40">
        <input type="submit" value="Open">
    </form>
    <hr>
    <h2>Existing Files</h2>
    {files_html}
</body>
</html>"""
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_page.encode('utf-8'))

    def do_GET(self):
        """Handle GET requests."""
        if not self.check_auth(): return
        parsed_path = urllib.parse.urlparse(self.path)
        if parsed_path.path == '/':
            self.render_home()
        elif parsed_path.path == '/edit':
            query = urllib.parse.parse_qs(parsed_path.query)
            user_file = query.get('file', [''])[0]
            if not user_file:
                self.render_home()
                return
            safe_p = self.safe_path(user_file)
            if not safe_p:
                self.render_editor(user_file, "", "Error: Invalid path or directory traversal detected.")
                return
            content = self.read_file(safe_p)
            self.render_editor(user_file, content)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def do_POST(self):
        """Handle POST requests for editor actions."""
        if not self.check_auth(): return
        parsed_path = urllib.parse.urlparse(self.path)
        if parsed_path.path == '/edit':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            form = urllib.parse.parse_qs(post_data, keep_blank_values=True)
            user_file = form.get('file', [''])[0]
            action = form.get('action', [''])[0]
            content = form.get('content', [''])[0] if 'content' in form else ""
            
            if action == 'Quit':
                self.render_home()
                return
            safe_p = self.safe_path(user_file)
            if not safe_p:
                self.render_editor(user_file, content, "Error: Invalid path or directory traversal detected.")
                return
            if action == 'Save':
                msg = self.write_file(safe_p, content)
                content = self.read_file(safe_p)
                self.render_editor(user_file, content, msg)
            elif action == 'Reload':
                content = self.read_file(safe_p)
                self.render_editor(user_file, content, "File reloaded. Unsaved changes discarded.")
            elif action == 'Execute BASIC' or (action == 'Step' and 'next_pc' not in form):
                result = execute_tiny_basic(content, step_mode=(action == 'Step'))
                self.render_execution_result(user_file, result, content, "")
            elif action == 'Continue BASIC' or action == 'Step':
                prev_output = form.get('prev_output', [''])[0]
                next_pc = int(form.get('next_pc', ['0'])[0])
                try: initial_vars = json.loads(form.get('variables', ['{}'])[0])
                except: initial_vars = {}
                try: call_stack = json.loads(form.get('call_stack', ['[]'])[0])
                except: call_stack = []
                try: data_ptr = int(form.get('data_ptr', ['0'])[0])
                except: data_ptr = 0
                try: next_stmt_idx = int(form.get('next_stmt_idx', ['0'])[0])
                except: next_stmt_idx = 0
                try: for_stack = json.loads(form.get('for_stack', ['[]'])[0])
                except: for_stack = []
                try: fb_state = json.loads(form.get('fb_state', ['{}'])[0])
                except: fb_state = None
                    
                input_var = form.get('input_var', [''])[0]
                action_btn = form.get('action', [''])[0]
                step_mode = (action_btn == "Step")
                if input_var:
                    input_value = form.get('input_value', [''])[0]
                    prev_output += input_value + "\n"
                    try: final_val = float(input_value)
                    except ValueError: final_val = input_value
                    initial_vars[input_var] = final_val
                    
                result = execute_tiny_basic(content, start_pc=next_pc, initial_variables=initial_vars, call_stack=call_stack, for_stack=for_stack, fb_state=fb_state, data_ptr=data_ptr, step_mode=step_mode, next_stmt_idx=next_stmt_idx)
                self.render_execution_result(user_file, result, content, prev_output)
            elif action == 'Back to Editor':
                self.render_editor(user_file, content)
            elif action == 'BASIC Help':
                self.render_basic_help(user_file)
            else:
                self.render_editor(user_file, content, "Unknown action.")
        elif parsed_path.path == '/delete':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            form = urllib.parse.parse_qs(post_data, keep_blank_values=True)
            user_file = form.get('file', [''])[0]
            self.delete_file(user_file)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

class EdServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    def __init__(self, server_address, RequestHandlerClass, root_dir, auth_token):
        super().__init__(server_address, RequestHandlerClass)
        self.root_dir = root_dir
        self.auth_token = auth_token

def run(port=8080, root_dir='.', auth='admin:admin'):
    root_dir = os.path.abspath(root_dir)
    server_address = ('', port)
    auth_token = base64.b64encode(auth.encode('utf-8')).decode('utf-8') if auth else None
    httpd = EdServer(server_address, EdHandler, root_dir, auth_token)
    print(f"Starting ed server on port {port}...")
    print(f"Serving files from root: {root_dir}")
    if auth: print(f"Login required. Default credentials => {auth}")
    print(f"Open http://localhost:{port} in your browser to begin.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    httpd.server_close()
    print("\nServer stopped.")
