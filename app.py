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
            "United States": "ארצות הברית",
            "USA": "ארצות הברית",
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
            "Zimbabwe": "זימבבואה",
            "Taiwan": "טאיוואן",
            "Eritrea": "אריתריאה",
            "Somaliland": "סומלילנד",
            "Burundi": "בורונדי",
            "Djibouti": "ג'יבוטי",
            "Fiji": "פיג'י",
            "Gabon": "גבון",
            "Equatorial Guinea": "גינאה המשוונית",
            "Guinea-Bissau": "גינאה ביסאו",
            "Guinea": "גינאה",
            "Guyana": "גיאנה",
            "Suriname": "סורינאם",
            "French Guiana": "גיאנה הצרפתית",
            "Lesotho": "לסוטו",
            "Eswatini": "אסוואטיני",
            "Malawi": "מלאווי",
            "Benin": "בנין",
            "Togo": "טוגו",
            "Burkina Faso": "בורקינה פאסו",
            "Gambia": "גמביה",
            "Western Sahara": "סהרה המערבית",
            "Macedonia": "מקדוניה הצפונית",
            "North Macedonia": "מקדוניה הצפונית",
            "Kosovo": "קוסובו",
            "Luxembourg": "לוקסמבורג",
            "Falkland Islands": "איי פוקלנד",
            "East Timor": "מזרח טימור",
            "Timor-Leste": "מזרח טימור",
            "Solomon Islands": "איי שלמה",
            "Vanuatu": "ונואטו",
            "New Caledonia": "קלדוניה החדשה",
            "Bahamas": "איי בהאמה",
            "Puerto Rico": "פורטו ריקו",
            "Jamaica": "ג'מייקה",
            "Dominican Republic": "הרפובליקה הדומיניקנית",
            "Trinidad and Tobago": "טרינידד וטובגו",
            "Belize": "בליז",
            "Bhutan": "בוטאן",
            "Brunei": "ברוניי",
            "Northern Cyprus": "צפון קפריסין",
            "Antarctica": "אנטארקטיקה",
            "Armenia": "ארמניה",
            "Bosnia and Herz.": "בוסניה והרצגובינה",
            "Cambodia": "קמבודיה",
            "Central African Rep.": "הרפובליקה המרכז-אפריקאית",
            "Czech Rep.": "צ'כיה",
            "Côte d'Ivoire": "חוף השנהב",
            "Dem. Rep. Congo": "הרפובליקה הדמוקרטית של קונגו",
            "Dem. Rep. Korea": "קוריאה הצפונית",
            "Dominican Rep.": "הרפובליקה הדומיניקנית",
            "Eq. Guinea": "גינאה המשוונית",
            "Falkland Is.": "איי פוקלנד",
            "Fr. S. Antarctic Lands": "הטריטוריות הדרומיות של צרפת",
            "Korea": "קוריאה הדרומית",
            "Lao PDR": "לאוס",
            "Moldova": "מולדובה",
            "N. Cyprus": "צפון קפריסין",
            "S. Sudan": "דרום סודאן",
            "Solomon Is.": "איי שלמה",
            "Swaziland": "אסוואטיני",
            "W. Sahara": "סהרה המערבית"
        };

        const allHebrewNames = Object.values(countryTranslation);
        let score = 0;
        let attempts = 0;
        let selectedLayer = null;
        let currentAnswer = "";
        const answeredCountries = {};

        const map = L.map('map', {
            center: [10, 0],
            zoom: 2,
            minZoom: 1,
            maxZoom: 10,
            zoomControl: true
        });

        let geojsonLayer;
        setupGeoJSON(worldGeoJSON);

        function setupGeoJSON(data) {
            if (data && data.features) {
                geojsonLayer = L.geoJSON(data, {
                    style: function(feature) {
                        const nameEng = feature.properties.name || feature.properties.name_long;
                        const targetHeb = countryTranslation[nameEng];
                        const isActive = targetHeb !== undefined;

                        if (isActive && answeredCountries[targetHeb]) {
                            return {
                                fillColor: answeredCountries[targetHeb] === 'correct' ? '#10b981' : '#ef4444',
                                weight: 1.5,
                                opacity: 1,
                                color: '#475569',
                                fillOpacity: 0.8
                            };
                        }
                        return {
                            fillColor: isActive ? '#ffffff' : '#cbd5e1',
                            weight: 1,
                            opacity: 1,
                            color: '#475569',
                            fillOpacity: 1
                        };
                    },
                    onEachFeature: onEachFeature
                }).addTo(map);
            }
        }

        function onEachFeature(feature, layer) {
            const nameEng = feature.properties.name || feature.properties.name_long;
            const targetHeb = countryTranslation[nameEng];

            if (targetHeb) {
                layer.on({
                    click: function(e) {
                        if (selectedLayer && selectedLayer !== layer) {
                            const prevFeature = selectedLayer.feature;
                            const prevNameEng = prevFeature.properties.name || prevFeature.properties.name_long;
                            const prevTargetHeb = countryTranslation[prevNameEng];

                            if (answeredCountries[prevTargetHeb]) {
                                selectedLayer.setStyle({
                                    fillColor: answeredCountries[prevTargetHeb] === 'correct' ? '#10b981' : '#ef4444',
                                    fillOpacity: 0.8,
                                    weight: 1.5,
                                    color: '#475569'
                                });
                            } else {
                                geojsonLayer.resetStyle(selectedLayer);
                            }
                        }

                        selectedLayer = layer;
                        layer.setStyle({
                            fillColor: '#3b82f6',
                            fillOpacity: 0.95,
                            weight: 2,
                            color: '#1d4ed8'
                        });
                        layer.bringToFront();
                        startQuestion(targetHeb);
                    }
                });
            } else {
                layer.setStyle({
                    fillColor: '#cbd5e1',
                    weight: 0.8,
                    color: '#94a3b8',
                    fillOpacity: 1
                });
            }
        }

        function startQuestion(correctHebrewName) {
            currentAnswer = correctHebrewName;
            document.getElementById('feedback').innerText = "";
            document.getElementById('quiz-box').style.display = 'block';

            const distractors = [];
            while (distractors.length < 4) {
                const randomName = allHebrewNames[Math.floor(Math.random() * allHebrewNames.length)];
                if (randomName !== correctHebrewName && !distractors.includes(randomName)) {
                    distractors.push(randomName);
                }
            }

            const choices = [...distractors, correctHebrewName];
            choices.sort(() => Math.random() - 0.5);

            const container = document.getElementById('options-container');
            container.innerHTML = "";

            choices.forEach(option => {
                const btn = document.createElement('button');
                btn.className = 'option-btn';
                btn.innerText = option;
                btn.onclick = () => checkAnswer(option, btn);
                container.appendChild(btn);
            });
        }

        function checkAnswer(selected, button) {
            attempts++;
            const buttons = document.querySelectorAll('.option-btn');
            buttons.forEach(btn => btn.disabled = true);
            const feedback = document.getElementById('feedback');

            if (selected === currentAnswer) {
                score++;
                button.style.backgroundColor = '#10b981';
                button.style.color = 'white';
                button.style.borderColor = '#059669';
                feedback.innerText = "תשובה נכונה! כל הכבוד! 🎉";
                feedback.style.color = "#059669";
                answeredCountries[currentAnswer] = 'correct';
                if (selectedLayer) {
                    selectedLayer.setStyle({
                        fillColor: '#10b981',
                        fillOpacity: 0.85,
                        color: '#059669',
                        weight: 2.5
                    });
                }
            } else {
                button.style.backgroundColor = '#ef4444';
                button.style.color = 'white';
                button.style.borderColor = '#dc2626';
                buttons.forEach(btn => {
                    if (btn.innerText === currentAnswer) {
                        btn.style.backgroundColor = '#10b981';
                        btn.style.color = 'white';
                        btn.style.borderColor = '#059669';
                    }
                });
                feedback.innerText = `טעות. התשובה הנכונה היא: ${currentAnswer}`;
                feedback.style.color = "#dc2626";
                answeredCountries[currentAnswer] = 'incorrect';
                if (selectedLayer) {
                    selectedLayer.setStyle({
                        fillColor: '#ef4444',
                        fillOpacity: 0.85,
                        color: '#dc2626',
                        weight: 2.5
                    });
                }
            }
            document.getElementById('score').innerText = score;
            document.getElementById('attempts').innerText = attempts;
        }
    </script>
</body>
</html>
""".replace("__GEOJSON_DATA__", geojo_str)

st.title("משחק טריוויה: זהה את המדינה על המפה 🌍")
st.subheader("הגדילו/הקטינו את המפה, לחצו על מדינה כלשהי וזהו אותה מתוך 5 אפשרויות")
components.html(html_template, height=750, scrolling=True)
