<!-- Improved compatibility of back to top link -->
<a id="readme-top"></a>

<!-- PROJECT SHIELDS -->
<div align="center">

[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![LinkedIn][linkedin-shield]][linkedin-url]

</div>

<!-- PROJECT LOGO -->
<br />
<div align="center">
  <h3 align="center"> Advanced Travel Planner Using LLMs</h3>

  <p align="center">
    A smart web application that integrates Google Maps, real-time weather, and time zone localization, enhanced with LLM-based weather summarization.  
    <br />
    <a href="https://github.com/MalisettyBhavani/Advanced-Travel-Planner-App-Using-LLM"><strong>Explore the repo »</strong></a>
    <br />
    <br />
    <a href="#usage">View Usage</a>
    ·
    <a href="https://github.com/MalisettyBhavani/Advanced-Travel-Planner-App-Using-LLM/issues">Report Bug</a>
    ·
    <a href="https://github.com/MalisettyBhavani/Advanced-Travel-Planner-App-Using-LLM/issues">Request Feature</a>
  </p>
</div>

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#about-the-project">About The Project</a></li>
    <li><a href="#built-with">Built With</a></li>
    <li><a href="#getting-started">Getting Started</a></li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->
## 🔍 About The Project

This project delivers a **unified travel planning platform** that combines driving route navigation, dynamic weather forecasting, and time zone–aware arrival times. Unlike existing tools, it leverages **Large Language Models (LLMs)** to provide **simplified, actionable weather summaries** tailored for travelers.

### ✨ Key Features:
- 🚗 **Route Navigation**: Powered by **Google Maps API**, including intermediate stops.  
- 🌦️ **Real-time Weather Forecasts**: Retrieved from **Tomorrow.io API** for locations along the route.  
- ⏰ **Time Zone Localization**: ETAs adjusted automatically using **TimezoneFinder**.  
- 🤖 **LLM-based Summaries**: GPT generates concise, human-friendly travel weather insights.  
- 🗺️ **Interactive Visualizations**: Routes and weather displayed on an integrated map with charts.  

### 💡 Why This Project Matters:
Travelers, logistics operators, and event planners often struggle with fragmented tools (maps vs. weather vs. time zones). This system solves that by offering:
- Accurate, **time zone–aware ETAs**  
- **Weather insights along routes** for safer planning  
- **Actionable summaries** instead of raw data  
- A **single interface** for navigation + weather  

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

<!-- BUILT WITH -->
### 🛠️ Built With

* [![Django][Django-badge]][Django-url]
* [![Google Maps][Maps-badge]][Maps-url]
* [![Tomorrow.io][Tomorrow-badge]][Tomorrow-url]
* [![TimezoneFinder][Timezone-badge]][Timezone-url]
* [![Python][Python-badge]][Python-url]
* [![mpld3][Mpld3-badge]][Mpld3-url]
* [![OpenAI][OpenAI-badge]][OpenAI-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

<!-- GETTING STARTED -->
## 🚀 Getting Started

### Prerequisites
Install the required dependencies:
pip install django requests timezonefinder mpld3 openai
You’ll also need API keys:

Google Maps API Key

Tomorrow.io Weather API Key

OpenAI API Key (for LLM summarization)

Installation

Clone the repository:

git clone https://github.com/MalisettyBhavani/Advanced-Travel-Planner-App-Using-LLM.git
cd Advanced-Travel-Planner-App-Using-LLM


Add your API keys to an .env file:

GOOGLE_MAPS_API_KEY=your_google_maps_api_key
TOMORROW_IO_API_KEY=your_tomorrow_io_api_key
OPENAI_API_KEY=your_openai_api_key


Run the Django server:

python manage.py runserver


Open the app in your browser at:

http://127.0.0.1:8000/

<p align="right">(<a href="#readme-top">back to top</a>)</p>
<!-- USAGE -->
📌 Usage

Enter source, destination, date, and time.

View the route on Google Maps with intermediate cities.

Get real-time weather forecasts along the route.

See time zone–adjusted ETAs for each stop.

Receive LLM-based summaries that translate raw data into human-friendly advice.

Interact with the route and weather charts for deeper insights.

This app is ideal for:

🚚 Logistics and supply chain operators

🎉 Event and travel planners

🚗 Individual travelers planning road trips

🚨 Emergency response coordination

<p align="right">(<a href="#readme-top">back to top</a>)</p>
<!-- ROADMAP -->
📍 Roadmap

 Integrate Google Maps API for route navigation

 Fetch weather data along routes with Tomorrow.io

 Adjust ETAs across time zones

 Generate GPT-based weather summaries

 Add traffic and congestion data

 Expand support to public transportation routes

 Enhance frontend with real-time interactive dashboards

<p align="right">(<a href="#readme-top">back to top</a>)</p>
<!-- CONTRIBUTING -->
🤝 Contributing

Fork the project

Create your feature branch (git checkout -b feature/AmazingFeature)

Commit your changes (git commit -m 'Add some AmazingFeature')

Push to the branch (git push origin feature/AmazingFeature)

Open a Pull Request

<p align="right">(<a href="#readme-top">back to top</a>)</p>
<!-- CONTACT -->
📬 Contact

Bhavani Malisetty
Email: bmalisetty@unomaha.edu

GitHub

LinkedIn

Project Link: Advanced Travel Planner App Using LLMs

<p align="right">(<a href="#readme-top">back to top</a>)</p>
<!-- ACKNOWLEDGMENTS -->
🙏 Acknowledgments

Google Maps API

Tomorrow.io Weather API

TimezoneFinder

mpld3

Django Documentation

OpenAI API

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS & IMAGES -->
[contributors-shield]: https://img.shields.io/github/contributors/MalisettyBhavani/ChatBot_Creation_Using_LLM.svg?style=for-the-badge
[contributors-url]: https://github.com/MalisettyBhavani/ChatBot_Creation_Using_LLM/graphs/contributors
[forks-shield]: https://img.shields.io/github/forks/MalisettyBhavani/ChatBot_Creation_Using_LLM.svg?style=for-the-badge
[forks-url]: https://github.com/MalisettyBhavani/ChatBot_Creation_Using_LLM/network/members
[stars-shield]: https://img.shields.io/github/stars/MalisettyBhavani/ChatBot_Creation_Using_LLM.svg?style=for-the-badge
[stars-url]: https://github.com/MalisettyBhavani/ChatBot_Creation_Using_LLM/stargazers
[issues-shield]: https://img.shields.io/github/issues/MalisettyBhavani/ChatBot_Creation_Using_LLM.svg?style=for-the-badge
[issues-url]: https://github.com/MalisettyBhavani/ChatBot_Creation_Using_LLM/issues
[LangChain-badge]: https://img.shields.io/badge/LangChain-000000?style=for-the-badge&logo=chainlink&logoColor=white
[LangChain-url]: https://python.langchain.com/
[Palm-badge]: https://img.shields.io/badge/Google%20Palm-4285F4?style=for-the-badge&logo=google&logoColor=white
[Palm-url]: https://developers.generativeai.google/products/palm
[HuggingFace-badge]: https://img.shields.io/badge/Hugging%20Face-FFCC00?style=for-the-badge&logo=huggingface&logoColor=black
[HuggingFace-url]: https://huggingface.co/
[FAISS-badge]: https://img.shields.io/badge/FAISS-005571?style=for-the-badge
[FAISS-url]: https://github.com/facebookresearch/faiss
[Streamlit-badge]: https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white
[Streamlit-url]: https://streamlit.io/
[Dotenv-badge]: https://img.shields.io/badge/python--dotenv-367cfe?style=for-the-badge
[Dotenv-url]: https://pypi.org/project/python-dotenv/
[linkedin-shield]: https://img.shields.io/badge/-LinkedIn-black.svg?style=for-the-badge&logo=linkedin&colorB=555
[linkedin-url]: https://www.linkedin.com/in/bhavani-malisetty/

