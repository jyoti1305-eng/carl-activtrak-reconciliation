from flask import Flask
from flask import render_template
from flask import request
from flask import send_file
from flask import jsonify

import pandas as pd

from reconcile import process_files

app = Flask(__name__)


@app.route("/")
def home():

    return render_template(
        "index.html",
        total_records=None
    )

# ==========================
# LOAD EMPLOYEES FROM CARL
# ==========================

@app.route("/get_employees", methods=["POST"])
def get_employees():

    try:

        carl = request.files["carl"]

        df = pd.read_excel(carl)

        employees = sorted(
            df["Technician Name"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        return jsonify(employees)

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# ==========================
# GENERATE REPORT
# ==========================

@app.route("/upload", methods=["POST"])
def upload():

    carl = request.files["carl"]
    activ = request.files["activ"]

    carl_path = "uploads/" + carl.filename
    activ_path = "uploads/" + activ.filename

    carl.save(carl_path)
    activ.save(activ_path)

    employee = request.form.get("employee")
    date_filter = request.form.get("date_filter")
    start_date = request.form.get("start_date")
    end_date = request.form.get("end_date")

    result = process_files(
        carl_path,
        activ_path,
        employee,
        date_filter,
        start_date,
        end_date
    )

    return render_template(
        "index.html",
        total_records=result["total_records"],
        review_required=result["review_required"],
        total_labor=result["total_labor"],
        total_productive=result["total_productive"],
        total_difference=result["total_difference"],
        preview=result["preview"],
        report_file=result["report_file"]
    )


# ==========================
# DOWNLOAD REPORT
# ==========================

@app.route("/download/<filename>")
def download(filename):

    return send_file(
        filename,
        as_attachment=True
    )


@app.route("/generate_report", methods=["POST"])
def generate_report():

    carl = request.files["carl"]
    activ = request.files["activ"]

    carl_path = "uploads/" + carl.filename
    activ_path = "uploads/" + activ.filename

    carl.save(carl_path)
    activ.save(activ_path)

    employee = request.form.get("employee")
    date_filter = request.form.get("date_filter")
    start_date = request.form.get("start_date")
    end_date = request.form.get("end_date")

    result = process_files(
        carl_path,
        activ_path,
        employee,
        date_filter,
        start_date,
        end_date
    )

    return jsonify(result)


# ==========================
# RUN APP
# ==========================

if __name__ == "__main__":
    app.run(
        debug=True
    )