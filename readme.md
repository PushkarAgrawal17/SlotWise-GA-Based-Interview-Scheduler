# 📅 SlotWise: GA-Based Interview Scheduler

> **Course:** Fundamentals of Soft Computing Lab (`26B16CS311`)  
> **Institution:** Jaypee Institute of Information Technology (JIIT), Noida  
> **Academic Session:** B.Tech CSE — 5th Semester  
> **Stack:** Python, Flask, Genetic Algorithm, HTML5/Tailwind CSS (Bauhaus Design System), Alpine.js, Chart.js, OpenPyXL, Pandas

---

> **Status: work in progress.** The current solver uses tournament selection, student-block crossover, elitism and mutation, and scores hard clashes plus workload balance. Rooms are assigned after scheduling, so they cannot be double-booked. Penalties P1, P2, P3 and P5 are planned, not yet implemented.

## 📌 Project Overview

**SlotWise** is an automated, soft-computing-driven interview timetabling application designed to solve student-society recruitment scheduling bottlenecks. 

During recruitment drives, hundreds of applicants apply across multiple domains (*Management, PR, Creative Management, Creative Digital*). Manually assigning candidates to domain interviewers under constrained time slots and room capacity leads to schedule clashes, unfair interviewer workload distribution, back-to-back fatigue, and candidate inconvenience (multiple day visits).

This project models interview timetabling as an **NP-hard constrained combinatorial optimization problem** and solves it using a **Genetic Algorithm (GA)** engine backed by a minimalistic Flask web controller and a modernist Bauhaus-inspired dashboard interface.

---

## 👥 Team Members

- Harsimran Singh
- Shreysi Gupta
- Atharv Aditya
- Pushkar Agrawal

**Course Faculty:** Dr. Ankita Verma | Dr. Jagriti

---

## 🔬 Mathematical Model & GA Formulation (Target Design)

The objective is to minimize a weighted penalty fitness function $F(x)$ combining **4 Hard Rules** (zero violations required for feasibility) and **5 Soft Human Preferences**:

$$F(x) = 1000 \cdot H(x) + 20 \cdot P_1(x) + 10 \cdot P_2(x) + 5 \cdot P_3(x) + 100 \cdot P_4(x) + 15 \cdot P_5(x)$$

### 🚫 Hard Constraints $H(x) = H_1 + H_2 + H_3 + H_4$ (Weight = 1000)
- **$H_1$ (Interviewer Conflict):** An interviewer cannot be assigned to more than one interview in the same slot.
- **$H_2$ (Student Conflict):** A student cannot attend two domain interviews simultaneously.
- **$H_3$ (Unavailability):** Nobody is assigned to a slot where they are marked unavailable.
- **$H_4$ (Room Capacity Exceeded):** Total concurrent interviews in a slot cannot exceed total available physical rooms ($R$).

### 🎯 Soft Penalties $P_1 \dots P_5$ (Human Factors)
- **$P_1$ (Interviewer Fatigue, Weight = 20):** Penalizes > 3 consecutive back-to-back interviews.
- **$P_2$ (Student Gap, Weight = 10):** Prevents back-to-back slots for multi-domain applicants.
- **$P_3$ (Compact Day, Weight = 5):** Minimizes idle empty slots between an interviewer’s first and last slot of the day.
- **$P_4$ (Workload Balance, Weight = 100):** Minimizes variance between maximum and minimum assigned interviews among interviewers of the same domain.
- **$P_5$ (Multi-Day Student Visits, Weight = 15):** Minimizes calling a student across multiple separate calendar days.

---

## 🧬 Genetic Algorithm Design

1. **Chromosome Encoding:** Vector of tuple assignments `(slot_t, interviewer_k)` for each interview task `i`.
2. **Student-Block Crossover (Probability = 0.7):** Copies all interviews of a selected student as a single unit from Parent A or Parent B to preserve day compacting and gap preferences.
3. **Smart Mutation (Probability = 0.15):** Reassigns an interview to another valid slot or available domain interviewer.
4. **Tournament Selection (Size = 3):** Selects parents with elitism (preserving top 4 fittest schedules unchanged across generations).

---

## 📸 Key Features & UI System

- **Bauhaus Constructivist Interface:** Clean, high-contrast modernist UI built with primary color blocking (`Red #D02020`, `Blue #1040C0`, `Yellow #F0C020`), geometric typography (Google's *Outfit*), and hard 4px offset box shadows.
- **Capacity Overload Guard:** Dynamic capacity calculator ($\text{Total Required Interviews} / \text{Available Room-Slots}$) with an **Auto-Expand Calendar** feature to scale room/slot limits if load exceeds optimal capacity ($\le 85\%$).
- **Convergence Graph:** Chart.js graph of the best Fitness Penalty $F(x)$ across generations.
- **Flexible Data Upload & Synthetic Preloader:** Instant 1-click synthetic dataset generator (45+ students, 12 faculty interviewers) plus custom Excel/CSV file upload support.
- **Multi-View Schedule & Excel Export:** Views categorized by *Volunteer Schedule*, *Panelist Roster*, and *Master Matrix View*, complete with downloadable `.xlsx` reports via OpenPyXL.

---

## 📁 Repository Structure

```text
slotwise/
├── app.py                          # Flask web server & API routes
├── scheduler/
│   ├── __init__.py
│   └── ga_solver.py                # Genetic Algorithm optimization engine
├── scripts/
│   └── generate_sample_data.py     # Generates sample recruitment datasets
├── data/
│   └── sample_recruitment_data.xlsx
├── templates/
│   └── index.html                  # Bauhaus UI frontend template
├── requirements.txt
└── readme.md
```

---

## 🚀 Installation & Local Setup

### Prerequisites
- Python `3.10` or higher
- `pip` (Python Package Installer)

### 1. Clone the repository & set up environment
```bash
git clone https://github.com/PushkarAgrawal17/SlotWise-GA-Based-Interview-Scheduler.git
cd SlotWise-GA-Based-Interview-Scheduler

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Generate Sample Data (Optional)
```bash
python3 scripts/generate_sample_data.py
```

### 4. Run the Flask Web Application
```bash
python3 app.py
```

Open your web browser and navigate to:
**`http://127.0.0.1:5000`**

---

## 📚 Base Research Papers Referenced

1. **[1] E. Sharma, K. Gupta, L. Machinewala, et al. (IIIT Bangalore)** — *"Automated Application Processing,"* arXiv:2204.08695 [cs.SE], 2022.
2. **[2] I. Sbeity, M. Dbouk, and H. Kobeissi (Lebanese University)** — *"Combining the Analytical Hierarchy Process and the Genetic Algorithm to Solve the Timetable Problem,"* IJSEA, vol. 5, no. 4, 2014.

---

## 📄 License

This project is submitted as part of the academic coursework for **Fundamentals of Soft Computing Lab (26B16CS311)** at **Jaypee Institute of Information Technology (JIIT)**.