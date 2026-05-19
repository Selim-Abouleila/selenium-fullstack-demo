from __future__ import annotations 
from flask import Flask, abort, jsonify, render_template, request 

def create_app(config: dict | None = None) -> Flask: 
    app = Flask(__name__) 
    app.config.update(TESTING=False) 

    if config: 
        app.config.update(config) 

    todos: list[dict] = [] 
    next_id = 1 

    @app.get("/") 
    def index(): 
        return render_template("index.html") 

    @app.get("/health") 
    def health(): 
        return jsonify({"status": "ok"}) 

    @app.get("/api/todos") 
    def list_todos(): 
        return jsonify({"todos": todos}) 

    @app.post("/api/todos") 
    def create_todo(): 
        nonlocal next_id 
        payload = request.get_json(silent=True) or {} 
        title = str(payload.get("title", "")).strip() 

        if not title: 
            return jsonify({"error": "Todo title is required"}), 400 

        todo = { 
            "id": next_id, 
            "title": title, 
            "completed": False, 
        } 
        next_id += 1 
        todos.append(todo) 
        return jsonify({"todo": todo}), 201 

    @app.patch("/api/todos/<int:todo_id>") 
    def update_todo(todo_id: int): 
        payload = request.get_json(silent=True) or {} 
        for todo in todos: 
            if todo["id"] == todo_id: 
                if "title" in payload: 
                    title = str(payload["title"]).strip() 
                    if not title: 
                        return jsonify({"error": "Todo title is required"}), 400 
                    todo["title"] = title 
                if "completed" in payload: 
                    todo["completed"] = bool(payload["completed"]) 
                return jsonify({"todo": todo}) 
        return jsonify({"error": "Todo not found"}), 404 

    @app.delete("/api/todos/<int:todo_id>") 
    def delete_todo(todo_id: int): 
        for index, todo in enumerate(todos): 
            if todo["id"] == todo_id: 
                deleted = todos.pop(index) 
                return jsonify({"todo": deleted}) 
        return jsonify({"error": "Todo not found"}), 404 

    @app.post("/__test__/reset") 
    def reset_for_tests(): 
        nonlocal next_id 
        if not app.config.get("TESTING"): 
            abort(404) 
        todos.clear() 
        next_id = 1 
        return jsonify({"status": "reset"}) 

    return app 

if __name__ == "__main__": 
    create_app().run(host="127.0.0.1", port=5000, debug=True) 
