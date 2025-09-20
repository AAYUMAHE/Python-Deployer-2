from flask import Flask, request, jsonify
from flask_cors import CORS
import os, uuid, zipfile, subprocess

app = Flask(__name__)
CORS(app)  # allow all origins for frontend
PROJECTS_DIR = os.path.join(os.getcwd(), "projects")
os.makedirs(PROJECTS_DIR, exist_ok=True)

PORT_START = 8001  # first port to assign
assigned_ports = {}  # maps project_id -> port

def get_free_port():
    port = PORT_START
    while port in assigned_ports.values():
        port += 1
    return port

@app.route("/deploy", methods=["POST"])
def deploy():
    if "project" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["project"]
    project_id = str(uuid.uuid4())
    project_path = os.path.join(PROJECTS_DIR, project_id)
    os.makedirs(project_path, exist_ok=True)

    zip_path = os.path.join(project_path, "project.zip")
    file.save(zip_path)

    # Unzip project
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(project_path)

    main_file = os.path.join(project_path, "main.py")
    req_file = os.path.join(project_path, "requirements.txt")

    if not os.path.exists(main_file):
        return jsonify({"error": "main.py not found"}), 400

    port = get_free_port()
    assigned_ports[project_id] = port

    container_name = f"project_{project_id}"

    # Run container in detached mode
    cmd = [
        "docker", "run", "-d",
        "--name", container_name,
        "-p", f"{port}:5000",
        "-v", f"{project_path}:/workspace",
        "py-runner:1.0",
        "bash", "-c",
        f"pip install -r requirements.txt && python main.py"
    ]

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        return jsonify({"error": "Failed to start project", "details": str(e)}), 500

    return jsonify({
        "message": "Project deployed successfully!",
        "project_id": project_id,
        "url": f"http://YOUR_VPS_IP:{port}"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
