import io
import json
from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
from scheduler.ga_solver import GeneticAlgorithmSolver

app = Flask(__name__)

DEFAULT_DOMAINS = ['Management', 'PR', 'Creative Management', 'Creative Digital']

def get_default_dataset():
    volunteers = []
    first_names = ['Aarav', 'Ananya', 'Rohan', 'Priya', 'Ishaan', 'Sneha', 'Kabir', 'Riya', 'Vihaan', 'Diya']
    last_names = ['Sharma', 'Gupta', 'Verma', 'Agrawal', 'Singh', 'Mehta', 'Joshi', 'Chopra']

    for i in range(1, 46):
        fname = first_names[i % len(first_names)]
        lname = last_names[i % len(last_names)]
        count = (i % 2) + 1
        shuffled = list(DEFAULT_DOMAINS)
        shuffled.sort(key=lambda x: (i * 7) % 13)
        volunteers.append({
            'id': i,
            'name': f"{fname} {lname}",
            'email': f"{fname.lower()}.{lname.lower()}{i}@jiit.ac.in",
            'domains': shuffled[:count]
        })

    interviewers = []
    int_id = 1
    for domain in DEFAULT_DOMAINS:
        for idx in range(1, 4):
            fname = first_names[(int_id * 3) % len(first_names)]
            lname = last_names[(int_id * 5) % len(last_names)]
            interviewers.append({
                'id': int_id,
                'name': f"Prof. {fname} {lname}",
                'domain': domain,
                'available_slots': list(range(1, 25))
            })
            int_id += 1
    return volunteers, interviewers

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/sample-data', methods=['GET'])
def get_sample_data():
    vols, ints = get_default_dataset()
    return jsonify({'volunteers': vols, 'interviewers': ints})

@app.route('/api/parse-excel', methods=['POST'])
def parse_excel():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['file']
    sheet_type = request.form.get('type', 'volunteers')

    try:
        if file.filename.endswith(('.xlsx', '.xls')):
            book = pd.ExcelFile(file)
            # Use the matching sheet if the workbook has one, else the first sheet
            wanted = 'Volunteers' if sheet_type == 'volunteers' else 'Panelists'
            df = book.parse(wanted if wanted in book.sheet_names else 0)
        else:
            df = pd.read_csv(file)
        if sheet_type == 'volunteers':
            data = []
            for idx, row in df.iterrows():
                domains_raw = str(row.get('Domains', row.get('Domain', 'Management')))
                domains = [d.strip() for d in domains_raw.split(',') if d.strip()]
                data.append({
                    'id': idx + 1,
                    'name': str(row.get('Volunteer Name', row.get('Name', f'Volunteer {idx+1}'))),
                    'email': str(row.get('Email', f'v{idx+1}@jiit.ac.in')),
                    'domains': domains
                })
            return jsonify({'volunteers': data})
        else:
            data = []
            for idx, row in df.iterrows():
                data.append({
                    'id': idx + 1,
                    'name': str(row.get('Panelist Name', row.get('Name', f'Panelist {idx+1}'))),
                    'domain': str(row.get('Domain', 'Management')),
                    'available_slots': list(range(1, 25))
                })
            return jsonify({'interviewers': data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/solve-ga', methods=['POST'])
def run_ga():
    data = request.json or {}
    volunteers = data.get('volunteers', [])
    interviewers = data.get('interviewers', [])
    params = data.get('params', {})

    if not volunteers or not interviewers:
        vols, ints = get_default_dataset()
        volunteers = volunteers or vols
        interviewers = interviewers or ints

    solver = GeneticAlgorithmSolver(
        volunteers=volunteers,
        interviewers=interviewers,
        days=int(params.get('days', 3)),
        slots_per_day=int(params.get('slotsPerDay', 6)),
        rooms=int(params.get('rooms', 4)),
        pop_size=int(params.get('popSize', 60)),
        max_generations=int(params.get('maxGenerations', 300)),
        patience=int(params.get('patience', 80))
    )

    results = solver.solve()
    return jsonify(results)

@app.route('/api/export-excel', methods=['POST'])
def export_excel():
    data = request.json or {}
    schedule = data.get('schedule', [])

    if not schedule:
        return jsonify({'error': 'No schedule data available'}), 400

    df_volunteers = pd.DataFrame(schedule)
    df_volunteers = df_volunteers[[
        'volunteer_id', 'volunteer_name', 'domain', 'day', 'slot_in_day', 'time_str', 'interviewer_name', 'room'
    ]].rename(columns={
        'volunteer_id': 'Volunteer ID',
        'volunteer_name': 'Volunteer Name',
        'domain': 'Domain',
        'day': 'Assigned Day',
        'slot_in_day': 'Slot #',
        'time_str': 'Time',
        'interviewer_name': 'Panelist Assigned',
        'room': 'Room #'
    })

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_volunteers.to_excel(writer, sheet_name='Volunteer_Schedule', index=False)
        
    output.seek(0)
    return send_file(
        output,
        download_name="SlotWise_Generated_Timetable.xlsx",
        as_attachment=True,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)