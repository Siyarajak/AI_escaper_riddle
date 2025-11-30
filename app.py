
import os
from flask import Flask,render_template,request,jsonify
from dotenv import load_dotenv
from agents import run_pipeline

load_dotenv()
app=Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/solve",methods=["POST"])
def solve():
    try:
        data=request.get_json() or {}
        puzzle=data.get("puzzle","").strip()
        if not puzzle:
            return jsonify({"error":"Enter puzzle"}),400
        return jsonify(run_pipeline(puzzle))
    except Exception as e:
        return jsonify({"error":str(e)}),500

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000,debug=True)
