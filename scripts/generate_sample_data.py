import pandas as pd
import random
from pathlib import Path

OUTPUT_PATH = Path(__file__).resolve().parent.parent / 'data' / 'sample_recruitment_data.xlsx'

def generate_excel_files():
    domains = ['Management', 'PR', 'Creative Management', 'Creative Digital']
    first_names = ['Aarav', 'Ananya', 'Rohan', 'Priya', 'Ishaan', 'Sneha', 'Kabir', 'Riya', 'Vihaan', 'Diya']
    last_names = ['Sharma', 'Gupta', 'Verma', 'Agrawal', 'Singh', 'Mehta', 'Joshi', 'Chopra']

    volunteers_data = []
    for i in range(1, 51):
        fname = random.choice(first_names)
        lname = random.choice(last_names)
        chosen_domains = random.sample(domains, k=random.randint(1, 2))
        volunteers_data.append({
            'Volunteer ID': i,
            'Volunteer Name': f"{fname} {lname}",
            'Email': f"{fname.lower()}.{lname.lower()}{i}@jiit.ac.in",
            'Domains': ", ".join(chosen_domains)
        })

    interviewers_data = []
    int_id = 1
    for domain in domains:
        for j in range(1, 4):
            fname = random.choice(first_names)
            lname = random.choice(last_names)
            interviewers_data.append({
                'Panelist ID': int_id,
                'Panelist Name': f"Prof. {fname} {lname}",
                'Domain': domain
            })
            int_id += 1

    df_volunteers = pd.DataFrame(volunteers_data)
    df_interviewers = pd.DataFrame(interviewers_data)

    with pd.ExcelWriter(OUTPUT_PATH, engine='openpyxl') as writer:
        df_volunteers.to_excel(writer, sheet_name='Volunteers', index=False)
        df_interviewers.to_excel(writer, sheet_name='Panelists', index=False)

    print(f"Successfully generated '{OUTPUT_PATH}'!")

if __name__ == '__main__':
    generate_excel_files()