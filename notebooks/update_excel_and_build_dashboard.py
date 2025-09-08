# update_excel_and_build_dashboard.py
import pandas as pd
from pathlib import Path
import xlsxwriter

data_dir = Path("data")
excel_out = Path("excel/curriculum_skill_mapping_real.xlsx")

# load parsed VTU courses (from script A)
vtu_courses = pd.read_csv(data_dir / "vtu_courses_extracted.csv")
# load job skill counts (from script B)
job_skill_counts = pd.read_csv(data_dir / "job_skill_counts.csv")

# simple pivot: skill frequency normalized
job_skill_counts['demand_score'] = job_skill_counts['count'] / job_skill_counts['count'].sum() * 100

# Build a mapping matrix template
skills = job_skill_counts['skill'].tolist()
courses = vtu_courses['course_line'].tolist()

# Create DataFrame with placeholder coverage (you can refine by text matching)
mapping = []
for c in courses:
    row = {"Course": c}
    lowerc = c.lower()
    for s in skills:
        row[s] = 1 if s in lowerc else 0
    mapping.append(row)
mapping_df = pd.DataFrame(mapping)

# Save into Excel with multiple sheets and a dashboard sheet with charts (xlsxwriter)
with pd.ExcelWriter(excel_out, engine='xlsxwriter') as writer:
    vtu_courses.to_excel(writer, sheet_name="VTU_Courses", index=False)
    job_skill_counts.to_excel(writer, sheet_name="Job_Skills", index=False)
    mapping_df.to_excel(writer, sheet_name="Mapping_Matrix", index=False)
    # Create a dashboard sheet
    workbook  = writer.book
    dashboard = workbook.add_worksheet("Dashboard")
    # add a bar chart of top skills
    chart = workbook.add_chart({'type': 'column'})
    # write skills table for chart
    job_skill_counts[['skill','demand_score']].head(20).to_excel(writer, sheet_name="Dashboard_Data", index=False)
    # configure chart using that sheet range
    chart.add_series({
        'name': 'Skill Demand',
        'categories': '=Dashboard_Data!$A$2:$A$21',
        'values':     '=Dashboard_Data!$B$2:$B$21',
    })
    chart.set_title({'name': 'Top Job Skills Demand'})
    dashboard.insert_chart('B2', chart)
print("Excel updated:", excel_out)
