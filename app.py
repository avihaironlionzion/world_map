import streamlit as st
import streamlit.components.v1 as components
import json
import urllib.request

st.set_page_config(page_title="משחק טריוויה מפת עולם", layout="wide")

# טעינת ה-GeoJSON
@st.cache_data
def load_geojson():
    try:
        url = 'https://raw.githubusercontent.com/datasets/geo-boundaries-world-110m/master/countries.geojson'
        with urllib.request.urlopen(url) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        return {"type": "FeatureCollection", "features": []}

geojson_data = load_geojson()
geojson_str = json.dumps(geojson_data)

# הגדרת ה-HTML האינטראקטיבי של המשחק (ללא מיקרו-מדינות קטנות)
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
            background-color: #aad3df;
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
            <div class="options-list" id="options-container"></div>
            <div id="feedback"></div>
        </div>
    </div>

    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script>
        const worldGeoJSON = __GEOJSON_DATA__;

        const countryTranslation = {
            "Israel": "ישראל",
            "Palestine": "פלסטין",
            "United States of America": "ארצות הברית",
            "Canada": "קנדה",
            "Mexico": "מקסיקו",
            "Brazil": "ברזיל",
            "Argentina": "ארגנטינה",
            "Russia": "רוסיה",
            "China": "סין",
            "India": "הודו",
            "Australia": "אוסטרליה",
            "South Africa": "דרום אפריקה",
            "Egypt": "מצרים",
            "Saudi Arabia": "ערב הסעודית",
            "France": "צרפת",
            "Spain": "ספרד",
            "United Kingdom": "בריטניה",
            "Italy": "איטליה",
            "Germany": "גרמניה",
            "Japan": "יפן",
            "Greenland": "גרינלנד",
            "Ukraine": "אוקראינה",
            "Poland": "פולין",
            "Turkey": "טורקיה",
            "Greece": "יוון",
            "Sweden": "שבדיה",
            "Norway": "נורווגיה",
            "Finland": "פינלנד",
            "Colombia": "קולומביה",
            "Peru": "פרו",
            "Chile": "צ'ילה",
            "Thailand": "תאילנד",
            "Vietnam": "וייטנאם",
            "Indonesia": "אינדונזיה",
            "Iran": "איראן",
            "Iraq": "עיראק",
            "Kenya": "קניה",
            "Nigeria": "ניגריה",
            "Sudan": "סודאן",
            "New Zealand": "ניו זילנד",
            "Madagascar": "מדגסקר",
            "Iceland": "איסלנד",
            "Algeria": "אלג'יריה",
            "Kazakhstan": "קזחסטן",
            "Pakistan": "פקיסטן",
            "Ethiopia": "אתיופיה",
            "Morocco": "מרוקו",
            "South Korea": "קוריאה הדרומית",
            "North Korea": "קוריאה הצפונית",
            "Philippines": "פיליפינים",
            "Afghanistan": "אפגניסטן",
            "Albania": "אלבניה",
            "Angola": "אנגולה",
            "Austria": "אוסטריה",
            "Azerbaijan": "אזרבייג'ן",
            "Bangladesh": "בנגלדש",
            "Belarus": "בלארוס",
            "Belgium": "בלגיה",
            "Bolivia": "בוליביה",
            "Bosnia and Herzegovina": "בוסניה והרצגובינה",
            "Botswana": "בוטסואנה",
            "Bulgaria": "בולגריה",
            "Cameroon": "קמרון",
            "Central African Republic": "הרפובליקה המרכז-אפריקאית",
            "Chad": "צ'אד",
            "Congo": "קונגו",
            "Costa Rica": "קוסטה ריקה",
            "Croatia": "קרואטיה",
            "Cuba": "קובה",
            "Cyprus": "קפריסין",
            "Czechia": "צ'כיה",
            "Democratic Republic of the Congo": "הרפובליקה הדמוקרטית של קונגו",
            "Denmark": "דנמרק",
            "Ecuador": "אקוודור",
            "El Salvador": "אל סלוודור",
            "Estonia": "אסטוניה",
            "Georgia": "גאורגיה",
            "Ghana": "גאנה",
            "Guatemala": "גואטמלה",
            "Haiti": "האיטי",
            "Honduras": "הונדורס",
            "Hungary": "הונגריה",
            "Ireland": "אירלנד",
            "Ivory Coast": "חוף השנהב",
            "Jordan": "ירדן",
            "Kuwait": "כווית",
            "Kyrgyzstan": "קירגיזסטן",
            "Laos": "לאוס",
            "Latvia": "לטביה",
            "Lebanon": "לבנון",
            "Liberia": "ליבריה",
            "Libya": "לוב",
            "Lithuania": "ליטא",
            "Malaysia": "מלזיה",
            "Mali": "מאלי",
            "Mauritania": "מאוריטניה",
            "Mongolia": "מונגוליה",
            "Montenegro": "מונטנגרו",
            "Mozambique": "מוזמביק",
            "Myanmar": "מיאנמר",
            "Namibia": "נמיביה",
            "Nepal": "נפאל",
            "Netherlands": "הולנד",
            "Nicaragua": "ניקרגואה",
            "Niger": "ניז'ר",
            "Oman": "עומאן",
            "Panama": "פנמה",
            "Papua New Guinea": "פפואה גינאה החדשה",
            "Paraguay": "פרגוואי",
            "Portugal": "פורטוגל",
            "Qatar": "קטאר",
            "Romania": "רומניה",
            "Rwanda": "רואנדה",
            "Senegal": "סנגל",
            "Serbia": "סרביה",
            "Sierra Leone": "סיירה לאון",
            "Slovakia": "סלובקיה",
            "Slovenia": "סלובניה",
            "Somalia": "סומליה",
            "Sri Lanka": "סרי לנקה",
            "Switzerland": "שוויץ",
            "Syria": "סוריה",
            "Tajikistan": "טג'יקיסטן",
            "Tanzania": "טנזניה",
            "Tunisia": "תוניסיה",
            "Turkmenistan": "טורקמניסטן",
            "Uganda": "אוגנדה",
            "United Arab Emirates": "איחוד האמירויות הערביות",
            "Uruguay": "אורוגוואי",
            "Uzbekistan": "אוזבקיסטן",
            "Venezuela": "ונצואלה",
            "Yemen": "תימן",
            "Zambia": "זמביה",
            "Zimbabwe": "זימבבואה"
        };

        const allHebrewNames = Object.values(countryTranslation);
        let score = 0;
        let attempts = 0;
        let currentCorrectAnswer = "";
        let geojsonLayer = null;
        let selectedFeatureLayer = null;
        const answeredCountries = {};
        const allWorldNamesEnglish = [];

        const map = L.map('map', {
            center: [30, 10],
            zoom: 2,
            minZoom: 1,
            maxZoom: 9,
            zoomControl: true
        });

        L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
            attribution: 'Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ',
            maxZoom: 16
        }).addTo(map);

        setupGeoJSON(worldGeoJSON);

        function setupGeoJSON(data) {
            if (data && data.features) {
                const filteredFeatures = data.features.filter(f => {
                    const name = f.properties.name || f.properties.name_long;
                    return countryTranslation[name] !== undefined;
                });

                filteredFeatures.forEach(f => {
                    const name = f.properties.name || f.properties.name_long;
                    if (name) allWorldNamesEnglish.push(name);
                });

                geojsonLayer = L.geoJSON({
                    type: "FeatureCollection",
                    features: filteredFeatures
                }, {
                    style: function(feature) {
                        return getCountryStyle(feature, false);
                    },
                    onEachFeature: onEachFeature
                }).addTo(map);
            }
        }

        function getCountryStyle(feature, isHovered) {
            const name = feature.properties.name || feature.properties.name_long;
            const status = answeredCountries[name];

            if (status === 'correct') {
                return {
                    fillColor: '#22c55e',
                    weight: 1.5,
                    opacity: 1,
                    color: '#15803d',
                    fillOpacity: 0.7
                };
            } else if (status === 'incorrect') {
                return {
                    fillColor: '#ef4444',
                    weight: 1.5,
                    opacity: 1,
                    color: '#b91c1c',
                    fillOpacity: 0.7
                };
            }

            return {
                fillColor: isHovered ? '#3b82f6' : '#ffffff',
                weight: 1.2,
                opacity: 0.8,
                color: '#64748b',
                fillOpacity: isHovered ? 0.5 : 0.2
            };
        }

        function onEachFeature(feature, layer) {
            layer.on({
                click: function (e) {
                    const englishName = feature.properties.name || feature.properties.name_long;
                    if (answeredCountries[englishName]) return;

                    const hebrewName = countryTranslation[englishName] || englishName;

                    if (selectedFeatureLayer && selectedFeatureLayer !== layer) {
                        const prevName = selectedFeatureLayer.feature.properties.name || selectedFeatureLayer.feature.properties.name_long;
                        if (!answeredCountries[prevName]) {
                            geojsonLayer.resetStyle(selectedFeatureLayer);
                        }
                    }

                    selectedFeatureLayer = layer;
                    layer.setStyle({
                        fillColor: '#3b82f6',
                        fillOpacity: 0.6
                    });

                    currentCorrectAnswer = hebrewName;
                    generateQuizOptions(currentCorrectAnswer, englishName);
                },
                mouseover: function (e) {
                    const englishName = feature.properties.name || feature.properties.name_long;
                    if (!answeredCountries[englishName] && layer !== selectedFeatureLayer) {
                        layer.setStyle({
                            fillColor: '#3b82f6',
                            fillOpacity: 0.4
                        });
                    }
                },
                mouseout: function (e) {
                    const englishName = feature.properties.name || feature.properties.name_long;
                    if (!answeredCountries[englishName] && layer !== selectedFeatureLayer) {
                        geojsonLayer.resetStyle(layer);
                    }
                }
            });
        }

        function generateQuizOptions(correctAnswer, englishName) {
            const quizBox = document.getElementById('quiz-box');
            const optionsContainer = document.getElementById('options-container');
            const feedback = document.getElementById('feedback');

            feedback.innerHTML = "";
            quizBox.style.display = "block";
            optionsContainer.innerHTML = "";

            let distractors = [];
            const isHebrew = countryTranslation[englishName] !== undefined;

            if (isHebrew) {
                distractors = allHebrewNames.filter(name => name !== correctAnswer);
            } else {
                distractors = allWorldNamesEnglish.filter(name => name !== correctAnswer);
            }

            distractors.sort(() => 0.5 - Math.random());
            let chosenDistractors = distractors.slice(0, 4);

            let allOptions = [correctAnswer, ...chosenDistractors];
            allOptions.sort(() => 0.5 - Math.random());

            allOptions.forEach(option => {
                const btn = document.createElement('button');
                btn.className = 'option-btn';
                btn.innerText = option;
                btn.addEventListener('click', () => checkAnswer(option, correctAnswer, btn, englishName));
                optionsContainer.appendChild(btn);
            });

            quizBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }

        function checkAnswer(selected, correct, selectedBtn, englishName) {
            attempts++;
            const feedback = document.getElementById('feedback');
            const optionButtons = document.querySelectorAll('.option-btn');

            optionButtons.forEach(btn => {
                btn.disabled = true;
                if (btn.innerText === correct) {
                    btn.style.backgroundColor = '#dcfce7';
                    btn.style.borderColor = '#22c55e';
                    btn.style.color = '#15803d';
                }
            });

            if (selected === correct) {
                score++;
                answeredCountries[englishName] = 'correct';
                feedback.innerHTML = "<span style='color: #16a34a;'>נכון מאוד! 🎉 כל הכבוד!</span>";
                if (selectedFeatureLayer) {
                    selectedFeatureLayer.setStyle({
                        fillColor: '#22c55e',
                        color: '#15803d',
                        fillOpacity: 0.7
                    });
                }
            } else {
                answeredCountries[englishName] = 'incorrect';
                selectedBtn.style.backgroundColor = '#fee2e2';
                selectedBtn.style.borderColor = '#ef4444';
                selectedBtn.style.color = '#b91c1c';
                feedback.innerHTML = `<span style='color: #dc2626;'>שגיאה 😥 המדינה הנכונה היא: ${correct}</span>`;
                if (selectedFeatureLayer) {
                    selectedFeatureLayer.setStyle({
                        fillColor: '#ef4444',
                        color: '#b91c1c',
                        fillOpacity: 0.7
                    });
                }
            }

            document.getElementById('score').innerText = score;
            document.getElementById('attempts').innerText = attempts;
        }
    </script>
</body>
</html>
""".replace('__GEOJSON_DATA__', geojson_str)

# כותרות ממשק המשתמש ב-Streamlit
st.title("משחק טריוויה: זהה את המדינה על המפה 🌍")
st.subheader("הגדילו/הקטינו את המפה, לחצו על מדינה כלשהי וזהו אותה מתוך 5 אפשרויות")

# הצגת משחק המפה דרך Iframe
components.html(html_template, height=750, scrolling=True)
