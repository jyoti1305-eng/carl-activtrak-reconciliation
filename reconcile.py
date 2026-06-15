import pandas as pd
from datetime import datetime


def process_files(
    carl_file,
    activ_file,
    employee,
    date_filter,
    start_date,
    end_date
):

    # Read Files
    carl = pd.read_excel(carl_file)

    activ = pd.read_csv(
        activ_file,
        encoding="latin1"
    )

    # Rename Columns
    carl = carl.rename(columns={
        "Occupation date": "date",
        "Technician Name": "employee",
        "Occupation time (duration)": "labor_hours"
    })

    activ = activ.rename(columns={
        "Date": "date",
        "User": "employee",
        "Productive": "productive_hours"
    })

    # Convert Dates
    carl["date"] = pd.to_datetime(
        carl["date"]
    ).dt.date

    activ["date"] = pd.to_datetime(
        activ["date"]
    ).dt.date

    # Convert Hours
    carl["labor_hours"] = (
        pd.to_timedelta(
            carl["labor_hours"].astype(str)
        ).dt.total_seconds() / 3600
    )

    activ["productive_hours"] = (
        pd.to_numeric(
            activ["productive_hours"],
            errors="coerce"
        ) / 3600
    )

    # Group CARL Data
    carl = (
        carl.groupby(
            ["employee", "date"],
            as_index=False
        )["labor_hours"]
        .sum()
    )

    # Merge
    merged = pd.merge(
        carl,
        activ,
        on=["employee", "date"],
        how="inner"
    )

    # Difference
    merged["difference"] = (
        merged["labor_hours"]
        -
        merged["productive_hours"]
    )

    merged["status"] = merged[
        "difference"
    ].apply(
        lambda x:
        "Review Required"
        if x > 1
        else "OK"
    )
    # Apply filters
    today = pd.Timestamp.today().normalize()

    if employee != "ALL":
        merged = merged[merged["employee"] == employee]

    if date_filter == "TODAY":
        merged = merged[pd.to_datetime(merged["date"]).dt.normalize() == today]
    elif date_filter == "YESTERDAY":
        merged = merged[pd.to_datetime(merged["date"]).dt.normalize() == (today - pd.Timedelta(days=1))]
    elif date_filter == "LAST7":
        merged = merged[pd.to_datetime(merged["date"]) >= (today - pd.Timedelta(days=7))]
    elif date_filter == "LAST30":
        merged = merged[pd.to_datetime(merged["date"]) >= (today - pd.Timedelta(days=30))]
    elif date_filter == "LAST90":
        merged = merged[pd.to_datetime(merged["date"]) >= (today - pd.Timedelta(days=90))]
    elif date_filter == "REVIEW":
        merged = merged[merged["status"] == "Review Required"]
    elif date_filter == "CUSTOM":
        merged = merged[(pd.to_datetime(merged["date"]) >= pd.to_datetime(start_date)) & (pd.to_datetime(merged["date"]) <= pd.to_datetime(end_date))]

    # Summary
    review_required = len(merged[merged["status"] == "Review Required"])

    # Report Name
    report_name = f"Reconciliation_{datetime.now():%Y%m%d_%H%M%S}.xlsx"

    # Save Excel
    with pd.ExcelWriter(report_name, engine="openpyxl") as writer:
        merged.to_excel(writer, sheet_name="Reconciliation", index=False)

        summary = pd.DataFrame({
            "Metric": ["Total Records", "Review Required", "OK Records"],
            "Value": [len(merged), review_required, len(merged) - review_required]
        })

        summary.to_excel(writer, sheet_name="Summary", index=False)

    return {
        "report_file": report_name,
        "total_records": len(merged),
        "review_required": review_required,
        "total_labor": round(merged["labor_hours"].sum(), 2),
        "total_productive": round(merged["productive_hours"].sum(), 2),
        "total_difference": round(merged["difference"].sum(), 2),
       "preview": merged.to_html(
    table_id="previewTable",
    classes="preview-table",
    index=False
)
    }