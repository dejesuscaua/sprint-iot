import requests
from flask import Flask, render_template, Response, redirect, url_for, session
import atexit
from verificacao import VideoCamera

app = Flask(__name__)
camera = None  

def release_camera():
    global camera
    if camera is not None:
        camera.release()

atexit.register(release_camera)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/video_feed")
def video_feed():
    global camera
    if camera is None:
        camera = VideoCamera()
    return Response(camera.generate(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

app.secret_key = "sdiagsdh@#123"

@app.route("/check_admin")
def check_admin():
    if camera and camera.admin_detected and camera.admin_detected.lower() == "admin":
        session['admin_detected'] = True
        return redirect(url_for("dashboard"))
    else:
        session['admin_detected'] = False
        return "Não autorizado. Apenas admin pode acessar.", 403

@app.route("/dashboard")
def dashboard():
    if not session.get('admin_detected'):
        return "Acesso negado.", 403

    try:
        response = requests.get("https://app-projetctcsharp-c5gbfrd9bsc5gxh8.brazilsouth-01.azurewebsites.net/api/Users")
        response.raise_for_status()
        usuarios_api = response.json()

        # converte para formato esperado pelo HTML
        usuarios = []
        for u in usuarios_api:
            usuarios.append({
                "nome": u.get("name", ""),
                "cpf": u.get("phone", ""),  # sem CPF real, mostra telefone
                "perfil_investidor": f"{len(u.get('investments', []))} investimentos"
            })
    except Exception as e:
        return f"Erro ao obter usuários: {e}", 500

    return render_template("dashboard.html", usuarios=usuarios)


@app.route("/logout")
def logout():
    session['admin_detected'] = False
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
