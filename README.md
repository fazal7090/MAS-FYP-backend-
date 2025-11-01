1) Create virtual env
2)pip install -r requirements.txt to install all the required dependencies
3) Install postgre sql ,setup its url in .env
DATABASE_URL=""
4) Run migrations to syn db 
5) Running in sandbox :

When a user uploads a .zip file, it’s extracted in a temporary folder.

The backend launches a Docker container (mas-sandbox3:latest) using the uploaded project as a mounted read-only volume.

Inside the container, a script (/usr/local/bin/run_code.sh) runs the code (typically main.py).

The container has:

No internet access (--network none)

Limited CPU, memory, and process count (--cpus 1.0, --memory 1g, --pids-limit 256)

Automatic cleanup when execution finishes (--rm)

For now i have ran HEllo World which was succesfully executed , but in order to run MAS code , its dependencies should be firstly installed in sandbox env and then the code will be run

In order to run code in docker sandbox :
Create docker image from DockerFile in sandbox folder, name the image "mas-sandbox3" IMP


Run the server with : uvicorn app.main:app --host 0.0.0.0 --port 8000  # no --reload when checking if file runs in docker container otherwise application will reload and exit