# 🏅 Olympics History Analysis

An interactive data analysis project exploring the history of the Olympic Games through athlete participation, medal achievements, sports, and historical trends.

This project uses Python, Pandas, Plotly, and Streamlit to clean, analyze, and visualize Olympic data, transforming raw historical records into meaningful insights through an interactive dashboard.

## 🎯 Project Objectives

The main objectives of this project are to:

- Explore historical Olympic Games data and identify meaningful patterns.
- Analyze medal distributions across countries, sports, and events.
- Investigate athlete participation and demographic trends.
- Examine gender participation throughout Olympic history.
- Understand how Olympic sports and events have evolved.
- Build an interactive dashboard to communicate findings effectively.

## 📊 Dataset

**Source:** [120 Years of Olympic History – Kaggle](https://www.kaggle.com/datasets/heesoo37/120-years-of-olympic-history-athletes-and-results)

The dataset contains historical Olympic athlete and event records from 1896 to 2016.

### Dataset Files

| File | Description |
|---|---|
| `athlete_events.csv` | Athlete information, participation, sports, events, and medal results |
| `noc_regions.csv` | Mapping of National Olympic Committee (NOC) codes to regions and countries |

## 🧹 Data Cleaning & Preparation

Before performing the analysis, the raw dataset was examined and prepared through several steps:

- Identifying and handling exact duplicate records.
- Investigating repeated athlete-event combinations.
- Examining missing values in Age, Height, Weight, and Medal columns.
- Mapping NOC codes to their corresponding regions.
- Investigating team and pair events to ensure medal counts are not inflated.
- Preparing structured datasets for different analytical sections.

Special attention was given to medal-counting rules, particularly for team and pair events, to distinguish athlete participation records from actual medal awards.

## 📈 Exploratory Data Analysis

The project explores several dimensions of Olympic history:

### 1. Medal Analysis
- Medal distribution across countries.
- Gold, Silver, and Bronze medal comparisons.
- Medal achievements across Olympic editions.
- Medal analysis by sport and event type.
- Individual versus team/pair event comparisons.

### 2. Athlete & Participation Analysis
- Athlete participation across Olympic editions.
- Gender participation trends.
- Age distribution of athletes.
- Athlete demographics and physical characteristics.

### 3. Sports & Events Analysis
- Distribution of sports and events.
- Evolution of Olympic events over time.
- Medal distribution across different event types.
- Comparison of individual, pair, and team competitions.

### 4. Historical Trends
- Changes in Olympic participation over time.
- Country representation across Olympic editions.
- Historical patterns in medal achievements.

## 🖥️ Interactive Dashboard

The project includes a multi-page Streamlit application that presents the analysis through interactive charts and visualizations.

Users can explore different analytical sections through the dashboard and interact with the available visualizations and filters.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data manipulation and cleaning |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Plotly | Interactive charts |
| Streamlit | Interactive web application |
| Jupyter Notebook | Data exploration and analysis |
| Git & GitHub | Version control and collaboration |

## 📁 Project Structure

```text
Olympics-history-analysis/
│
├── app.py
│
├── pages/
│   ├── ... 
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   ├── ...
│
├── utils/
│   └── ...
│
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/omarabushanab/Olympics-history-analysis.git
```

### 2. Navigate to the project directory

```bash
cd Olympics-history-analysis
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Streamlit application

```bash
streamlit run app.py
```

The application will open locally at:

`http://localhost:8501`

## Deployed
### Streamlit

follow link: https://olympics-history.streamlit.app

## 👥 Project Team

This project was developed collaboratively by:

| Team Member | Role |
|---|---|
| Mohamed Hamzawy | Member 1 – Data Analysis & Visualization |
| Hala Mohamed | Member 2 – Data Cleaning, Preparation & Medal Analysis |
| Omar Abu Shanab | Member 3 – Data Analysis & Visualization |

## 📚 Learning Outcomes

Through this project, we gained practical experience in:

- Real-world data cleaning and preprocessing.
- Exploratory Data Analysis (EDA).
- Handling missing values and duplicate records.
- Understanding data relationships and aggregation rules.
- Designing meaningful data visualizations.
- Developing interactive dashboards using Streamlit.
- Collaborative development using Git and GitHub.

---

**Explore Olympic history. Discover patterns. Turn data into insights.** 🏅
