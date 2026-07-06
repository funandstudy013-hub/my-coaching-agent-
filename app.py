import streamlit as st
import json
import os
from PIL import Image, ImageDraw
from google import genai
from datetime import datetime
import urllib.parse
import pandas as pd
from gtts import gTTS

# ==========================================
# 1. पेज सेटअप और थीम
# ==========================================
st.set_page_config(page_title="कोचिंग ब्रह्मास्त्र 3.0", page_icon="🎒", layout="wide")

st.title("🎒 कोचिंग मैनेजमेंट सुपर एआई保障 एजेंट (Version 3.0)")
st.write("स्मार्ट ऑटो-सेव API Key फीचर के साथ - अब बिना किसी झंझट के सुपर-फास्ट काम करें")
st.markdown("---")

DATABASE_FILE = "coaching_students_vault.json"
KEY_FILE = "api_key.txt"  # API Key को हमेशा के लिए याद रखने वाली फाइल

# --- API Key लोड और सेव करने के जादुई फंक्शंस ---
def load_saved_api_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""

def save_api_key_permanently(key):
    with open(KEY_FILE, "w", encoding="utf-8") as f:
        f.write(key.strip())

# पहले से सेव की हुई की (Key) को उठाना
saved_key = load_saved_api_key()

with st.sidebar:
    st.header("🔑 एआई सेटिंग्स")
    
    # अगर की पहले से सेव है तो यह अपने आप भर जाएगी
    api_key_input = st.text_input("अपनी Gemini API Key यहाँ डालें:", type="password", value=saved_key)
    
    # हमेशा के लिए सेव करने का कड़क बटन
    if st.button("💾 Key हमेशा के लिए सेव करें"):
        if api_key_input:
            save_api_key_permanently(api_key_input)
            st.success("✅ Key हमेशा के लिए लॉक हो गई है! अब बार-बार डालने की ज़रूरत नहीं।")
            st.rerun()
        else:
            st.error("❌ कृपया पहले बॉक्स में अपनी API Key टाइप करें!")
            
    model_choice = st.selectbox("एआई मॉडल चुनें:", ["gemini-2.5-flash", "gemini-1.5-flash"])
    st.markdown("---")
    if saved_key:
        st.success("🔒 API Key सुरक्षित रूप से ऑटो-लोड हो चुकी है।")
    else:
        st.warning("🔓 अभी कोई Key सेव नहीं है। एक बार डालकर ऊपर 'सेव करें' बटन दबाएं।")

def get_ai_client():
    if not api_key_input:
        st.error("❌ कृपया साइडबार में अपनी असली Gemini API Key डालें!")
        return None
    return genai.Client(api_key=api_key_input)

# ==========================================
# 2. सुरक्षित डिजिटल तिजोरी (Database)
# ==========================================
def load_vault():
    if os.path.exists(DATABASE_FILE):
        with open(DATABASE_FILE, "r", encoding="utf-8") as f:
            try: return json.load(f)
            except: return {"students": {}}
    return {"students": {}}

def save_vault(data):
    with open(DATABASE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

vault_data = load_vault()

# ==========================================
# 3. विजुअल आंसर कार्ड जनरेटर (Pillow)
# ==========================================
def generate_visual_card(title, summary_text):
    img = Image.new('RGB', (650, 300), color='#1e293b')
    canvas = ImageDraw.Draw(img)
    canvas.rectangle([15, 15, 635, 285], outline="#38bdf8", width=4)
    canvas.text((40, 40), "AI VISUAL ANSWER CARD", fill="#eab308")
    canvas.text((40, 90), f"TOPIC: {title.upper()}", fill="#ffffff")
    
    lines = summary_text.split('\n')[:5]
    y = 140
    for line in lines:
        canvas.text((40, y), line[:60], fill="#38bdf8")
        y += 25
    return img

# ==========================================
# 4. मुख्य इंटरफेस (5 एडवांस्ड टैब्स)
# ==========================================
tabs = st.tabs([
    "👤 1. नया एडमिशन", 
    "📸 2. टेस्ट फोटो स्कैनर", 
    "💬 3. एनीटाइम Q&A (आवाज + फोटो + टेक्स्ट)", 
    "📝 4. क्वेश्चन Paper मेकर (बहुभाषी)", 
    "📈 5. प्रोग्रेस हिस्ट्री & ग्राफ"
])

# ---- विभाग 1: नया एडमिशन ----
with tabs[0]:
    st.header("📝 बच्चे का वन-टाइम डिजिटल एडमिशन")
    with st.form("admission_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("बच्चे का पूरा नाम:")
            student_class = st.selectbox("क्लास चुनें:", ["नर्सरी", "LKG", "UKG"] + [f"{i}वीं" for i in range(1, 11)])
        with col2:
            parent_phone = st.text_input("माता-पिता का नंबर (जैसे: 9198765XXXXX):")
            
        submit_btn = st.form_submit_button("डिजिटल रजिस्टर में सुरक्षित करें")
        
        if submit_btn and name and parent_phone:
            existing_ids = list(vault_data["students"].keys())
            new_id = "101" if not existing_ids else str(max(int(idx) for idx in existing_ids) + 1)
            
            vault_data["students"][new_id] = {
                "name": name,
                "class": student_class,
                "phone": parent_phone,
                "history": []
            }
            save_vault(vault_data)
            st.success(f"🎉 एडमिशन सफल! 🆔 आईडी: **{new_id}** | 👤 नाम: {name}")

# ---- विभाग 2: प्रोफेशनल फोटो स्कैनर ----
with tabs[1]:
    st.header("📸 टेस्ट पेपर का सटीक विश्लेषण")
    student_ids = list(vault_data["students"].keys())
    
    if not student_ids:
        st.info("अभी तक कोई बच्चा रजिस्टर्ड नहीं है।")
    else:
        col3, col4 = st.columns([1, 2])
        with col3:
            selected_id = st.selectbox("बच्चे की 🆔 आईडी चुनें:", student_ids, format_func=lambda x: f"{x} - {vault_data['students'][x]['name']}")
            subject = st.text_input("सब्जेक्ट का नाम:", key="scan_subj")
            total_m = st.number_input("कुल अंक:", min_value=1, value=20)
            obtained_m = st.number_input("मिले अंक:", min_value=0, value=12)
            test_date = st.date_input("टेस्ट की तारीख:", datetime.now()).strftime("%d-%m-%Y")
            uploaded_file = st.file_uploader("टेस्ट कॉपी की फोटो अपलोड करें:", type=["jpg", "jpeg", "png"], key="test_img")
            run_analysis = st.button("🚀 कॉपी चेक करें")
            
        with col4:
            if run_analysis and uploaded_file:
                client = get_ai_client()
                if client:
                    student_info = vault_data["students"][selected_id]
                    st.info(f"⏳ एआई अभी {student_info['name']} की कॉपी जांच रहा है...")
                    try:
                        test_image = Image.open(uploaded_file)
                        prompt = f"आप पंजाब बोर्ड के शिक्षक हैं। छात्र: {student_info['name']}, क्लास: {student_info['class']}। कुल अंक: {total_m}, मिले अंक: {obtained_m}। गलत सवालों को हाईलाइट करें और उनका सही उत्तर स्टेप-बाय-स्टेप हल करके दिखाएं ताकि बच्चा तुरंत दोबारा सही कर सके।"
                        response = client.models.generate_content(model=model_choice, contents=[test_image, prompt])
                        ai_report = response.text
                        st.session_state[f"last_report_{selected_id}"] = ai_report
                        st.markdown(ai_report)
                        
                        vault_data["students"][selected_id]["history"].append({
                            "date": test_date, "subject": subject, "total_marks": total_m, "obtained_marks": obtained_m, "report": ai_report
                        })
                        save_vault(vault_data)
                    except Exception as e:
                        st.error(f"त्रुटि: {e}")
            
            if f"last_report_{selected_id}" in st.session_state:
                if st.button("💬 व्हाट्सएप मैसेज का ड्राफ्ट तैयार करें"):
                    client = get_ai_client()
                    if client:
                        wa_prompt = f"इस रिपोर्ट के आधार पर पेरेंट्स के लिए छोटा मैसेज बनाएं। अंक ({obtained_m}/{total_m}) जरूर लिखें। रिपोर्ट: {st.session_state[f'last_report_{selected_id}']}"
                        wa_response = client.models.generate_content(model=model_choice, contents=[wa_prompt])
                        st.session_state[f"wa_text_{selected_id}"] = wa_response.text
                
                if f"wa_text_{selected_id}" in st.session_state:
                    current_text = st.text_area("मैसेज एडिट करें:", value=st.session_state[f"wa_text_{selected_id}"], height=120)
                    encoded_msg = urllib.parse.quote(current_text)
                    st.link_button("📱 सीधे माता-पिता के व्हाट्सएप पर भेजें", f"https://wa.me/{vault_data['students'][selected_id]['phone']}?text={encoded_msg}", type="primary")

# ---- विभाग 3: एनीटाइम Q&A (आवाज + फोटो + टेक्स्ट) ----
with tabs[2]:
    st.header("💬 एनीटाइम Q&A (पूछने के सभी तरीके उपलब्ध)")
    st.write("आप बोलकर, किताब के सवाल की फोटो खींचकर, या टाइप करके कुछ भी पूछ सकते हैं।")
    
    col_q1, col_q2 = st.columns(2)
    with col_q1:
        st.subheader("📥 अपना सवाल यहाँ दें:")
        q_text = st.text_input("तरीका 1: यहाँ अपना सवाल टाइप करें:")
        q_image = st.file_uploader("तरीका 2: किसी किताब या सवाल की फोटो अपलोड करें:", type=["jpg", "jpeg", "png"])
        q_audio = st.audio_input("तरीका 3: माइक दबाकर बोलकर सवाल पूछें:")
        
        submit_query = st.button("🔍 एआई से जवाब मांगें")
        
    with col_q2:
        st.subheader("📤 एआई का उत्तर:")
        if submit_query:
            client = get_ai_client()
            if client:
                contents_list = []
                input_mode = "text"
                
                if q_audio:
                    contents_list.append(q_audio)
                    input_mode = "audio"
                if q_image:
                    contents_list.append(Image.open(q_image))
                    input_mode = "image"
                if q_text:
                    contents_list.append(q_text)
                
                if not contents_list:
                    st.warning("⚠️ कृपया टाइप करें, फोटो अपलोड करें या कुछ बोलें!")
                else:
                    master_prompt = """
                    आप एक प्रोफेशनल कोचिंग असिस्टेंट हैं। यूजर के इनपुट को ध्यान से समझें और एकदम सटीक जवाब दें।
                    कठिन सवाल का सही उत्तर स्टेप-बाय-स्टेप हल करके समझाएं।
                    अंत में 3 लाइनों का एक छोटा सा English Summary 'VISUAL CARD SUMMARY:' लिखकर जरूर दें।
                    """
                    contents_list.append(master_prompt)
                    
                    with st.spinner("एआई विश्लेषण कर रहा है..."):
                        try:
                            q_response = client.models.generate_content(model=model_choice, contents=contents_list)
                            ans_text = q_response.text
                            st.markdown(ans_text)
                            
                            if input_mode == "audio":
                                st.markdown("---")
                                st.write("🔊 **आवाज में उत्तर सुनें:**")
                                clean_text = ans_text.split("VISUAL CARD SUMMARY:")[0].replace("*", "").replace("#", "")
                                tts = gTTS(text=clean_text[:400], lang='hi')
                                tts.save("ans_voice.mp3")
                                st.audio("ans_voice.mp3")
                                
                            if input_mode == "image":
                                st.markdown("---")
                                st.write("🖼️ **आपका विजुअल सॉल्यूशन कार्ड:**")
                                summary = "Solution generated successfully."
                                if "VISUAL CARD SUMMARY:" in ans_text:
                                    summary = ans_text.split("VISUAL CARD SUMMARY:")[1].strip()
                                card_img = generate_visual_card("Question Solved", summary)
                                st.image(card_img)
                                
                        except Exception as e:
                            st.error(f"त्रुटि: {e}")

# ---- विभाग 4: क्वेश्चन पेपर मेकर ----
with tabs[3]:
    st.header("📝 ऑटोमैटिक क्वेश्चन पेपर मेकर (सटीक भाषा चयन)")
    
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        p_class = st.text_input("क्लास का नाम लिखें:")
        p_subject = st.text_input("विषय (Subject) का नाम:")
        p_lang = st.selectbox("🎯 पेपर की भाषा:", ["Hindi", "Punjabi", "English"])
    with col_p2:
        p_chap = st.text_input("चैप्टर का नाम या नंबर लिखें:")
        p_marks = st.number_input("कुल अंक:", min_value=5, value=20)
        
    if st.button("🎯 टेस्ट पेपर जनरेट करें") and p_class and p_subject:
        client = get_ai_client()
        if client:
            with st.spinner(f"टेस्ट पेपर तैयार हो रहा है..."):
                paper_prompt = f"पंजाब बोर्ड के पैटर्न के अनुसार क्लास {p_class}, विषय {p_subject}, चैप्टर {p_chap} के लिए {p_marks} अंकों का एक बेहतरीन टेस्ट पेपर बनाएं। पूरा प्रश्न पत्र सिर्फ और सिर्फ '{p_lang}' भाषा में होना चाहिए।"
                paper_response = client.models.generate_content(model=model_choice, contents=[paper_prompt])
                st.subheader(f"📄 आपका टेस्ट पेपर ({p_lang} में):")
                st.code(paper_response.text, language="markdown")

# ---- विभाग 5: प्रोग्रेस हिस्ट्री & ग्राफ ----
with tabs[4]:
    st.header("📈 छात्र इतिहास और परफॉर्मेंस ग्राफ")
    search_input = st.text_input("आईडी या नाम लिखकर इतिहास खोजें:", key="search_vault")
    
    if search_input:
        found = False
        for s_id, info in vault_data["students"].items():
            if s_id in search_input or info["name"].lower() in search_input.lower():
                found = True
                st.subheader(f"📁 छात्र: {info['name']} | क्लास: {info['class']}")
                
                if not info["history"]:
                    st.info("इस छात्र का कोई पुराना टेस्ट इतिहास नहीं मिला।")
                else:
                    dates = []
                    percentages = []
                    for r in info["history"]:
                        if "total_marks" in r and "obtained_marks" in r:
                            dates.append(r["date"])
                            percentages.append((r["obtained_marks"] / r["total_marks"]) * 100)
                    
                    if percentages:
                        st.write("📊 **परफॉर्मेंस प्रोग्रेस ग्राफ (% में):**")
                        chart_data = pd.DataFrame({"तारीख": dates, "नंबर (%)": percentages})
                        st.line_chart(chart_data.set_index("तारीख"))
                    
                    st.write("📋 **पुराने टेस्ट्स का विवरण:**")
                    for record in info["history"]:
                        with st.expander(f"📅 तारीख: {record['date']} | विषय: {record['subject']} | स्कोर: {record.get('obtained_marks', 0)}/{record.get('total_marks', 0)}"):
                            st.markdown(record["report"])
        if not found:
            st.error("❌ कोई रिकॉर्ड नहीं मिला।")