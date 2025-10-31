from flask import Flask, render_template_string
import sqlite3

app = Flask(__name__)

TEMPLATE = """
<h2>Gatepass Logs</h2>
<table border=1>
<tr><th>Time</th><th>User</th><th>Action</th></tr>
{% for log in logs %}
<tr><td>{{log['timestamp']}}</td><td>{{log['name']}}</td><td>{{log['action']}}</td></tr>
{% endfor %}
</table>
"""

@app.route('/')
def logs():
    conn = sqlite3.connect('gatepass.db')
    cur = conn.cursor()
    cur.execute("""
        SELECT logs.timestamp, users.name, logs.action
        FROM logs JOIN users ON logs.user_id = users.id
        ORDER BY logs.timestamp DESC
    """)
    logs = [{'timestamp': r[0], 'name': r[1], 'action': r[2]} for r in cur.fetchall()]
    conn.close()
    return render_template_string(TEMPLATE, logs=logs)

if __name__ == '__main__':
    app.run(debug=True)