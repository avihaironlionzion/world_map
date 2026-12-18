import streamlit as st
import streamlit.components.v1 as components
import json
import urllib.request

st.set_page_config(page_title="משחק טריוויה מפת עולם", layout="wide")

@st.cache_data
def load_geojson():
    try:
        url = 'https://raw.githubusercontent.com/datasets/geo-boundaries-world-110m/master/countries.geojson'
        with urllib.request.urlopen(url) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        return {"type": "FeatureCollection", "features": []}

geojo_data = load_geojson()
geojo_str = json.dumps(geojo_data)

html_template = """
<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>משחק מפת עולם מדינית מפורטת</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #f0f4f8;
            margin: 0;
            padding: 10px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        #game-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            width: 100%;
            max-width: 950px;
            background: white;
            padding: 15px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        }
        #map-wrapper {
            width: 100%;
            height: 480px;
            border-radius: 8px;
            border: 2px solid #cbd5e1;
            overflow: hidden;
            position: relative;
        }
        #map {
            width: 100%;
            height: 100%;
            background-color: #b3e5fc;
        }
        #quiz-box {
            display: none;
            width: 100%;
            max-width: 550px;
            background: #f8fafc;
            border: 2px solid #3b82f6;
            border-radius: 8px;
            padding: 15px;
            margin-top: 15px;
            box-sizing: border-box;
        }
        .question-text {
            font-size: 1.2rem;
            margin-bottom: 12px;
            font-weight: bold;
            text-align: center;
            color: #1e293b;
        }
        .options-list {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }
        .option-btn {
            background-color: white;
            border: 1.5px solid #cbd5e1;
            padding: 10px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.95rem;
            font-weight: 500;
            text-align: center;
            transition: all 0.2s;
            color: #334155;
        }
        .option-btn:hover:not(:disabled) {
            background-color: #eff6ff;
            border-color: #3b82f6;
            color: #1e40af;
        }
        .option-btn:disabled {
            cursor: not-allowed;
            opacity: 0.8;
        }
        #score-board {
            font-size: 1.15rem;
            margin-bottom: 10px;
            font-weight: bold;
            color: #1e3a8a;
            background: #dbeafe;
            padding: 6px 18px;
            border-radius: 20px;
        }
        #feedback {
            margin-top: 10px;
            font-weight: bold;
            text-align: center;
            font-size: 1.05rem;
            min-height: 24px;
        }
    </style>
</head>
<body>

    <div id="score-board">ניקוד: <span id="score">0</span> מתוך <span id="attempts">0</span> ניסיונות</div>

    <div id="game-container">
        <div id="map-wrapper">
            <div id="map"></div>
        </div>

        <div id="quiz-box">
            <div class="question-text">איזו מדינה מסומנת במפה?</div>
            <div class="options-list
