# 🍽️ AI Food Health Monitoring System

An AI-powered food and health monitoring application built using Streamlit, TensorFlow, EfficientNet, SQLite, and LLaMA-based AI models.

## 🚀 Features

- 🍕 Food Image Recognition using EfficientNet
- 🔥 Calorie Estimation
- 📊 BMI & BMR Calculation
- 🥗 Personalized Diet Plan Generation
- 🧠 AI Health Assistant using LLaMA/Ollama
- 📈 Weekly Nutrition Analytics Dashboard
- 📄 PDF Health Report Generation
- 🔐 Secure User Authentication with SHA-256
- 📉 Interactive Charts using Altair & Matplotlib

---

## 🛠️ Tech Stack

- Python
- Streamlit
- TensorFlow / Keras
- EfficientNet
- SQLite
- Pandas & NumPy
- Altair & Matplotlib
- Ollama (LLaMA 3)
- ReportLab

---

## 📂 Project Structure

```bash
AI_food_project/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── food_nutrition.xlsx
├── calories.xlsx
├── label.pkl
├── labels.pkl
```

---

## ⚙️ Installation

### 1️⃣ Clone Repository

```bash
git clone https://github.com/your-username/AI_food_project.git
cd AI_food_project
```

### 2️⃣ Create Virtual Environment

```bash
python -m venv food_env
```

### 3️⃣ Activate Environment

#### Windows

```bash
food_env\Scripts\activate
```

#### Linux / Mac

```bash
source food_env/bin/activate
```

### 4️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Run Application

```bash
streamlit run app.py
```

---

## 🤖 Ollama Setup

Install Ollama and run LLaMA 3 locally:

```bash
ollama run llama3
```

The application uses:

```python
http://localhost:11434/api/chat
```

---

## 📸 Screenshots

Add your project screenshots here.

---

## 📌 Future Improvements

- Cloud Deployment
- Real-time Meal Recommendations
- Mobile App Integration
- Advanced Nutrition Prediction
- Multi-language Support

---

## 👨‍💻 Author

Gayatri Devi