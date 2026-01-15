from flask import Flask, render_template, request, send_file
from db import get_db_connection
import pandas as pd
from io import BytesIO

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    selected_date = request.form.get("date")

    conn = get_db_connection()

    if selected_date:
        query = """
            SELECT name, date, time, confidence
            FROM attendance
            WHERE date = %s
            ORDER BY time DESC
        """
        df = pd.read_sql(query, conn, params=(selected_date,))
    else:
        query = """
            SELECT name, date, time, confidence
            FROM attendance
            ORDER BY date DESC, time DESC
        """
        df = pd.read_sql(query, conn)

    conn.close()

    return render_template(
        "index.html",
        records=df.to_dict(orient="records"),
        selected_date=selected_date
    )

@app.route("/export")
def export_excel():
    date = request.args.get("date")
    conn = get_db_connection()

    if date:
        query = """
            SELECT name, date, time, confidence
            FROM attendance
            WHERE date = %s
            ORDER BY time DESC
        """
        df = pd.read_sql(query, conn, params=(date,))
        filename = f"attendance_{date}.xlsx"
    else:
        query = """
            SELECT name, date, time, confidence
            FROM attendance
            ORDER BY date DESC, time DESC
        """
        df = pd.read_sql(query, conn)
        filename = "attendance_all.xlsx"

    conn.close()

    # 🔥 FORCE CLEAN STRING FORMATTING FOR EXCEL
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    # Handle MySQL TIME → timedelta → HH:MM:SS
    df["time"] = pd.to_timedelta(df["time"]).astype(str)
    df["time"] = df["time"].str.split(" ").str[-1]

    output = BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if __name__ == "__main__":
    app.run(debug=True)
