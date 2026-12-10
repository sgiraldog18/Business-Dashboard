# Business Intelligence Dashboard Project

## Project Overview

You will build a professional, interactive Business Intelligence dashboard using Gradio that enables non-technical stakeholders to explore and analyze business data. The application should allow users to upload datasets, apply filters, generate visualizations, and extract actionable insights—all through an intuitive web interface.

This project emphasizes practical data science skills: cleaning and transforming data with pandas, creating meaningful visualizations, and designing user-friendly applications.

## Learning Objectives

By completing this project, you will:

- Design and implement a complete data analysis application with a user-friendly interface
- Apply pandas operations for data manipulation, aggregation, and transformation
- Create interactive visualizations that communicate insights effectively
- Write clean, modular, and well-documented code
- Handle real-world data quality issues (missing values, inconsistent formats, outliers)

## Technical Requirements

### Core Technologies

- **pandas**: All data manipulation and analysis
- **Gradio**: Web interface for the application
- **matplotlib/seaborn/plotly**: Visualizations
- **Python 3.8+**: Following best practices and PEP 8 style guide

### Minimum Features

#### 1. Data Upload & Validation (15%)

- Upload CSV or Excel files through Gradio interface
- Display basic dataset information (shape, columns, data types)
- Show data preview (first/last N rows)
- Handle common data issues gracefully with informative error messages

#### 2. Data Exploration & Summary Statistics (20%)

Automated data profiling:
- **Numerical columns**: mean, median, std, min, max, quartiles
- **Categorical columns**: unique values, value counts, mode
- Missing value report
- Correlation matrix for numerical features

#### 3. Interactive Filtering (20%)

Dynamic filtering interface based on column types:
- **Numerical**: range sliders or min/max inputs
- **Categorical**: multi-select dropdowns
- **Date**: date range pickers
- Real-time row count updates as filters are applied
- Display filtered data preview

#### 4. Visualizations (30%)

You must implement at least 4 different visualization types:

- **Time series plot**: Trends over time
- **Distribution plot**: Histogram or box plot for numerical data
- **Category analysis**: Bar chart or pie chart
- **Scatter plot or correlation heatmap**: Show relationships between variables

Requirements:
- User selects which columns to visualize
- Clear titles, labels, and legends
- At least one chart should support different aggregation methods (sum, mean, count, median) that users can choose

#### 5. Insights Generation (10%)

The app should automatically generate at least 2 types of insights:
- **Top/Bottom performers**: Identify highest/lowest values
- **Basic trends or anomalies**: Detect patterns or unusual values

#### 6. Export Functionality (5%)

- Export filtered data as CSV
- Export at least one visualization as PNG

## Project Deliverables

Three separate submissions:
1. **Code (via GitHub)** - 10% of final grade
2. **Technical Report (via Canvas)** - 10% of final grade
3. **Demo Video (via Canvas)** - 10% of final grade

### 1. Gradio Application (Part of Code Submission)

Your app should be organized into clear tabs or sections:

```python
import gradio as gr
import pandas as pd

def create_dashboard():
    with gr.Blocks(theme=gr.themes.Soft()) as demo:
        gr.Markdown("# Business Intelligence Dashboard")
        
        with gr.Tab("Data Upload"):
            # File upload and preview
            pass
        
        with gr.Tab("Statistics"):
            # Summary statistics and profiling
            pass
        
        with gr.Tab("Filter & Explore"):
            # Interactive filtering
            pass
        
        with gr.Tab("Visualizations"):
            # Charts and graphs
            pass
        
        with gr.Tab("Insights"):
            # Automated insights
            pass
    
    return demo

if __name__ == "__main__":
    demo = create_dashboard()
    demo.launch()
```

Key evaluation criteria:
- Is it intuitive and easy to use?
- Does it handle errors gracefully?
- Is it professional in appearance?

### 2. Codebase

Expected structure:

```
project/
│
├── app.py                  # Main Gradio application
├── data_processor.py       # Data loading, cleaning, filtering
├── visualizations.py       # Chart creation functions
├── insights.py             # Automated insight generation
├── utils.py               # Helper functions
├── requirements.txt        # Dependencies
├── README.md              # Setup and usage instructions
└── data/                  # Sample datasets (at least 2)
    ├── sample1.csv
    └── sample2.csv
```

Code quality checklist:
- Clear, descriptive variable and function names
- Docstrings for all functions
- Proper error handling with try/except blocks
- No hardcoded values (use constants)
- Modular functions (each does one thing well)
- Follows PEP 8 style guidelines

### 3. Technical Report

Report structure (~6 pages):

1. **Executive Summary (0.5 page)**
   - Brief project overview and key features

2. **Problem Statement & Use Case (1 page)**
   - What business problem does this solve?
   - Who are the target users?

3. **System Architecture & Design (1 page)**
   - High-level architecture diagram
   - Strategy Pattern implementation explanation

4. **Data Processing with pandas (1.5 pages)**
   - Key pandas operations used
   - Data cleaning and filtering approaches
   - How you handle edge cases

5. **Visualization Strategy (1 page)**
   - Chart types chosen and why
   - How visualizations communicate insights

6. **AI Tools Usage (0.5 page)**
   - Which AI tools you used and how
   - What code was AI-generated vs. written by you
   - How you validated AI-generated code

7. **Testing & Future Enhancements (0.5 page)**
   - How you tested the application
   - What you would add with more time

8. **Gradio Application Link**
   - Include a link to your deployed Gradio app (use Hugging Face Spaces)

### 4. Demo Video (Graded Separately - 10% of Final Grade)

**Important**: The demo video is submitted as a separate Canvas assignment and is worth 10% of your final grade. The video requirements are described below for your reference, but full grading details will be provided in the separate Demo Video assignment.

You will record a 10-minute (or less) screen capture video with two main parts:

#### Part A: Code Walkthrough (4-5 minutes)
- Show your project structure and explain the organization
- Walk through your Strategy Pattern implementation:
  - Show the abstract class/interface
  - Show at least 2 concrete strategy classes
  - Explain how they're used in your application
  - Explain why this pattern is beneficial
- Highlight 1-2 key functions in your data processing or visualization code
- Briefly mention how you handle errors and edge cases

#### Part B: Gradio Application Demo (5-6 minutes)
- **1 minute**: Introduction - what problem does this solve and who uses it?
- **3-4 minutes**: Live demonstration of all key features:
  - Upload and validate data
  - Show data profiling and statistics
  - Demonstrate interactive filtering
  - Show all 4 visualization types
  - Display automated insights
  - Export data and/or visualizations
- **1 minute**: Highlight one interesting insight from your data
- **30 seconds**: What you're most proud of or what you learned

See the separate Demo Video Canvas assignment for submission details and grading rubric.

## Using AI Tools Responsibly

You are encouraged to use AI tools (Claude, ChatGPT, GitHub Copilot, etc.)! These are standard professional tools.

### What's Allowed
✅ Brainstorming ideas and design approaches  
✅ Generating boilerplate code  
✅ Debugging errors  
✅ Writing documentation  
✅ Learning new libraries  

### What's Required
📝 Document your AI tool usage in your report  
🧠 Understand every line of code you submit  
✅ Validate all AI-generated code  
💭 Think critically about design decisions  

### Best Practices

Use AI as a pair programmer, not a replacement:
- Review and understand all AI-generated code
- Test everything thoroughly
- Customize solutions for your specific needs
- Make it your own

In your report, be specific:
- "Used Claude to generate initial Gradio interface structure, then customized it for my specific features"
- "GitHub Copilot suggested pandas groupby operations, which I validated and optimized"
- "ChatGPT helped me debug a filtering issue with categorical data"

**Remember**: We're evaluating your ability to think critically about software design and understand the code you submit.

## Suggested Datasets & Domains

Examples of datasets:

### Option 1: E-commerce / Retail
- **Key metrics**: Revenue trends, top products, sales by category
- **Sample dataset**: Online Retail Dataset

### Option 2: Sales Operations
- **Key metrics**: Sales by rep/region, conversion rates, pipeline analysis
- **Sample dataset**: Sales Data

### Option 3: Financial Analysis
- **Key metrics**: Portfolio performance, transaction patterns, spending trends
- **Sample dataset**: Stock Market Data

You can also find datasets on Kaggle, data.gov, or UCI ML Repository.

## Grading Overview

This project has three separate submissions, each worth 10% of your final grade:

### Code Submission Grading (10% of Final Grade) - GitHub

| Component | Weight | Criteria |
|-----------|--------|----------|
| Data upload & validation | 10% | Handles CSV/Excel formats, validates inputs, clear error messages |
| Data profiling & statistics | 15% | Comprehensive statistics for all column types, correlation matrix |
| Interactive filtering | 20% | Dynamic filters for different data types, real-time updates |
| Visualizations (min 4 types) | 30% | Diverse charts, proper labels, user controls, aggregation options |
| Insights & export | 10% | Automated insights, CSV/image export functionality |
| Code quality & organization | 15% | Clean code, proper structure, documentation, PEP 8 compliance |

### Technical Report Grading (10% of Final Grade)

| Component | Weight | Criteria |
|-----------|--------|----------|
| Executive summary & problem statement | 15% | Clear overview, well-defined problem and target users |
| System architecture & design decisions | 25% | Architecture diagram, data flow explanation, design rationale |
| Technical implementation | 25% | pandas operations, visualization strategy, edge case handling |
| AI tools usage | 15% | Clear documentation of AI tool usage and validation process |
| Writing quality & organization | 20% | Professional writing, well-organized, proper formatting, 5-6 pages |

### Demo Video Grading (10% of Final Grade)

| Component | Weight | Criteria |
|-----------|--------|----------|
| Code walkthrough | 40% | Clear explanation of code structure, key functions, technical decisions |
| Application demonstration | 40% | Shows all features working correctly, clear explanation, good pacing |
| Technical quality & communication | 20% | Good audio/video quality, clear speech, within 10-minute limit |

## Implementation Timeline

### Suggested Timeline

| Week | Tasks |
|------|-------|
| **Week 1: Foundation** | Set up project structure<br>Choose domain and dataset<br>Implement data upload and preview<br>Start data profiling features |
| **Week 2: Core Features** | Complete data profiling and statistics<br>Create filtering interface<br>Begin visualization implementations |
| **Week 3: Visualizations & Features** | Complete all 4 visualization types<br>Add insights generation<br>Add export functionality<br>Polish user interface |
| **Week 4: Documentation & Submission** | Test thoroughly with multiple datasets<br>Write technical report<br>Record demo video<br>Final code cleanup and documentation<br>Submit all three deliverables |

## Key Tips

### pandas Best Practices

```python
# Efficient data loading
def load_data(file):
    """Load CSV or Excel with error handling"""
    try:
        if file.name.endswith('.csv'):
            return pd.read_csv(file.name)
        elif file.name.endswith(('.xlsx', '.xls')):
            return pd.read_excel(file.name)
        else:
            raise ValueError("Unsupported file format")
    except Exception as e:
        raise Exception(f"Error loading file: {str(e)}")

# Handle missing data
df = df.fillna(method='ffill')  # or df.dropna()

# Efficient filtering
filtered_df = df[(df['column'] >= min_val) & (df['column'] <= max_val)]
```

### Gradio Tips

```python
# Use State to persist data
with gr.Blocks() as demo:
    df_state = gr.State(value=None)
    
    upload_btn.click(
        fn=load_data,
        inputs=[file_input],
        outputs=[df_state, preview]
    )
```

### Common Pitfalls to Avoid

- Don't reload data repeatedly—use Gradio State
- Always check for missing values before calculations
- Validate that selected columns exist
- Handle empty DataFrames after filtering
- Test with different dataset sizes

## Submission Requirements

Three separate submissions required:

### Submission 1: Code (via GitHub) - 10% of Final Grade

**Create a GitHub repository** named: `LastName_FirstName_BIDashboard`

**Repository must include:**
- All source code files
- `requirements.txt` with all dependencies
- `README.md` with:
  - Project title and brief description
  - Setup instructions (how to install dependencies)
  - How to run the application
  - Brief feature overview
- At least 2 sample datasets in `data/` folder

**Submit the GitHub repository URL via Canvas**

### Submission 2: Technical Report (via Canvas) - 10% of Final Grade

Upload PDF document (5-6 pages) named: `LastName_FirstName_Report.pdf`

**Must include all sections:**
- Executive Summary
- Problem Statement & Use Case
- System Architecture & Design (include Gradio app link if deployed)
- Data Processing with pandas
- Visualization Strategy
- AI Tools Usage
- Testing & Future Enhancements

### Submission 3: Demo Video (via Canvas) - 10% of Final Grade

Upload video file named: `LastName_FirstName_Demo.mp4` (or .mov)

**Video requirements:**
- Maximum length: 10 minutes
- Part A (5 min): Code walkthrough showing structure and key functions
- Part B (5 min): Complete Gradio application demonstration
- Format: MP4 or MOV
- Audio: Clear narration throughout

## Submission Checklist

### Submission 1 - Code (GitHub):
- [ ] GitHub repository created with proper naming
- [ ] Code runs without errors
- [ ] README includes all required information
- [ ] At least 2 sample datasets included
- [ ] All required features implemented
- [ ] Repository URL submitted via Canvas

### Submission 2 - Report (Canvas):
- [ ] Technical report PDF uploaded
- [ ] Report is 5-6 pages
- [ ] All 7 sections included
- [ ] Gradio app link or setup instructions included

### Submission 3 - Video (Canvas):
- [ ] Demo video uploaded
- [ ] Video is 10 minutes or less
- [ ] Includes code walkthrough (Part A)
- [ ] Includes complete app demo (Part B)
- [ ] Audio is clear and understandable

## Frequently Asked Questions

**Q: Can I use plotly instead of matplotlib?**  
A: Yes! Any Python visualization library works.

**Q: How large should datasets be?**  
A: Your app should handle 1,000-10,000 rows comfortably.

**Q: Can AI tools write all my code?**  
A: You can use them extensively, but must understand everything you submit. Document your AI usage in the technical report.

**Q: Can I work with proprietary data?**  
A: Only with permission and if you can include a sample (with sensitive info removed).

**Q: Do I need to submit all three parts on the same day?**  
A: They all have the same due date, but you can submit them at different times if needed. Make sure to complete all three by the deadline.

## Academic Integrity

- You may use AI tools, but you must document their use
- You may discuss ideas with classmates, but submit your own work
- All code you submit must be code you understand and can explain
- Do not copy code from other students or previous projects
- Cite any external resources or libraries you use beyond the core requirements

---

**This project is your chance to build something practical and showcase your pandas and data visualization skills. It's also a great portfolio piece for potential employers!**

## Submission Summary

1. **Code → GitHub** (10% of final grade)
2. **Report → Canvas** (10% of final grade)
3. **Video → Canvas** (10% of final grade)

**Total: 30% of Final Grade**
