import streamlit as st

# 1. 페이지 설정
st.set_page_config(page_title="Flavor-Logic v1.3", layout="wide")

# 2. HTML/CSS/JS 코드
html_code = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Flavor-Logic: 지능형 알레르기 교차 필터링</title>
    <style>
        :root { --main-color: #00ff41; --bg-color: #0a0a0a; }
        body { background-color: var(--bg-color); color: var(--main-color); font-family: 'Courier New', monospace; line-height: 1.6; display: flex; justify-content: center; padding: 20px; margin: 0; }
        .wrapper { width: 100%; max-width: 1000px; border: 1px solid #333; padding: 30px; border-radius: 8px; box-shadow: 0 0 20px rgba(0,255,65,0.1); background: #0a0a0a; }
        h1 { text-align: center; letter-spacing: 5px; text-shadow: 0 0 10px var(--main-color); margin-top: 0; }
        .control-panel { background: #1a1a1a; padding: 20px; border-radius: 5px; margin-bottom: 20px; border: 1px solid #00ff41; }
        .selection-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 10px; margin-bottom: 20px; }
        .checkbox-item { display: flex; align-items: center; gap: 8px; font-size: 0.85rem; cursor: pointer; color: #fff; }
        .checkbox-item input { accent-color: var(--main-color); }
        
        button { background: #000; color: var(--main-color); border: 1px solid var(--main-color); padding: 15px; font-size: 1rem; cursor: pointer; transition: 0.3s; width: 100%; font-weight: bold; }
        button:hover { background: var(--main-color); color: #000; box-shadow: 0 0 15px var(--main-color); }
        
        .display-grid { display: grid; grid-template-columns: 1fr 1.2fr; gap: 20px; }
        .log-screen { background: #000; border: 1px solid #333; height: 450px; padding: 15px; overflow-y: auto; font-size: 0.85rem; color: #aaa; }
        .analysis-view { background: #000; border: 1px solid #333; padding: 15px; }
        
        .result-box { margin-top: 20px; padding: 20px; border: 2px double var(--main-color); display: none; background: rgba(0,255,65,0.05); }
        .result-card { margin-bottom: 20px; padding: 15px; border-left: 4px solid var(--main-color); background: #111; }
        .target-title { font-size: 1.1rem; color: #ff3333; margin-bottom: 10px; font-weight: bold; }
        .sub-list { display: flex; flex-direction: column; gap: 8px; }
        .sub-item { display: flex; justify-content: space-between; align-items: center; background: #222; padding: 8px 12px; border-radius: 4px; }
        .highlight { color: #00ff41; font-weight: bold; }
        .warning { color: #888; font-style: italic; font-size: 0.8rem; }
    </style>
</head>
<body>

<div class="wrapper">
    <h1>FLAVOR-LOGIC v1.3</h1>
    <p style="text-align:center; font-size: 0.8rem; color: #888;">[ALLERGY CROSS-FILTERING & MULTI-RECOMMENDATION]</p>

    <div class="control-panel">
        <p style="margin-top:0; color: #00ff41; font-weight: bold;">🚫 보유 알레르기/기피 재료 선택:</p>
        <div class="selection-grid" id="checkboxGroup">
            <label class="checkbox-item"><input type="checkbox" value="milk"> 우유(Milk)</label>
            <label class="checkbox-item"><input type="checkbox" value="soy_milk"> 두유(Soy)</label>
            <label class="checkbox-item"><input type="checkbox" value="beef"> 소고기</label>
            <label class="checkbox-item"><input type="checkbox" value="pork"> 돼지고기</label>
            <label class="checkbox-item"><input type="checkbox" value="chicken"> 닭고기</label>
            <label class="checkbox-item"><input type="checkbox" value="eggs"> 달걀</label>
            <label class="checkbox-item"><input type="checkbox" value="wheat"> 밀가루</label>
            <label class="checkbox-item"><input type="checkbox" value="peanuts"> 땅콩</label>
            <label class="checkbox-item"><input type="checkbox" value="fish"> 생선</label>
            <label class="checkbox-item"><input type="checkbox" value="shellfish"> 조개류</label>
            <label class="checkbox-item"><input type="checkbox" value="garlic"> 마늘</label>
            <label class="checkbox-item"><input type="checkbox" value="tofu"> 두부</label>
        </div>
        <button onclick="runEngine()">안전 대체재 다중 탐색 (Safe Search)</button>
    </div>

    <div class="display-grid">
        <div class="log-screen" id="logScreen">> SYSTEM ARMED.<br>> WAITING FOR SELECTION...</div>
        <div id="resultBox" class="result-box">
            <div id="resultList"></div>
        </div>
    </div>
</div>

<script>
    // 확장된 데이터셋 및 추천 맵 (사용자의 이전 요청 데이터 반영)
    const DB = {
        "milk": [1,1,1,0,0], "soy_milk": [1,0,1,0,0], "almond_milk": [0,1,1,0,0], "oat_milk": [0,0,1,1,0], "rice_milk": [0,0,1,1,0],
        "beef": [1,1,0,0,1], "chicken": [1,0,0,0,1], "pork": [1,1,0,0,1], "fish": [1,0.5,0,0,1],
        "eggs": [1,1,0,1,0], "tofu": [1,0,1,0,0], "lentils": [1,0,0,1,0], "chickpeas": [1,0,0,1,0],
        "wheat": [0,0,0,1,0], "quinoa": [1,0,0,1,0], "rice": [0,0,0,1,0], "potatoes": [0,0,1,1,0],
        "peanuts": [1,1,0,0,1], "sunflower_seeds": [0,1,0,0,1], "flax_seeds": [0,1,0,1,0],
        "garlic": [0,0,0,0,1], "onion": [0,0,1,0,1], "ginger": [0,0,0,0,1],
        "shellfish": [1,0,0,0,0], "pollack": [1,0,0,0,0]
    };

    const RecommendationMap = {
        "milk": ["soy_milk", "almond_milk", "oat_milk", "rice_milk"],
        "eggs": ["tofu", "flax_seeds", "applesauce"],
        "wheat": ["rice", "potatoes", "quinoa"],
        "peanuts": ["chickpeas", "sunflower_seeds", "lentils"],
        "beef": ["chicken", "fish", "tofu", "lentils"],
        "pork": ["beef", "chicken", "tofu"],
        "chicken": ["beef", "fish", "tofu"],
        "fish": ["chicken", "beef", "tofu", "shellfish"],
        "shellfish": ["fish", "chicken", "beef"],
        "garlic": ["onion", "ginger"]
    };

    function log(msg) {
        const screen = document.getElementById('logScreen');
        screen.innerHTML += `<div>> ${msg}</div>`;
        screen.scrollTop = screen.scrollHeight;
    }

    function getCosineSimilarity(v1, v2) {
        if (!v1 || !v2) return 0;
        const dot = v1.reduce((acc, curr, i) => acc + curr * (v2[i] || 0), 0);
        const mag1 = Math.sqrt(v1.reduce((acc, val) => acc + val * val, 0));
        const mag2 = Math.sqrt(v2.reduce((acc, val) => acc + val * val, 0));
        return mag1 && mag2 ? (dot / (mag1 * mag2)) : 0;
    }

    async function runEngine() {
        const selectedAllergies = Array.from(document.querySelectorAll('#checkboxGroup input:checked')).map(cb => cb.value);
        const resultList = document.getElementById('resultList');
        const resultBox = document.getElementById('resultBox');
        
        if (selectedAllergies.length === 0) {
            alert("보유하신 알레르기 항목을 선택해주세요.");
            return;
        }

        document.getElementById('logScreen').innerHTML = "";
        resultList.innerHTML = "";
        log("CROSS-FILTERING ENGINE START...");
        log(`EXCLUDING: [${selectedAllergies.join(", ")}]`);

        selectedAllergies.forEach(target => {
            log(`--------------------------`);
            log(`PROCESS: Finding safe subs for ${target.toUpperCase()}`);
            
            const targetVec = DB[target];
            const rawCandidates = RecommendationMap[target] || [];
            
            // 필터링: 추천 리스트 중 사용자가 선택한 알레르기 항목(selectedAllergies)에 포함되지 않은 것만 추출
            const safeCandidates = rawCandidates.filter(c => !selectedAllergies.includes(c));
            
            // 유사도 계산 및 정렬
            let scored = safeCandidates.map(name => {
                return { name: name, sim: getCosineSimilarity(targetVec, DB[name]) };
            }).sort((a, b) => b.sim - a.sim).slice(0, 3); // 상위 3개

            // 결과 카드 생성
            const card = document.createElement('div');
            card.className = 'result-card';
            
            let html = `<div class="target-title">🚫 ${target.toUpperCase()} 대체</div>`;
            
            if (scored.length > 0) {
                html += `<div class="sub-list">`;
                scored.forEach((item, idx) => {
                    html += `
                        <div class="sub-item">
                            <span>${idx+1}. <span class="highlight">${item.name.toUpperCase()}</span></span>
                            <span style="font-size:0.75rem; color:#666;">Math-Sim: ${(item.sim*100).toFixed(1)}%</span>
                        </div>`;
                });
                html += `</div>`;
            } else {
                html += `<div class="warning">! 안전한 대체재를 찾을 수 없습니다. (모든 후보가 알레르기 유발 항목에 포함됨)</div>`;
            }
            
            card.innerHTML = html;
            resultList.appendChild(card);
            log(`Found ${scored.length} safe alternatives for ${target}.`);
        });

        resultBox.style.display = "block";
        log("--------------------------");
        log("SAFE SEARCH COMPLETED.");
    }
</script>

</body>
</html>
"""

# 3. Streamlit 실행
st.components.v1.html(html_code, height=1000, scrolling=True)