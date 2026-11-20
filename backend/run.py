from app import create_app
from app.config import Config

app = create_app()

if __name__ == '__main__':
    print(f"SkillSprint AI backend starting on port {Config.PORT}...")
    app.run(host='0.0.0.0', port=Config.PORT, debug=True)
