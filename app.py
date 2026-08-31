from http.server import HTTPServer, BaseHTTPRequestHandler
import json

users = [
    {"id": 1, "nome": "Usuário Exemplo", "email": "exemplo@teste.com"}
]

class APIHandler(BaseHTTPRequestHandler):
    def _send_json(self, status, data):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_GET(self):
        if self.path == '/users':
            self._send_json(200, users)
        elif self.path.startswith('/users/'):
            try:
                user_id = int(self.path.split('/')[-1])
                user = next((u for u in users if u["id"] == user_id), None)
                if user:
                    self._send_json(200, user)
                else:
                    self._send_json(404, {"error": "Usuário não encontrado"})
            except ValueError:
                self._send_json(404, {"error": "Usuário não encontrado"})
        else:
            self._send_json(404, {"error": "Rota não encontrada"})

    def do_POST(self):
        if self.path == '/users':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            try:
                data = json.loads(body) if body else {}
            except json.JSONDecodeError:
                data = {}

            if not data.get("email") or not data.get("nome"):
                self._send_json(400, {"error": "Os campos 'nome' e 'email' são obrigatórios"})
                return

            new_user = {
                "id": len(users) + 1,
                "nome": data["nome"],
                "email": data["email"]
            }
            users.append(new_user)
            self._send_json(201, new_user)
        else:
            self._send_json(404, {"error": "Rota não encontrada"})

if __name__ == '__main__':
    server = HTTPServer(('localhost', 3000), APIHandler)
    print("Servidor rodando em http://localhost:3000")
    server.serve_forever()